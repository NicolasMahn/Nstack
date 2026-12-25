"""When the T3 guard steps in. Run: python3 -m unittest discover tests"""

import json
import os
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
from unittest.mock import patch

loader = SourceFileLoader("t3_guard", str(Path(__file__).parent.parent / "bin" / "t3-guard"))
guard = module_from_spec(spec_from_loader("t3_guard", loader))
loader.exec_module(guard)
State = guard.State


class Look(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.runtime = Path(folder.name) / "server-runtime.json"
        patcher = patch.object(guard, "RUNTIME", self.runtime)
        patcher.start()
        self.addCleanup(patcher.stop)

    def write(self, pid):
        self.runtime.write_text(json.dumps({"pid": pid, "origin": "http://127.0.0.1:1"}))

    def test_no_runtime_file_means_it_was_closed_on_purpose(self):
        self.assertIs(guard.look(), State.CLOSED)

    def test_a_runtime_file_cut_off_by_a_crash(self):
        self.runtime.write_text('{"pid": 12')
        self.assertIs(guard.look(), State.CRASHED)

    def test_a_process_id_taken_over_by_another_program(self):
        self.write(os.getpid())
        with patch.object(Path, "read_bytes", return_value=b"/usr/bin/gnome-shell"):
            self.assertIs(guard.look(), State.CRASHED)

    def test_running_and_hung_differ_by_the_answer(self):
        self.write(os.getpid())
        with patch.object(guard, "is_t3", return_value=True):
            self.assertIs(guard.look(), State.HUNG)
            with patch.object(guard, "answers", return_value=True):
                self.assertIs(guard.look(), State.RUNNING)


class ShouldStart(unittest.TestCase):
    def test_never_when_closed_or_running(self):
        for state in (State.CLOSED, State.RUNNING):
            self.assertFalse(guard.should_start(state, 10_000, 0))

    def test_a_busy_pc_gets_more_time_than_a_crash(self):
        self.assertTrue(guard.should_start(State.CRASHED, guard.CRASHED_FOR, 0))
        self.assertFalse(guard.should_start(State.HUNG, guard.CRASHED_FOR, 0))
        self.assertTrue(guard.should_start(State.HUNG, guard.HUNG_FOR, 0))

    def test_gives_up_on_an_app_that_cannot_start(self):
        self.assertFalse(guard.should_start(State.CRASHED, 10_000, guard.TRIES))


if __name__ == "__main__":
    unittest.main()
