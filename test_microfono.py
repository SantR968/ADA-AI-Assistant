"""Offline checks of the original microphone script with simulated audio."""
import io
import runpy
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import MagicMock, patch


class MicrophoneTests(unittest.TestCase):
    def setUp(self):
        self.sr = MagicMock()
        for name in ("WaitTimeoutError", "UnknownValueError", "RequestError"):
            setattr(self.sr, name, type(name, (Exception,), {}))
        self.rec = self.sr.Recognizer.return_value

    def execute(self):
        output = io.StringIO()
        with patch.dict("sys.modules", speech_recognition=self.sr), redirect_stdout(output):
            runpy.run_path(str(Path(__file__).with_name("prueba_microfono.py")))
        return output.getvalue()

    def test_spanish_and_limits(self):
        self.rec.recognize_google.return_value = "hola Ada"
        self.assertIn("Dijiste: hola Ada", self.execute())
        mic = self.sr.Microphone.return_value.__enter__.return_value
        self.rec.adjust_for_ambient_noise.assert_called_once_with(mic, duration=1)
        self.rec.listen.assert_called_once_with(mic, timeout=5, phrase_time_limit=8)
        self.rec.recognize_google.assert_called_once_with(
            self.rec.listen.return_value, language="es-MX"
        )

    def test_silence(self):
        self.rec.listen.side_effect = self.sr.WaitTimeoutError()
        self.assertIn("No detecté", self.execute())
        self.rec.recognize_google.assert_not_called()

    def test_unclear(self):
        self.rec.recognize_google.side_effect = self.sr.UnknownValueError()
        self.assertIn("No entendí", self.execute())

    def test_service_unavailable(self):
        self.rec.recognize_google.side_effect = self.sr.RequestError()
        self.assertIn("No pude conectar", self.execute())

    def test_device_error(self):
        self.sr.Microphone.side_effect = OSError("offline")
        self.assertIn("No pude acceder al micrófono", self.execute())
