import os
import unittest
from unittest.mock import patch
import ada


class AssistantTests(unittest.TestCase):
    @patch("ada.post", return_value=b'{"response":" Hola "}')
    def test_local_model(self, post):
        self.assertEqual(ada.ask("Saludos", "demo"), "Hola")
        url, body = post.call_args.args
        self.assertTrue(url.startswith("http://127.0.0.1:11434/"))
        self.assertEqual(body["prompt"], "Saludos")
        self.assertFalse(body["stream"])

    @patch("ada.post", return_value=b'{"response":""}')
    def test_empty_reply(self, post):
        with self.assertRaises(ValueError):
            ada.ask("Hola", "demo")

    @patch.dict(os.environ, {}, clear=True)
    @patch("ada.post")
    def test_missing_credentials(self, post):
        with self.assertRaises(ValueError):
            ada.speak("Hola")
        post.assert_not_called()

    @patch.dict(os.environ, ELEVENLABS_API_KEY="dummy", ELEVENLABS_VOICE_ID="demo")
    @patch("ada.os.startfile", create=True)
    @patch("ada.Path.write_bytes")
    @patch("ada.post", return_value=b"simulated audio")
    def test_voice_request(self, post, write, player):
        ada.speak("Hola")
        self.assertEqual(post.call_args.args[1]["text"], "Hola")
        write.assert_called_once_with(b"simulated audio")
