"""Serves the service worker with a scope that covers /class-capacity.

Built assets live under /assets/, and a worker served from there could only control
/assets/ URLs. Serving it from here with a Service-Worker-Allowed header lets it control
the app's pages.
"""

import hashlib

import frappe
from werkzeug.wrappers import Response

SCOPE = "/class-capacity"


def build_version():
	"""Changes with every frontend build (the built page names the hashed asset files)."""
	path = frappe.get_app_path("bb_classcapacity", "www", "class-capacity.html")
	try:
		with open(path, "rb") as f:
			return hashlib.sha256(f.read()).hexdigest()[:12]
	except FileNotFoundError:
		return "dev"


@frappe.whitelist(allow_guest=True, methods=["GET"])
def service_worker():
	path = frappe.get_app_path("bb_classcapacity", "public", "pwa", "sw.js")
	with open(path) as f:
		script = f.read().replace("__BUILD__", build_version())
	response = Response(script, mimetype="application/javascript")
	response.headers["Service-Worker-Allowed"] = SCOPE
	response.headers["Cache-Control"] = "no-cache"
	return response
