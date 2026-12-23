"""Seating rules. Kept free of Frappe so they are easy to read and test.

Seat counts are set by management (BB Academy seating chart):
a short bench seats 2, a long bench seats 3. Some rooms also keep extra short benches
that are only used when the regular seats run out.

A time slot "fits" when its students have a regular seat; "tight" when they only fit by
using the extra benches; "over" when even the extra benches are not enough.
"""

import re

SHORT_SEATS = 2
LONG_SEATS = 3
DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
GENDERS = ("Boys & Girls", "Boys", "Girls")
CLASS_TYPES = ("Individual", "Combined")


def _n(value):
	return max(int(value or 0), 0)


def room_seats(short_benches, long_benches, extra_benches=0):
	"""Benches and seats of a room. Extra benches are short (2-seat) benches kept aside."""
	short, long_, extra = _n(short_benches), _n(long_benches), _n(extra_benches)
	seats = short * SHORT_SEATS + long_ * LONG_SEATS
	extra_seats = extra * SHORT_SEATS
	return {
		"short_benches": short,
		"long_benches": long_,
		"extra_benches": extra,
		"total_benches": short + long_ + extra,
		"seats": seats,
		"extra_seats": extra_seats,
		"max_seats": seats + extra_seats,
	}


def fit(students, seats, extra_seats=0):
	"""How a group of students sits in a room with this many regular and extra seats."""
	students = _n(students)
	seats, extra_seats = _n(seats), _n(extra_seats)
	if students <= seats:
		status = "ok"
	elif students <= seats + extra_seats:
		status = "tight"
	else:
		status = "over"
	return {
		"students": students,
		"seats": seats,
		"max_seats": seats + extra_seats,
		"free": seats - students,
		"free_max": seats + extra_seats - students,
		"status": status,
	}


def parse_days(value):
	"""'Mon, sat,Mon' -> ['Mon', 'Sat'] in week order. Unknown names are dropped."""
	if isinstance(value, (list, tuple)):
		parts = value
	else:
		parts = (value or "").split(",")
	wanted = {str(p).strip()[:3].title() for p in parts if str(p).strip()}
	return [d for d in DAYS if d in wanted]


def times_overlap(start_a, end_a, start_b, end_b):
	"""Half-open ranges: a slot ending at 10:00 and one starting at 10:00 do not clash."""
	return start_a < end_b and start_b < end_a


def standard_sort_key(standard):
	"""'6TH' < '10TH' < '11TH Commerce' < '11TH Science'; names without a number go last."""
	text = standard or ""
	match = re.match(r"\s*(\d+)", text)
	return (int(match.group(1)) if match else 999, text.lower())


def batch_sort_key(batch):
	roman = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8, "IX": 9, "X": 10}
	text = (batch or "").strip()
	if text.upper() in roman:
		return (roman[text.upper()], text)
	match = re.match(r"\s*(\d+)", text)
	return (int(match.group(1)) if match else 999, text.lower())


def count_students(rows, classes, gender="Boys & Girls"):
	"""Head-count for a slot from tuition-site count rows.

	rows: [{"standard", "batch", "gender", "count"}]; classes: [{"standard", "batch"}].
	Returns {"total", "boys", "girls"} for the slot's gender choice.
	"""
	wanted = {((c.get("standard") or "").strip(), (c.get("batch") or "").strip()) for c in classes}
	boys = girls = other = 0
	for row in rows:
		if ((row.get("standard") or "").strip(), (row.get("batch") or "").strip()) not in wanted:
			continue
		n = int(row.get("count") or 0)
		if row.get("gender") == "Boys":
			boys += n
		elif row.get("gender") == "Girls":
			girls += n
		else:
			other += n
	if gender == "Boys":
		girls = other = 0
	elif gender == "Girls":
		boys = other = 0
	return {"total": boys + girls + other, "boys": boys, "girls": girls}
