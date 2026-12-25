"""Who may use the phone. Run: python3 -m unittest discover tests"""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

BIN = Path(__file__).parent.parent / "bin"
IDLE = 10 * 60

# Answers like the SDK's adb, with whichever device the test plugged in.
FAKE_ADB = """#!/bin/sh
case "$*" in
  *get-serialno) echo "$FAKE_SERIAL" ;;
  *) echo "ran $*" ;;
esac
"""


class Phone(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        sdk = self.home / "Android/Sdk/platform-tools/adb"
        sdk.parent.mkdir(parents=True)
        sdk.write_text(FAKE_ADB)
        sdk.chmod(0o755)

    def run_as(self, session, tool, *arguments, serial="PHONE"):
        env = {"PATH": os.environ["PATH"], "HOME": str(self.home), "XDG_RUNTIME_DIR": str(self.home),
               "FAKE_SERIAL": serial, "T3CODE_THREAD_ID": session}
        return subprocess.run([BIN / tool, *arguments], env=env, capture_output=True, text=True, timeout=20)

    def assert_runs(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ran ", result.stdout)

    def test_using_the_phone_keeps_other_sessions_off_it(self):
        self.assert_runs(self.run_as("one", "adb", "-s", "PHONE", "shell", "input", "tap", "1", "2"))
        refused = self.run_as("two", "adb", "install", "app.apk")
        self.assertEqual(refused.returncode, 75)
        self.assertEqual(refused.stdout, "")
        self.assertIn("session one", refused.stderr)
        self.assert_runs(self.run_as("one", "adb", "install", "app.apk"))

    def test_waiting_for_the_phone_first_is_no_way_around_a_claim(self):
        self.run_as("one", "phone", "claim")
        refused = self.run_as("two", "adb", "wait-for-device", "shell", "input", "tap", "1", "2")
        self.assertEqual(refused.returncode, 75)

    def test_a_released_phone_is_free(self):
        self.run_as("one", "phone", "claim")
        self.run_as("two", "phone", "release")
        self.assertEqual(self.run_as("two", "phone", "claim").returncode, 75)
        self.run_as("one", "phone", "release")
        self.assertEqual(self.run_as("two", "phone", "claim").returncode, 0)

    def test_looking_and_emulators_need_no_claim(self):
        self.assert_runs(self.run_as("one", "adb", "devices"))
        self.assert_runs(self.run_as("one", "adb", "shell", "ls", serial="emulator-5554"))
        self.assertIn("free", self.run_as("one", "phone").stdout)

    def test_nicolas_is_never_refused_and_claims_nothing(self):
        self.assert_runs(self.run_as("", "adb", "shell", "ls"))
        self.assertIn("free", self.run_as("", "phone").stdout)
        self.run_as("one", "phone", "claim")
        self.assert_runs(self.run_as("", "adb", "shell", "ls"))


class Claimed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from importlib.machinery import SourceFileLoader
        from importlib.util import module_from_spec, spec_from_loader
        loader = SourceFileLoader("phone", str(BIN / "phone"))
        cls.phone = module_from_spec(spec_from_loader("phone", loader))
        loader.exec_module(cls.phone)

    def claimed(self, until, session, now):
        return self.phone.claimed({"session": "one", "where": "", "until": until}, session, 10, now, "")

    def test_a_claim_left_alone_runs_out(self):
        self.assertEqual(self.claimed(until=100, session="two", now=99)["session"], "one")
        self.assertEqual(self.claimed(until=100, session="two", now=100)["session"], "two")

    def test_use_extends_a_claim_but_never_shortens_it(self):
        self.assertEqual(self.claimed(until=100, session="one", now=50)["until"], 50 + IDLE)
        self.assertEqual(self.claimed(until=5000, session="one", now=50)["until"], 5000)


if __name__ == "__main__":
    unittest.main()
