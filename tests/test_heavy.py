"""When a heavy job may start. Run: python3 -m unittest discover tests"""

import unittest
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path

loader = SourceFileLoader("heavy", str(Path(__file__).parent.parent / "bin" / "heavy"))
heavy = module_from_spec(spec_from_loader("heavy", loader))
loader.exec_module(heavy)


def fits(wanted, reserved, busy):
    return heavy.fits(wanted, reserved, busy, total=32)


class Fits(unittest.TestCase):
    def test_a_job_starts_next_to_another_when_both_fit(self):
        self.assertTrue(fits(16, reserved=8, busy=8))

    def test_a_job_waits_when_too_much_is_reserved(self):
        self.assertFalse(fits(16, reserved=24, busy=24))

    def test_an_emulator_that_is_still_starting_counts_in_full(self):
        self.assertFalse(fits(28, reserved=8, busy=1))

    def test_what_runs_without_a_reservation_counts_too(self):
        self.assertFalse(fits(16, reserved=4, busy=20))

    def test_a_job_never_waits_when_nothing_is_reserved(self):
        self.assertTrue(fits(32, reserved=0, busy=30))


class Reserved(unittest.TestCase):
    def test_a_reservation_stops_counting_when_its_time_is_up(self):
        jobs = [{"threads": 8, "until": 100}, {"threads": 6, "until": 300}]
        self.assertEqual(heavy.reserved(jobs, now=50), 14)
        self.assertEqual(heavy.reserved(jobs, now=200), 6)

    def test_threads_given_back_do_not_count(self):
        self.assertEqual(heavy.reserved([{"threads": 0, "until": 300}], now=50), 0)


if __name__ == "__main__":
    unittest.main()
