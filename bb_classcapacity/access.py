"""Who may use the class capacity app."""

import frappe
from frappe import _

MANAGER = "Class Capacity Manager"
USER = "Class Capacity User"
EDIT_ROLES = ("System Manager", MANAGER)
APP_ROLES = (*EDIT_ROLES, USER)


def has_app_access(user=None):
	return bool(set(APP_ROLES) & set(frappe.get_roles(user)))


def can_edit(user=None):
	return bool(set(EDIT_ROLES) & set(frappe.get_roles(user)))


def check_app_permission():
	"""Shows the Class Capacity tile on the /apps screen only to its users."""
	return frappe.session.user != "Guest" and has_app_access()


def require_access():
	if not has_app_access():
		frappe.throw(_("You do not have access to the class capacity app."), frappe.PermissionError)


def require_edit():
	if not can_edit():
		frappe.throw(_("Only a Class Capacity Manager can change rooms and time slots."), frappe.PermissionError)
