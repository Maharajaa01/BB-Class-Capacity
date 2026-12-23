import unittest
from datetime import time

from bb_classcapacity import capacity

ROWS = [
	{"standard": "10TH", "batch": "I", "gender": "Boys", "count": 17},
	{"standard": "10TH", "batch": "I", "gender": "Girls", "count": 8},
	{"standard": "9TH", "batch": "II", "gender": "Boys", "count": 12},
	{"standard": "9TH", "batch": "II", "gender": "Girls", "count": 12},
	{"standard": "9TH", "batch": "II", "gender": None, "count": 1},
]


class TestCapacity(unittest.TestCase):
	def test_room_seats(self):
		# Rooms from the management seating chart.
		self.assertEqual(capacity.room_seats(7, 0, 1)["seats"], 14)  # Room 02, +2 extra
		self.assertEqual(capacity.room_seats(7, 0, 1)["extra_seats"], 2)
		self.assertEqual(capacity.room_seats(6, 1)["seats"], 15)  # Room 03
		self.assertEqual(capacity.room_seats(7, 1)["seats"], 17)  # Room 04
		self.assertEqual(capacity.room_seats(0, 11)["seats"], 33)  # Room 05
		self.assertEqual(capacity.room_seats(3, 4)["seats"], 18)  # Room 06 and 07
		self.assertEqual(capacity.room_seats(3, 4)["total_benches"], 7)
		self.assertEqual(capacity.room_seats(None, None)["max_seats"], 0)

	def test_fit_status(self):
		self.assertEqual(capacity.fit(14, 14, 2)["status"], "ok")
		self.assertEqual(capacity.fit(15, 14, 2)["status"], "tight")
		self.assertEqual(capacity.fit(16, 14, 2)["status"], "tight")
		over = capacity.fit(19, 14, 2)
		self.assertEqual(over["status"], "over")
		self.assertEqual(over["free_max"], -3)
		self.assertEqual(capacity.fit(15, 15)["free"], 0)
		self.assertEqual(capacity.fit(16, 15)["status"], "over")

	def test_parse_days(self):
		self.assertEqual(capacity.parse_days("sat, Mon,Mon"), ["Mon", "Sat"])
		self.assertEqual(capacity.parse_days(["Sunday", "tue"]), ["Tue", "Sun"])
		self.assertEqual(capacity.parse_days(""), [])

	def test_overlap_is_half_open(self):
		self.assertTrue(capacity.times_overlap(time(9), time(10, 30), time(10), time(11)))
		self.assertFalse(capacity.times_overlap(time(9), time(10), time(10), time(11)))

	def test_count_students(self):
		one = [{"standard": "10TH", "batch": "I"}]
		both = one + [{"standard": "9TH", "batch": "II"}]
		self.assertEqual(capacity.count_students(ROWS, one), {"total": 25, "boys": 17, "girls": 8})
		self.assertEqual(capacity.count_students(ROWS, one, "Girls"), {"total": 8, "boys": 0, "girls": 8})
		self.assertEqual(capacity.count_students(ROWS, both)["total"], 50)
		self.assertEqual(capacity.count_students(ROWS, both, "Boys")["total"], 29)

	def test_sorting(self):
		standards = ["11TH Science", "6TH", "10TH", "11TH Commerce", "Other"]
		self.assertEqual(sorted(standards, key=capacity.standard_sort_key), ["6TH", "10TH", "11TH Commerce", "11TH Science", "Other"])
		self.assertEqual(sorted(["IV", "II", "I"], key=capacity.batch_sort_key), ["I", "II", "IV"])


if __name__ == "__main__":
	unittest.main()
