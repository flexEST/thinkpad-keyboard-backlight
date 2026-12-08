import io
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import keyboard_light as light
import keyboard_manual as manual


class BacklightTests(unittest.TestCase):
    fake = Path("kb_light.exe")

    @patch.object(light.time, "sleep")
    @patch.object(light, "command", side_effect=[1, 0, 0, 0, 0, 0])
    def test_blink_restores_low(self, command, sleep):
        light.blink(self.fake, times=2, delay=0.5)
        self.assertEqual([c.args[1] for c in command.call_args_list], list("?20201"))
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [0.5] * 4)

    @patch.object(light.time, "sleep", side_effect=KeyboardInterrupt)
    @patch.object(light, "command", side_effect=[2, 0, 0])
    def test_restore_after_interruption(self, command, _):
        with self.assertRaises(KeyboardInterrupt):
            light.blink(self.fake)
        self.assertEqual([c.args[1] for c in command.call_args_list], list("?22"))

    @patch.object(light, "command", return_value=9)
    def test_invalid_status_does_not_change_brightness(self, command):
        with self.assertRaisesRegex(RuntimeError, "unexpected code 9"):
            light.blink(self.fake)
        command.assert_called_once_with(self.fake, "?")

    @patch.object(light, "command", side_effect=[1, 9, 0])
    def test_setting_failure_still_restores(self, command):
        with self.assertRaisesRegex(RuntimeError, "exit 9"):
            light.blink(self.fake)
        self.assertEqual([c.args[1] for c in command.call_args_list], list("?21"))

    @patch.object(light, "command")
    def test_invalid_delay(self, command):
        with self.assertRaises(ValueError):
            light.blink(self.fake, delay=float("nan"))
        command.assert_not_called()

    @patch.object(subprocess, "run")
    def test_explicit_path_and_timeout(self, run):
        with tempfile.TemporaryDirectory(prefix="backlight test ") as folder:
            exe = Path(folder) / self.fake
            exe.touch()
            run.side_effect = subprocess.TimeoutExpired(["kb_light.exe"], 10)
            with self.assertRaises(RuntimeError):
                light.command(exe, "?")
            run.assert_called_once_with(
                [str(exe.resolve()), "?"], check=False, shell=False, timeout=10
            )

    @patch.object(manual, "set_light")
    @patch.object(manual, "status", return_value=2)
    def test_manual_status_and_low(self, status, set_light):
        with patch("sys.stdout", new_callable=io.StringIO) as output:
            self.assertEqual(manual.main(["status"]), 0)
            self.assertEqual(output.getvalue().strip(), "high")
        status.assert_called_once_with(light.DEFAULT_EXE)
        self.assertEqual(manual.main(["low"]), 0)
        set_light.assert_called_once_with(light.DEFAULT_EXE, 1)


if __name__ == "__main__":
    unittest.main()
