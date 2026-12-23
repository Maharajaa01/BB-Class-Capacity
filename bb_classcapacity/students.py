"""Student head-counts from the tuition app (bb_tution_management).

When the tuition app is installed on the same site, counts are read from its Student
records directly. Otherwise:
The tuition site is a separate Frappe site, so counts are read over its REST API with
the API key of a user who can read Students. Only counts per standard / batch / gender
cross the wire, never names.

Counts are cached for a few minutes (Class Capacity Settings). If the tuition site cannot
be reached, the last counts that were read are used and the error is shown in the app.
"""

import frappe
import requests
from frappe import _
from frappe.utils import cint, now_datetime

DATA_API = "/api/method/bb_tution_management.bb_academy.data_api"
TIMEOUT = 15
PAGE_SIZE = 1000
CACHE_KEY = "bb_classcapacity:student_counts"
LAST_GOOD_KEY = "bb_classcapacity:student_counts:last_good"


class SourceNotConfigured(Exception):
	pass


def _settings():
	settings = frappe.get_cached_doc("Class Capacity Settings")
	secret = settings.get_password("student_api_secret", raise_exception=False)
	if not (settings.student_source_url and settings.student_api_key and secret):
		raise SourceNotConfigured(
			_("Student counts are not set up. Fill in Class Capacity Settings (tuition site URL, API key and secret).")
		)
	return settings, secret


def _local_rows():
	"""Counts straight from this site's Student records, when the tuition app is installed here.

	Only counts per standard / batch / gender are read, so Class Capacity users do not
	need permission to read Student records.
	"""
	rows = frappe.get_all(
		"Student",
		filters={"status": "Active"},
		fields=["standard", "current_batch as batch", "gender", "count(name) as count"],
		group_by="standard, current_batch, gender",
		order_by="standard asc, current_batch asc, gender asc",
	)
	return [{"standard": r.standard, "batch": r.batch, "gender": r.gender, "count": cint(r.count)} for r in rows]


def _fetch_rows():
	if "bb_tution_management" in frappe.get_installed_apps():
		return _local_rows()
	settings, secret = _settings()
	session = requests.Session()
	session.headers["Authorization"] = f"token {settings.student_api_key}:{secret}"
	base = settings.student_source_url.rstrip("/") + DATA_API

	response = session.get(f"{base}.get_student_counts", params={"status": "Active"}, timeout=TIMEOUT)
	if response.ok:
		return [
			{"standard": r.get("standard"), "batch": r.get("batch"), "gender": r.get("gender"), "count": cint(r.get("count"))}
			for r in response.json()["message"]["data"]
		]

	# The tuition site may not have the counts endpoint yet: add up the student list instead.
	if response.status_code not in (404, 417, 500):
		response.raise_for_status()
	totals, start = {}, 0
	while True:
		page = session.get(
			f"{base}.get_student_data",
			params={"status": "Active", "start": start, "page_length": PAGE_SIZE},
			timeout=TIMEOUT,
		)
		page.raise_for_status()
		data = page.json()["message"]["data"]
		for s in data:
			key = (s.get("standard"), s.get("current_batch"), s.get("gender"))
			totals[key] = totals.get(key, 0) + 1
		if len(data) < PAGE_SIZE:
			break
		start += PAGE_SIZE
	return [{"standard": k[0], "batch": k[1], "gender": k[2], "count": n} for k, n in totals.items()]


def _describe(error):
	if isinstance(error, SourceNotConfigured):
		return str(error)
	if isinstance(error, requests.HTTPError) and error.response is not None:
		if error.response.status_code in (401, 403):
			return _("The tuition site refused the API key. Check Class Capacity Settings.")
		return _("The tuition site returned an error ({0}).").format(error.response.status_code)
	if isinstance(error, requests.RequestException):
		return _("Could not reach the tuition site. Showing the last counts read.")
	return _("Could not read student counts: {0}").format(error)


def get_counts(refresh=False):
	"""{"rows": [...], "fetched_at": str|None, "error": str|None}"""
	cache = frappe.cache()
	if not refresh:
		cached = cache.get_value(CACHE_KEY)
		if cached:
			return cached

	try:
		rows = [r for r in _fetch_rows() if r["standard"] and r["batch"]]
	except Exception as e:
		if not isinstance(e, (SourceNotConfigured, requests.RequestException)):
			frappe.log_error(title="Class capacity: student counts failed")
		last = cache.get_value(LAST_GOOD_KEY) or {"rows": [], "fetched_at": None}
		result = {**last, "error": _describe(e)}
		# Don't hammer a site that is down: retry after a minute.
		cache.set_value(CACHE_KEY, result, expires_in_sec=60)
		return result

	result = {"rows": rows, "fetched_at": str(now_datetime()), "error": None}
	minutes = cint(frappe.db.get_single_value("Class Capacity Settings", "cache_minutes")) or 10
	cache.set_value(CACHE_KEY, result, expires_in_sec=minutes * 60)
	cache.set_value(LAST_GOOD_KEY, {"rows": rows, "fetched_at": result["fetched_at"]})
	return result


def clear_cache():
	frappe.cache().delete_value(CACHE_KEY)
