"""Endpoints for the Class Capacity app (/class-capacity).

Reading needs the Class Capacity User or Manager role; changing rooms and time slots
needs Class Capacity Manager (or System Manager).
"""

import json

import frappe
from frappe import _
from frappe.utils import cint, get_time, now_datetime

from bb_classcapacity import capacity
from bb_classcapacity.access import can_edit, require_access, require_edit
from bb_classcapacity.students import get_counts

ROOM_FIELDS = ["name", "room_name", "location", "short_benches", "long_benches", "extra_benches", "is_active", "notes"]


# ------------------------------------------------------------------ helpers


def _hhmm(value):
	return get_time(value).strftime("%H:%M") if value else None


def _students_meta(counts):
	return {
		"fetched_at": counts["fetched_at"],
		"error": counts["error"],
		"total": sum(r["count"] for r in counts["rows"]),
	}


def _load_slots(filters=None):
	"""Room Allocations with their classes, as plain dicts (no counts yet)."""
	slots = frappe.get_all(
		"Room Allocation",
		filters=filters or {},
		fields=["name", "room", "class_type", "gender", "days", "from_time", "to_time", "title", "notes"],
		order_by="from_time asc",
	)
	if not slots:
		return []
	classes = {}
	for row in frappe.get_all(
		"Room Allocation Class",
		filters={"parenttype": "Room Allocation", "parent": ["in", [s.name for s in slots]]},
		fields=["parent", "standard", "batch"],
		order_by="idx asc",
	):
		classes.setdefault(row.parent, []).append({"standard": row.standard, "batch": row.batch})
	for s in slots:
		s.days = capacity.parse_days(s.days)
		s.from_time = _hhmm(s.from_time)
		s.to_time = _hhmm(s.to_time)
		s.classes = classes.get(s.name, [])
	return slots


def _fit(students, room):
	return capacity.fit(students, room["seats"], room["extra_seats"])


def _with_counts(slot, rows, room):
	slot.count = capacity.count_students(rows, slot.classes, slot.gender)
	slot.fit = _fit(slot.count["total"], room)
	return slot


def _room_dict(room):
	return {**room, **capacity.room_seats(room.short_benches, room.long_benches, room.extra_benches)}


def _today_and_now():
	now = now_datetime()
	return capacity.DAYS[now.weekday()], now.strftime("%H:%M")


def _parse(value):
	return json.loads(value) if isinstance(value, str) else (value or {})


# ------------------------------------------------------------------ reading


@frappe.whitelist()
def get_rooms():
	"""Every room, with today's time slots and what is running in it right now."""
	require_access()
	counts = get_counts()
	today, now = _today_and_now()
	rooms = frappe.get_all("Class Room", fields=ROOM_FIELDS, order_by="is_active desc, room_name asc")
	by_room = {}
	for slot in _load_slots():
		by_room.setdefault(slot.room, []).append(slot)

	out = []
	for r in rooms:
		room = _room_dict(r)
		slots = by_room.get(r.name, [])
		todays = [_with_counts(s, counts["rows"], room) for s in slots if today in s.days]
		room["slot_count"] = len(slots)
		room["today"] = todays
		room["now"] = next((s for s in todays if s.from_time <= now < s.to_time), None)
		room["next"] = next((s for s in todays if s.from_time > now), None)
		room["problems"] = sum(
			1 for s in slots if _fit(capacity.count_students(counts["rows"], s.classes, s.gender)["total"], room)["status"] == "over"
		)
		out.append(room)

	active = [r for r in out if r["is_active"]]
	return {
		"rooms": out,
		"totals": {
			"rooms": len(active),
			"benches": sum(r["total_benches"] for r in active),
			"short_benches": sum(r["short_benches"] for r in active),
			"long_benches": sum(r["long_benches"] for r in active),
			"extra_benches": sum(r["extra_benches"] for r in active),
			"seats": sum(r["seats"] for r in active),
			"extra_seats": sum(r["extra_seats"] for r in active),
			"in_use_now": sum(1 for r in active if r["now"]),
		},
		"today": today,
		"now": now,
		"students": _students_meta(counts),
		"can_edit": can_edit(),
	}


@frappe.whitelist()
def get_room(name):
	"""One room with all its time slots, each with its student count and fit."""
	require_access()
	room = frappe.db.get_value("Class Room", name, ROOM_FIELDS, as_dict=True)
	if not room:
		frappe.throw(_("Room {0} was not found.").format(name), frappe.DoesNotExistError)
	counts = get_counts()
	room = _room_dict(room)
	today, now = _today_and_now()
	slots = [_with_counts(s, counts["rows"], room) for s in _load_slots({"room": name})]
	return {
		"room": room,
		"slots": slots,
		"today": today,
		"now": now,
		"students": _students_meta(counts),
		"can_edit": can_edit(),
	}


@frappe.whitelist()
def get_slot(name):
	require_access()
	slots = _load_slots({"name": name})
	if not slots:
		frappe.throw(_("This time slot was not found."), frappe.DoesNotExistError)
	return slots[0]


@frappe.whitelist()
def get_timetable(day=None):
	"""All active rooms and their time slots on one day of the week."""
	require_access()
	today, now = _today_and_now()
	day = (capacity.parse_days(day) or [today])[0]
	counts = get_counts()
	rooms = frappe.get_all("Class Room", filters={"is_active": 1}, fields=ROOM_FIELDS, order_by="room_name asc")
	by_room = {}
	for slot in _load_slots():
		if day in slot.days:
			by_room.setdefault(slot.room, []).append(slot)
	out = []
	for r in rooms:
		room = _room_dict(r)
		room["slots"] = [_with_counts(s, counts["rows"], room) for s in by_room.get(r.name, [])]
		out.append(room)
	return {"day": day, "today": today, "now": now, "rooms": out, "students": _students_meta(counts)}


@frappe.whitelist()
def get_classes(refresh=0):
	"""Active students per standard and batch (boys / girls), and the rooms each class uses."""
	require_access()
	counts = get_counts(refresh=cint(refresh))
	used = {}
	for slot in _load_slots():
		for c in slot.classes:
			used.setdefault((c["standard"], c["batch"]), []).append(
				{
					"name": slot.name,
					"room": slot.room,
					"days": slot.days,
					"from_time": slot.from_time,
					"to_time": slot.to_time,
					"gender": slot.gender,
					"class_type": slot.class_type,
				}
			)

	groups = {}
	for row in counts["rows"]:
		key = (row["standard"], row["batch"])
		g = groups.setdefault(key, {"standard": key[0], "batch": key[1], "boys": 0, "girls": 0, "total": 0})
		if row["gender"] == "Boys":
			g["boys"] += row["count"]
		elif row["gender"] == "Girls":
			g["girls"] += row["count"]
		g["total"] += row["count"]

	standards = {}
	for key in sorted(groups, key=lambda k: (capacity.standard_sort_key(k[0]), capacity.batch_sort_key(k[1]))):
		g = groups[key]
		g["slots"] = used.get(key, [])
		s = standards.setdefault(g["standard"], {"standard": g["standard"], "boys": 0, "girls": 0, "total": 0, "batches": []})
		s["batches"].append(g)
		for f in ("boys", "girls", "total"):
			s[f] += g[f]

	return {
		"standards": list(standards.values()),
		"students": _students_meta(counts),
		"not_allocated": sum(1 for k, g in groups.items() if not used.get(k)),
	}


# ------------------------------------------------------------------ changing


@frappe.whitelist(methods=["POST"])
def save_room(data):
	require_edit()
	data = _parse(data)
	room_name = (data.get("room_name") or "").strip()
	if not room_name:
		frappe.throw(_("Give the room a name."))
	name = data.get("name")
	if name:
		if room_name != name:
			if frappe.db.exists("Class Room", room_name):
				frappe.throw(_("Another room is already called {0}.").format(room_name))
			frappe.rename_doc("Class Room", name, room_name)
		doc = frappe.get_doc("Class Room", room_name)
	else:
		if frappe.db.exists("Class Room", room_name):
			frappe.throw(_("A room called {0} already exists.").format(room_name))
		doc = frappe.new_doc("Class Room")
		doc.room_name = room_name
	doc.location = (data.get("location") or "").strip()
	doc.short_benches = cint(data.get("short_benches"))
	doc.long_benches = cint(data.get("long_benches"))
	doc.extra_benches = cint(data.get("extra_benches"))
	doc.is_active = 1 if data.get("is_active", 1) else 0
	doc.notes = data.get("notes") or ""
	doc.save()
	return doc.name


@frappe.whitelist(methods=["POST"])
def delete_room(name):
	require_edit()
	frappe.delete_doc("Class Room", name)
	return True


@frappe.whitelist(methods=["POST"])
def save_slot(data):
	require_edit()
	data = _parse(data)
	doc = frappe.get_doc("Room Allocation", data["name"]) if data.get("name") else frappe.new_doc("Room Allocation")
	doc.room = data.get("room")
	doc.class_type = data.get("class_type") or "Individual"
	doc.gender = data.get("gender") or "Boys & Girls"
	doc.days = ",".join(capacity.parse_days(data.get("days")))
	doc.from_time = data.get("from_time")
	doc.to_time = data.get("to_time")
	doc.notes = data.get("notes") or ""
	doc.set("classes", [{"standard": c.get("standard"), "batch": c.get("batch")} for c in data.get("classes") or []])
	doc.save()
	return doc.name


@frappe.whitelist(methods=["POST"])
def delete_slot(name):
	require_edit()
	frappe.delete_doc("Room Allocation", name)
	return True
