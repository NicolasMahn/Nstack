"""When a heavy job may start. Run: python3 -m unittest discover tests"""

import json
import os
import subprocess
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path

TOOL = str(Path(__file__).parent.parent / "bin" / "heavy")
loader = SourceFileLoader("heavy", TOOL)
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

    def test_the_gpu_is_free_again_when_the_time_is_up_or_it_is_given_back(self):
        self.assertTrue(heavy.gpu_reserved([{"threads": 4, "gpu": True, "until": 300}], now=50))
        self.assertFalse(heavy.gpu_reserved([{"threads": 4, "gpu": True, "until": 300}], now=400))
        self.assertFalse(heavy.gpu_reserved([{"threads": 4, "gpu": False, "until": 300}], now=50))

    def test_a_job_from_before_gpu_reservations_holds_no_gpu(self):
        self.assertFalse(heavy.gpu_reserved([{"threads": 4, "until": 300}], now=50))


class Gpu(unittest.TestCase):
    """The real tool, in a registry of its own."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.env = os.environ | {"XDG_RUNTIME_DIR": folder.name}

    def heavy(self, *arguments):
        return subprocess.run([TOOL, *arguments], env=self.env, capture_output=True, text=True, timeout=20)

    def start(self, *arguments):
        job = subprocess.Popen([TOOL, *arguments, "sleep", "30"], env=self.env, stderr=subprocess.PIPE, text=True)
        self.addCleanup(job.stderr.close)
        self.addCleanup(job.wait)
        self.addCleanup(job.terminate)
        return job.stderr.readline().split()[-1]  # returns once it is reserved

    def test_one_gpu_job_at_a_time_while_cpu_jobs_still_start(self):
        first = self.start("--threads", "1", "--gpu")
        refused = self.heavy("--threads", "1", "--gpu", "true")
        self.assertEqual(refused.returncode, heavy.DOES_NOT_FIT)
        self.assertIn("the GPU is reserved", refused.stderr)

        second = self.start("--threads", "1")
        self.assertNotEqual(self.heavy("--change", second, "--gpu").returncode, 0)
        self.heavy("--change", first, "--threads", "0")
        self.assertEqual(self.heavy("--change", second, "--gpu").returncode, 0)

    def test_a_gpu_reservation_that_ran_out_is_not_extended_over_another_job(self):
        first = self.start("--threads", "1", "--gpu")
        path, = Path(self.env["XDG_RUNTIME_DIR"]).glob("heavy-reservations/*.json")
        path.write_text(json.dumps(json.loads(path.read_text()) | {"until": 0}))
        self.start("--threads", "1", "--gpu")
        self.assertNotEqual(self.heavy("--change", first, "--minutes", "30").returncode, 0)


if __name__ == "__main__":
    unittest.main()
