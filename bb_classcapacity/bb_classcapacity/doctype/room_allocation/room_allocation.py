import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import get_time

from bb_classcapacity.capacity import CLASS_TYPES, GENDERS, parse_days, times_overlap


class RoomAllocation(Document):
	def validate(self):
		self._clean_days()
		self._check_times()
		self._clean_classes()
		self._check_room()
		self._check_clash()
		self.title = self._make_title()

	def _clean_days(self):
		days = parse_days(self.days)
		if not days:
			frappe.throw(_("Pick at least one day."))
		self.days = ",".join(days)

	def _check_times(self):
		if not (self.from_time and self.to_time):
			frappe.throw(_("Set the start and end time."))
		if get_time(self.from_time) >= get_time(self.to_time):
			frappe.throw(_("The end time must be after the start time."))

	def _clean_classes(self):
		if self.class_type not in CLASS_TYPES:
			self.class_type = "Individual"
		if self.gender not in GENDERS:
			self.gender = "Boys & Girls"

		seen, rows = set(), []
		for row in self.classes:
			row.standard = (row.standard or "").strip()
			row.batch = (row.batch or "").strip()
			key = (row.standard, row.batch)
			if not all(key):
				frappe.throw(_("Each class needs a standard and a batch."))
			if key in seen:
				continue
			seen.add(key)
			rows.append(row)
		self.set("classes", rows)

		if self.class_type == "Individual" and len(rows) != 1:
			frappe.throw(_("An individual class has exactly one standard and batch. Choose Combined for more."))
		if self.class_type == "Combined" and len(rows) < 2:
			frappe.throw(_("A combined class needs at least two standard and batch groups."))

	def _check_room(self):
		if not frappe.db.get_value("Class Room", self.room, "is_active"):
			frappe.throw(_("{0} is marked as not in use. Make it active first.").format(self.room))

	def _check_clash(self):
		if self.flags.allow_clash:
			return
		start, end = get_time(self.from_time), get_time(self.to_time)
		days = set(self.days.split(","))
		others = frappe.get_all(
			"Room Allocation",
			filters={"room": self.room, "name": ["!=", self.name or ""]},
			fields=["name", "title", "days", "from_time", "to_time"],
		)
		for other in others:
			shared = days & set(parse_days(other.days))
			if shared and times_overlap(start, end, get_time(other.from_time), get_time(other.to_time)):
				frappe.throw(
					_("{0} is already used by {1} from {2} to {3} on {4}.").format(
						self.room,
						other.title or other.name,
						get_time(other.from_time).strftime("%I:%M %p"),
						get_time(other.to_time).strftime("%I:%M %p"),
						", ".join(d for d in parse_days(other.days) if d in shared),
					),
					title=_("Room already booked"),
				)

	def _make_title(self):
		# "11TH Commerce I, II + 12TH Commerce I" (batches grouped under their standard)
		batches = {}
		for r in self.classes:
			batches.setdefault(r.standard, []).append(r.batch)
		classes = " + ".join(f"{std} {', '.join(b)}" for std, b in batches.items())
		suffix = "" if self.gender == "Boys & Girls" else f" ({self.gender})"
		if len(classes) + len(suffix) > 140:
			classes = classes[: 139 - len(suffix)] + "…"
		return classes + suffix
