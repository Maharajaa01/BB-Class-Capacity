"""Serves the Class Capacity PWA at /class-capacity (and any path under it).

Signed-out visitors go to the app's own sign-in screen at /class-capacity/login, which signs
in through Frappe's standard /api/method/login (same users and passwords as the ERP).
"""

from urllib.parse import quote

import frappe

from bb_classcapacity.access import APP_ROLES, can_edit, has_app_access

no_cache = 1

BASE = "/class-capacity"
LOGIN_PATH = BASE + "/login"


def get_context(context):
	path = frappe.request.path.rstrip("/") or "/"
	on_login = path == LOGIN_PATH
	guest = frappe.session.user == "Guest"

	if guest and not on_login:
		_redirect(_login_url(path))
	if not guest and has_app_access() and on_login:
		_redirect(_safe_redirect(frappe.form_dict.get("redirect")))
	if not guest and not has_app_access() and not on_login:
		_redirect(LOGIN_PATH)  # signed in without a role: the sign-in screen explains

	context.boot = get_boot()
	frappe.db.commit()  # get_csrf_token may have written the session
	return context


def _redirect(location):
	frappe.local.flags.redirect_location = location
	raise frappe.Redirect(302)


def _login_url(path):
	app_path = path[len(BASE) :] or "/"
	query = frappe.request.query_string.decode()
	if query:
		app_path += "?" + query
	return LOGIN_PATH if app_path == "/" else f"{LOGIN_PATH}?redirect={quote(app_path, safe='')}"


def _safe_redirect(raw):
	"""Only in-app paths after sign-in (no open redirects)."""
	value = raw if isinstance(raw, str) else ""
	if not value.startswith("/") or value.startswith("//") or value.startswith("/login"):
		return BASE
	return BASE + value


def get_boot():
	user = frappe.get_cached_doc("User", frappe.session.user)
	guest = user.name == "Guest"
	return frappe._dict(
		csrf_token=frappe.sessions.get_csrf_token(),
		site_name=frappe.local.site,
		boot_user={
			"name": user.name,
			"full_name": user.full_name,
			"image": user.user_image,
			"roles": [r for r in frappe.get_roles() if r in APP_ROLES],
			"has_access": not guest and has_app_access(),
			"can_edit": not guest and can_edit(),
		},
	)
