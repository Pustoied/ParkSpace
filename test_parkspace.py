import unittest
from datetime import date, time
from ParkSpace import ParkSpace


class TestAvailability(unittest.TestCase):

    def setUp(self):
        self.app = ParkSpace()
        self.day = date(2026, 11, 20)

        self.app.create_booking(
            "A-01", self.day, time(10, 0), time(11, 0)
        )

    def test_overlap(self):
        ok, _ = self.app.check_availability(
            "A-01", self.day, time(10, 30), time(12, 0)
        )
        self.assertFalse(ok)

    def test_zero_buffer(self):
        ok, _ = self.app.check_availability(
            "A-01", self.day, time(11, 0), time(12, 0)
        )
        self.assertFalse(ok)

    def test_five_minutes(self):
        ok, _ = self.app.check_availability(
            "A-01", self.day, time(11, 5), time(12, 0)
        )
        self.assertFalse(ok)

    def test_nine_minutes(self):
        ok, _ = self.app.check_availability(
            "A-01", self.day, time(11, 9), time(12, 0)
        )
        self.assertFalse(ok)

    def test_exactly_ten_minutes(self):
        ok, _ = self.app.check_availability(
            "A-01", self.day, time(11, 10), time(12, 0)
        )
        self.assertTrue(ok)

    def test_before_booking(self):
        ok, _ = self.app.check_availability(
            "A-01", self.day, time(9, 0), time(9, 50)
        )
        self.assertTrue(ok)

    def test_another_place(self):
        ok, _ = self.app.check_availability(
            "A-02", self.day, time(10, 0), time(11, 0)
        )
        self.assertTrue(ok)

    def test_block_conflict(self):
        ok, _ = self.app.block_place(
            "A-01", self.day, time(11, 5), time(12, 0)
        )
        self.assertFalse(ok)


if __name__ == "__main__":
    unittest.main()