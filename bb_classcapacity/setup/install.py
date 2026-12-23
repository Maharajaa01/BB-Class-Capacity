import frappe

from bb_classcapacity.access import MANAGER, USER


def after_install():
	after_migrate()


def after_migrate():
	for role in (MANAGER, USER):
		if not frappe.db.exists("Role", role):
			frappe.get_doc({"doctype": "Role", "role_name": role, "desk_access": 1}).insert(ignore_permissions=True)
	_prefill_student_source()


def _prefill_student_source():
	"""Reuse the tuition-site API key that Inventory Settings already holds, if ours is empty."""
	if frappe.db.get_single_value("Class Capacity Settings", "student_api_key"):
		return
	if not frappe.db.exists("DocType", "Inventory Settings"):
		return
	inventory = frappe.get_single("Inventory Settings")
	if not (inventory.get("student_api_key") and inventory.get("student_source_url")):
		return
	secret = inventory.get_password("student_api_secret", raise_exception=False)
	if not secret:
		return
	ours = frappe.get_single("Class Capacity Settings")
	ours.student_source_url = inventory.student_source_url
	ours.student_api_key = inventory.student_api_key
	ours.student_api_secret = secret
	ours.save(ignore_permissions=True)
