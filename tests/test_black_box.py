"""When a record counts as a crash. Run: python3 -m unittest discover tests"""

import os
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
from unittest.mock import patch

loader = SourceFileLoader("black_box", str(Path(__file__).parent.parent / "bin" / "black-box"))
box = module_from_spec(spec_from_loader("black_box", loader))
loader.exec_module(box)


class KeepCrashes(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def boot(self, name, *lines):
        for line in lines:
            box.write(self.folder / f"boot-{name}.log", line)

    def test_a_record_that_just_ends_is_a_crash_and_is_kept(self):
        self.boot("old", "46 °C")
        crash, = box.keep_crashes(self.folder, "new")
        self.assertIn("46 °C", crash.read_text())
        self.assertEqual(box.keep_crashes(self.folder, "new"), [])  # reported once

    def test_a_normal_shutdown_is_not_a_crash(self):
        self.boot("old", "46 °C", box.STOPPED)
        self.assertEqual(box.keep_crashes(self.folder, "new"), [])

    def test_a_crash_after_the_recorder_was_restarted_is_a_crash(self):
        self.boot("old", "46 °C", box.STOPPED, "50 °C")
        self.assertEqual(len(box.keep_crashes(self.folder, "new")), 1)

    def test_the_record_of_this_boot_is_left_alone(self):
        self.boot("new", "46 °C")
        self.assertEqual(box.keep_crashes(self.folder, "new"), [])
        self.assertTrue((self.folder / "boot-new.log").exists())


class MayAsk(unittest.TestCase):
    def test_a_second_crash_within_the_hour_is_investigated_later(self):
        with tempfile.TemporaryDirectory() as name:
            asked, waiting = Path(name) / "asked", Path(name) / "waiting"
            with patch.object(box, "ASKED", asked), patch.object(box, "WAITING", waiting):
                waiting.touch()
                self.assertTrue(box.may_ask(1000))
                asked.touch()
                os.utime(asked, (1000, 1000))
                self.assertFalse(box.may_ask(1000 + box.QUIET - 1))
                self.assertTrue(box.may_ask(1000 + box.QUIET))
                waiting.unlink()
                self.assertFalse(box.may_ask(1000 + box.QUIET))


if __name__ == "__main__":
    unittest.main()
