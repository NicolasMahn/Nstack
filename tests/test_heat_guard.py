"""The steps the heat guard takes. Run: python3 -m unittest discover tests"""

import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
from unittest.mock import Mock, patch

loader = SourceFileLoader("heat_guard", str(Path(__file__).parent.parent / "bin" / "heat-guard"))
guard = module_from_spec(spec_from_loader("heat_guard", loader))
loader.exec_module(guard)

NORMAL, SAVER, Level = guard.NORMAL, guard.SAVER, guard.Level
CPU_LAST, GPU_LAST = len(guard.QUOTAS), len(guard.CLOCKS)
FIRST_CAP = Level(saver=True, cpu=1)
LONG = 10_000  # seconds on a step: every hold is over

HOT, WARM, COOL = [98] * 60, [75] * 60, [45] * 60
HEAVY, LIGHT = [52] * 60, [25] * 60


def next_level(level, seconds, temps, watts, gpu_busy=0, cpu_busy=32):
    return guard.next_level(level, seconds, temps, watts, gpu_busy, cpu_busy)


class NextLevel(unittest.TestCase):
    def test_one_busy_thread_reads_hot_but_is_not_trouble(self):
        self.assertEqual(next_level(NORMAL, LONG, HOT, LIGHT), NORMAL)

    def test_hot_under_heavy_load_turns_power_saver_on(self):
        self.assertEqual(next_level(NORMAL, LONG, HOT, HEAVY), SAVER)

    def test_a_short_heavy_burst_changes_nothing(self):
        self.assertEqual(next_level(NORMAL, LONG, COOL[:50] + HOT[:10], LIGHT[:50] + HEAVY[:10]), NORMAL)

    def test_heat_alone_counts_when_power_cannot_be_read(self):
        self.assertEqual(next_level(NORMAL, LONG, HOT, []), SAVER)

    def test_power_saver_gets_time_to_work_before_the_cap(self):
        self.assertEqual(next_level(SAVER, 19, HOT, HEAVY), SAVER)
        self.assertEqual(next_level(SAVER, 20, HOT, HEAVY), FIRST_CAP)

    def test_the_cap_tightens_one_step_at_a_time_and_stops_at_the_last(self):
        self.assertEqual(next_level(FIRST_CAP, 20, HOT, HEAVY), Level(True, cpu=2))
        last = Level(True, CPU_LAST, GPU_LAST)
        self.assertEqual(next_level(last, LONG, HOT, HEAVY), last)

    def test_a_hot_gpu_is_capped_and_cpu_jobs_are_left_alone(self):
        self.assertEqual(next_level(SAVER, 20, HOT, HEAVY, gpu_busy=100, cpu_busy=2), Level(True, gpu=1))

    def test_both_are_capped_when_both_are_busy(self):
        self.assertEqual(next_level(SAVER, 20, HOT, HEAVY, gpu_busy=100, cpu_busy=16), Level(True, cpu=1, gpu=1))

    def test_the_other_part_is_capped_when_the_busy_one_has_no_cap_left(self):
        self.assertEqual(next_level(Level(True, gpu=GPU_LAST), 20, HOT, HEAVY, gpu_busy=100, cpu_busy=2),
                         Level(True, cpu=1, gpu=GPU_LAST))
        self.assertEqual(next_level(Level(True, cpu=CPU_LAST), 20, HOT, HEAVY, gpu_busy=10, cpu_busy=4),
                         Level(True, cpu=CPU_LAST, gpu=1))

    def test_only_the_cpu_is_capped_when_the_gpu_cannot_be(self):
        self.assertEqual(next_level(SAVER, 20, HOT, HEAVY, gpu_busy=None, cpu_busy=2), FIRST_CAP)

    def test_a_step_is_held_for_a_minute_even_when_cool(self):
        self.assertEqual(next_level(SAVER, 59, COOL, LIGHT), SAVER)
        self.assertEqual(next_level(FIRST_CAP, 59, COOL, LIGHT), FIRST_CAP)
        self.assertEqual(next_level(SAVER, 60, COOL, LIGHT), NORMAL)

    def test_a_long_job_that_keeps_the_cpu_warm_keeps_its_step(self):
        self.assertEqual(next_level(FIRST_CAP, LONG, WARM, HEAVY), FIRST_CAP)

    def test_cooling_steps_down_one_at_a_time(self):
        self.assertEqual(next_level(Level(True, cpu=2, gpu=1), LONG, COOL, LIGHT), Level(True, cpu=1))
        self.assertEqual(next_level(Level(True, 0, 1), LONG, COOL, LIGHT), SAVER)
        self.assertEqual(next_level(SAVER, LONG, COOL, LIGHT), NORMAL)


class NoCapLeftBehind(unittest.TestCase):
    def test_a_driver_that_refuses_to_lift_the_gpu_cap_does_not_cap_the_cpu(self):
        with patch.object(guard, "set_quota") as set_quota:
            reached = guard.apply(NORMAL, Mock(), Mock(cap=Mock(return_value=False)))
        self.assertEqual(reached, NORMAL)
        set_quota.assert_called_once_with("")

    def test_the_gpu_cap_is_lifted_when_the_load_cannot_be_read(self):
        with tempfile.TemporaryDirectory() as folder:
            clock, mode = Path(folder, "pp_od_clk_voltage"), Path(folder, "power_dpm_force_performance_level")
            clock.touch()
            mode.write_text("manual")
            self.assertTrue(guard.Gpu(Path(folder)).cap(None))
            self.assertEqual(mode.read_text(), "auto")


if __name__ == "__main__":
    unittest.main()
