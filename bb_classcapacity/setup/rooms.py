"""The classrooms from BB Academy's seating chart (from management, December 2026).

Load once with:
	bench --site <site> execute bb_classcapacity.setup.rooms.load_rooms

Rooms that already exist are left as they are, so running it again changes nothing.
"""

import frappe

# room name: (short benches of 2, long benches of 3, extra short benches, notes)
ROOMS = {
	"Room 02": (7, 0, 1, "1 extra short bench (2 seats) beyond the 14 regular seats."),
	"Room 03": (6, 1, 0, ""),
	"Room 04": (7, 1, 0, ""),
	"Room 05": (0, 11, 0, ""),
	"Room 06": (3, 4, 0, ""),
	"Room 07": (3, 4, 0, ""),
}


def load_rooms():
	added = []
	for name, (short, long_, extra, notes) in ROOMS.items():
		if frappe.db.exists("Class Room", name):
			continue
		frappe.get_doc(
			{
				"doctype": "Class Room",
				"room_name": name,
				"short_benches": short,
				"long_benches": long_,
				"extra_benches": extra,
				"notes": notes,
				"is_active": 1,
			}
		).insert(ignore_permissions=True)
		added.append(name)
	frappe.db.commit()
	return added


# ---------------------------------------------------------------- timetable
# From management's "Class Room Allotment" and "Class Time Allotment" sheets (December 2026).
# Batch 1-4 on the sheets are batches I-IV on the Student records. "12th Boys" with no
# group is 12TH Science (12th Commerce Boys have their own slot at the same time).

MON_SAT = "Mon,Tue,Wed,Thu,Fri,Sat"
MON_FRI = "Mon,Tue,Wed,Thu,Fri"
SAT = "Sat"
SUN = "Sun"
B = {1: "I", 2: "II", 3: "III", 4: "IV"}


def _c(standards, batches):
	"""_c(["6TH", "7TH"], [1, 2]) -> every standard with every batch."""
	if isinstance(standards, str):
		standards = [standards]
	return [(s, B[b]) for s in standards for b in batches]


SIX_TO_NINE = ["6TH", "7TH", "8TH", "9TH"]
COMMERCE = ["11TH Commerce", "12TH Commerce"]

# (room, days, from, to, gender, classes, notes)
TIMETABLE = [
	# Morning batch, Monday to Saturday
	("Room 02", MON_SAT, "06:00", "07:30", "Girls", _c("10TH", [1]), ""),
	("Room 03", MON_SAT, "06:00", "07:30", "Girls", _c(["12TH Science", "12TH Commerce"], [1]), ""),
	("Room 04", MON_SAT, "06:15", "07:45", "Boys", _c(SIX_TO_NINE, [4]), ""),
	("Room 05", MON_SAT, "06:15", "07:45", "Boys", _c(SIX_TO_NINE, [3]), ""),
	("Room 06", MON_SAT, "05:45", "07:15", "Boys", _c("12TH Science", [1]), ""),
	("Room 07", MON_SAT, "05:45", "07:15", "Boys", _c("10TH", [1]), ""),
	# Evening, 4.30-6.00 and 5.00-6.30, Monday to Saturday
	("Room 04", MON_SAT, "16:30", "18:00", "Boys", _c(SIX_TO_NINE, [1, 2]), "Different books: only the students on the other books sit here."),
	("Room 05", MON_SAT, "16:30", "18:00", "Boys", _c("9TH", [1, 2]), ""),
	("Room 06", MON_SAT, "16:30", "18:00", "Boys", _c(["6TH", "7TH"], [1, 2]), ""),
	("Room 07", MON_SAT, "16:30", "18:00", "Boys", _c("8TH", [1, 2]), ""),
	("Room 02", MON_SAT, "17:00", "18:30", "Girls", _c(["6TH", "7TH"], [1, 2, 3]), ""),
	# Evening, 6.15-7.45 (Saturday: 10th Girls split between Room 05 and Room 07, below)
	("Room 02", MON_SAT, "18:15", "19:45", "Girls", _c("8TH", [1, 2, 3]), ""),
	("Room 03", MON_SAT, "18:15", "19:45", "Girls", _c("9TH", [1, 2, 3]), ""),
	("Room 04", MON_SAT, "18:15", "19:45", "Girls", _c("11TH Commerce", [1, 2, 3]) + _c("12TH Commerce", [2, 3]), ""),
	("Room 05", MON_FRI, "18:15", "19:45", "Girls", _c("10TH", [2, 3]), ""),
	("Room 06", MON_SAT, "18:15", "19:45", "Girls", _c("12TH Science", [2, 3]), ""),
	("Room 07", MON_FRI, "18:15", "19:45", "Girls", _c("11TH Science", [1, 2, 3]), ""),
	("Room 05", SAT, "18:15", "19:45", "Girls", _c("10TH", [1, 2]), ""),
	("Room 07", SAT, "18:15", "19:45", "Girls", _c("10TH", [3]), ""),
	# Evening, 8.00-9.30, Monday to Friday
	("Room 02", MON_FRI, "20:00", "21:30", "Boys", _c("10TH", [2]), ""),
	("Room 03", MON_FRI, "20:00", "21:30", "Boys", _c("12TH Science", [2]), ""),
	("Room 04", MON_FRI, "20:00", "21:30", "Boys", _c(COMMERCE, [1, 2, 3]), ""),
	("Room 05", MON_FRI, "20:00", "21:30", "Boys", _c("11TH Science", [1, 2, 3]), ""),
	("Room 06", MON_FRI, "20:00", "21:30", "Boys", _c("12TH Science", [3]) + _c("10TH", [4]), ""),
	("Room 07", MON_FRI, "20:00", "21:30", "Boys", _c("10TH", [3]), ""),
	# Saturday, 8.00-9.30
	("Room 02", SAT, "20:00", "21:30", "Boys", _c("10TH", [4]) + _c("12TH Science", [3]), ""),
	("Room 03", SAT, "20:00", "21:30", "Boys", _c("12TH Science", [2]), ""),
	("Room 04", SAT, "20:00", "21:30", "Boys", _c(COMMERCE, [1, 2, 3, 4]), ""),
	("Room 05", SAT, "20:00", "21:30", "Boys", _c("10TH", [1, 2]), ""),
	("Room 06", SAT, "20:00", "21:30", "Boys", _c("11TH Science", [1, 2, 3]), ""),
	("Room 07", SAT, "20:00", "21:30", "Boys", _c("10TH", [3]), ""),
	# Sunday, boys morning 9.00-10.30
	("Room 02", SUN, "09:00", "10:30", "Boys", _c("9TH", [3, 4]), ""),
	("Room 03", SUN, "09:00", "10:30", "Boys", _c("10TH", [1]), ""),
	("Room 04", SUN, "09:00", "10:30", "Boys", _c(["6TH", "7TH", "8TH"], [3, 4]), ""),
	("Room 05", SUN, "09:00", "10:30", "Boys", _c("10TH", [2]), ""),
	("Room 06", SUN, "09:00", "10:30", "Boys", _c("10TH", [3, 4]), ""),
	("Room 07", SUN, "09:00", "10:30", "Boys", _c("12TH Science", [3]) + _c(COMMERCE, [1, 2, 3, 4]), ""),
	# Sunday, boys evening
	("Room 05", SUN, "17:00", "19:15", "Boys", _c("12TH Science", [1, 2]), ""),
	("Room 06", SUN, "17:45", "20:00", "Boys", _c("11TH Science", [1, 2]), ""),
	# Sunday, girls morning 11.00-12.30
	("Room 02", SUN, "11:00", "12:30", "Girls", _c("10TH", [1]), ""),
	("Room 03", SUN, "11:00", "12:30", "Girls", _c(SIX_TO_NINE, [3, 4]), ""),
	("Room 05", SUN, "11:00", "12:30", "Girls", _c("10TH", [2]), ""),
	("Room 06", SUN, "11:00", "12:30", "Girls", _c("10TH", [3, 4]) + _c("12TH Science", [3]), ""),
	("Room 07", SUN, "11:00", "12:30", "Girls", _c(COMMERCE, [1, 2, 3]), ""),
	# Sunday, girls evening
	("Room 02", SUN, "15:00", "17:15", "Girls", _c("12TH Science", [1, 2]), ""),
	("Room 03", SUN, "15:45", "18:00", "Girls", _c("11TH Science", [1, 2]), ""),
]


def load_timetable():
	"""Add the management timetable. Slots already there (same room, days and times) are skipped.

	Where the sheet itself overlaps two classes in one room, the slot is still added (the
	sheet is what management decided) and the clash is returned so it can be checked.
	"""
	added, clashes = 0, []
	for room, days, start, end, gender, classes, notes in TIMETABLE:
		if frappe.db.exists("Room Allocation", {"room": room, "days": days, "from_time": start, "to_time": end}):
			continue
		doc = frappe.get_doc(
			{
				"doctype": "Room Allocation",
				"room": room,
				"days": days,
				"from_time": start,
				"to_time": end,
				"gender": gender,
				"class_type": "Individual" if len(classes) == 1 else "Combined",
				"classes": [{"standard": s, "batch": b} for s, b in classes],
				"notes": notes,
			}
		)
		try:
			doc.insert(ignore_permissions=True)
		except frappe.ValidationError as e:
			if "already used by" not in str(e):
				raise
			frappe.clear_messages()
			clashes.append(f"{room} {days} {start}-{end}: {frappe.utils.strip_html(str(e))}")
			doc.flags.allow_clash = True
			doc.insert(ignore_permissions=True)
		added += 1
	frappe.db.commit()
	return {"added": added, "clashes": clashes}
