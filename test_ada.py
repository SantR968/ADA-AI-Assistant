import io
import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import ada


def options(**values):
    return SimpleNamespace(**dict(dict(mic=False, voice=False, wake=False, model=ada.MODEL), **values))


class AssistantTests(unittest.TestCase):
    def test_history(self):
        history = []
        with patch('ada.urlopen', side_effect=lambda *a, **k: io.BytesIO(
                b'{"message":{"content":"Hola"}}')) as request:
            for i in range(8):
                ada.ask(str(i), history)
            sent = json.loads(request.call_args.args[0].data)
            self.assertEqual(sent['messages'][1]['content'], '1')
            self.assertEqual(sent['options']['num_gpu'], 0)
            self.assertEqual(len(history), 12)
            self.assertEqual(history[0]['content'], '2')

    def test_empty(self):
        history = []
        with patch('ada.urlopen', return_value=io.BytesIO(b'{"message":{"content":" "}}')):
            with self.assertRaises(ValueError):
                ada.ask("hello", history)
        self.assertEqual(history, [])

    def test_voice(self):
        text = "¡México! $variable 'hola'"
        with patch('ada.subprocess.run') as run:
            ada.speak(text)
        self.assertEqual(ada.base64.b64decode(run.call_args.kwargs['input']).decode(), text)
        self.assertNotIn(text, run.call_args.args[0])

    def test_wake(self):
        with patch('ada.listen', side_effect=['ruido','Hola Ida','pausa','otra','Hola Ada','adiós']), \
             patch('ada.ask') as ask, patch('ada.speak') as speak:
            ada.conversation(options(mic=True, wake=True, voice=True))
        ask.assert_not_called()
        self.assertEqual(speak.call_count, 2)

    def test_clear(self):
        def fake(text, history, model):
            self.assertFalse(history)
            history.append(text)
            return 'ok'
        with patch('builtins.input', side_effect=['uno','borra memoria','dos','salir']), \
             patch('ada.ask', side_effect=fake):
            ada.conversation(options())

    def test_fallback(self):
        with patch('ada.listen', side_effect=OSError), \
             patch('builtins.input', side_effect=['a','b','c','salir']), \
             patch('ada.ask', side_effect=[OSError(),'ok','ok']) as ask, \
             patch('ada.speak', side_effect=OSError) as speak:
            ada.conversation(options(mic=True, voice=True))
        self.assertEqual(ask.call_count, 3)
        speak.assert_called_once()

    def test_existing_server(self):
        with patch('ada.running', return_value=True), patch('ada.subprocess.Popen') as launch:
            self.assertIsNone(ada.start_server())
            launch.assert_not_called()
