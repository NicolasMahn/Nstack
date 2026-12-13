"""The steps the heat guard takes. Run: python3 -m unittest discover tests"""

import unittest
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path

loader = SourceFileLoader("heat_guard", str(Path(__file__).parent.parent / "bin" / "heat-guard"))
guard = module_from_spec(spec_from_loader("heat_guard", loader))
loader.exec_module(guard)

NORMAL, SAVER, LAST = guard.NORMAL, guard.SAVER, guard.LAST
FIRST_CAP = SAVER + 1
LONG = 10_000  # seconds on a step: every hold is over

HOT, WARM, COOL = [98] * 60, [75] * 60, [45] * 60
HEAVY, LIGHT = [52] * 60, [25] * 60


class NextLevel(unittest.TestCase):
    def test_one_busy_thread_reads_hot_but_is_not_trouble(self):
        self.assertEqual(guard.next_level(NORMAL, LONG, HOT, LIGHT), NORMAL)

    def test_hot_under_heavy_load_turns_power_saver_on(self):
        self.assertEqual(guard.next_level(NORMAL, LONG, HOT, HEAVY), SAVER)

    def test_a_short_heavy_burst_changes_nothing(self):
        self.assertEqual(guard.next_level(NORMAL, LONG, COOL[:50] + HOT[:10], LIGHT[:50] + HEAVY[:10]), NORMAL)

    def test_heat_alone_counts_when_power_cannot_be_read(self):
        self.assertEqual(guard.next_level(NORMAL, LONG, HOT, []), SAVER)

    def test_power_saver_gets_time_to_work_before_the_cap(self):
        self.assertEqual(guard.next_level(SAVER, 19, HOT, HEAVY), SAVER)
        self.assertEqual(guard.next_level(SAVER, 20, HOT, HEAVY), FIRST_CAP)

    def test_the_cap_tightens_one_step_at_a_time_and_stops_at_the_last(self):
        self.assertEqual(guard.next_level(FIRST_CAP, 20, HOT, HEAVY), FIRST_CAP + 1)
        self.assertEqual(guard.next_level(LAST, LONG, HOT, HEAVY), LAST)

    def test_a_step_is_held_for_a_minute_even_when_cool(self):
        self.assertEqual(guard.next_level(SAVER, 59, COOL, LIGHT), SAVER)
        self.assertEqual(guard.next_level(FIRST_CAP, 59, COOL, LIGHT), FIRST_CAP)
        self.assertEqual(guard.next_level(SAVER, 60, COOL, LIGHT), NORMAL)

    def test_a_long_job_that_keeps_the_cpu_warm_keeps_its_step(self):
        self.assertEqual(guard.next_level(FIRST_CAP, LONG, WARM, HEAVY), FIRST_CAP)

    def test_cooling_steps_down_one_at_a_time(self):
        self.assertEqual(guard.next_level(LAST, LONG, COOL, LIGHT), LAST - 1)
        self.assertEqual(guard.next_level(FIRST_CAP, LONG, COOL, LIGHT), SAVER)
        self.assertEqual(guard.next_level(SAVER, LONG, COOL, LIGHT), NORMAL)


if __name__ == "__main__":
    unittest.main()
