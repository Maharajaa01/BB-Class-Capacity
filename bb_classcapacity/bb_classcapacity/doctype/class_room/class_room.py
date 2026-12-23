import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint

from bb_classcapacity.capacity import room_seats


class ClassRoom(Document):
	def validate(self):
		self.room_name = (self.room_name or "").strip()
		if not self.room_name:
			frappe.throw(_("Give the room a name."))
		for field in ("short_benches", "long_benches", "extra_benches"):
			if cint(self.get(field)) < 0:
				frappe.throw(_("{0} cannot be negative.").format(self.meta.get_label(field)))
		counts = room_seats(self.short_benches, self.long_benches, self.extra_benches)
		self.total_benches = counts["total_benches"]
		self.seats = counts["seats"]
		self.extra_seats = counts["extra_seats"]

	def on_trash(self):
		# A room's time slots mean nothing without the room.
		for name in frappe.get_all("Room Allocation", filters={"room": self.name}, pluck="name"):
			frappe.delete_doc("Room Allocation", name, ignore_permissions=True)
