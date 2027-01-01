import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import requests

from assistant import notes, system
from assistant.commands import dispatch
from assistant.speech import Voice
from main import main


class AssistantTests(unittest.TestCase):
    def test_notes_and_case(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(notes, "HOME", Path(tmp)),
        ):
            self.assertEqual(dispatch("note"), "No notes yet.")
            dispatch("Write a note Check CPU time")
            dispatch("write a note Buy Tea")
            result = dispatch("read notes")
            self.assertIn("Check CPU time", result)
            self.assertIn("Buy Tea", result)

    def test_no_battery(self):
        with patch.object(
            system.psutil, "sensors_battery", return_value=None, create=True
        ):
            self.assertIn("Battery unavailable", dispatch("cpu"))

    @patch("assistant.search.webbrowser.open", return_value=True)
    def test_encoded_search(self, browser):
        dispatch("search google C++ & Python")
        browser.assert_called_once_with(
            "https://www.google.com/search?q=C%2B%2B+%26+Python"
        )

    @patch("assistant.search.requests.get")
    @patch.dict(os.environ, clear=True)
    def test_missing_config(self, get):
        self.assertIn("NEWS_API_KEY", dispatch("news"))
        self.assertIn("WOLFRAM_APP_ID", dispatch("calculate 2+2"))
        get.assert_not_called()

    @patch("assistant.search.requests.get", side_effect=requests.Timeout("private url"))
    def test_network_error(self, get):
        self.assertNotIn("private", dispatch("wikipedia Earth"))
        self.assertEqual(get.call_args.kwargs["timeout"], 8)

    @patch("assistant.commands.time.sleep")
    def test_pause(self, sleep):
        for value in ("-1", "301", "0", "infinite"):
            dispatch("stop listening " + value)
        sleep.assert_not_called()
        dispatch("stop listening 5 seconds")
        sleep.assert_called_once_with(5)

    @patch("assistant.system.subprocess.run")
    def test_power_disabled(self, run):
        for action in system.POWER:
            self.assertIn("disabled", dispatch(action))
        dispatch("please restart", allow_power=True)
        run.assert_not_called()

    @patch("assistant.system.platform.system", return_value="Windows")
    @patch("assistant.system.shutil.which", return_value="shutdown.exe")
    @patch("assistant.system.sys.stdin.isatty", return_value=True)
    @patch("builtins.input", side_effect=["yes", "restart"])
    @patch("assistant.system.subprocess.run")
    def test_power_confirmation(self, run, *mocks):
        self.assertEqual(dispatch("restart", True), "Cancelled.")
        run.assert_not_called()
        dispatch("restart", True)
        run.assert_called_once_with(["shutdown.exe", "/r", "/t", "0"], check=True)

    def test_listening_timeout(self):
        from unittest.mock import MagicMock

        voice = Voice.__new__(Voice)
        voice.microphone = MagicMock()
        voice.sr = Mock(WaitTimeoutError=TimeoutError)
        voice.recognizer = Mock()
        voice.recognizer.listen.side_effect = TimeoutError
        self.assertEqual(voice.listen(), "")
        voice.recognizer.recognize_google.assert_not_called()

    @patch("main.Voice", side_effect=ImportError)
    @patch("sys.argv", ["main.py", "--voice"])
    @patch("builtins.input", return_value="quit")
    @patch("builtins.print")
    def test_audio_fallback(self, output, *mocks):
        main()
        output.assert_any_call("Audio unavailable. Using text mode.")
