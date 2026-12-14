"""One-turn Spanish assistant. Text and local Ollama by default."""
import argparse
import json
import os
import sys
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen


def post(url, payload, headers=None):
    request = Request(url, data=json.dumps(payload).encode(),
                      headers={"Content-Type": "application/json", **(headers or {})})
    with urlopen(request, timeout=120) as response:
        return response.read()


def ask(text, model):
    data = post("http://127.0.0.1:11434/api/generate", {
        "model": model, "prompt": text, "stream": False,
        "system": "Eres ADA. Responde en español de forma breve y clara."
    })
    reply = json.loads(data)["response"].strip()
    if not reply:
        raise ValueError("Empty response")
    return reply


def speak(reply):
    key = os.environ.get("ELEVENLABS_API_KEY")
    voice = os.environ.get("ELEVENLABS_VOICE_ID")
    if not key or not voice:
        raise ValueError("Missing ElevenLabs credentials")
    audio = post("https://api.elevenlabs.io/v1/text-to-speech/" + quote(voice, safe=""),
                 {"text": reply, "model_id": "eleven_multilingual_v2"},
                 {"xi-api-key": key, "Accept": "audio/mpeg"})
    if not audio:
        raise ValueError("Empty audio")
    path = Path("ada_reply.mp3")
    path.write_bytes(audio)
    if sys.platform == "win32":
        os.startfile(str(path.resolve()))
    return path


def listen():
    import speech_recognition as sr
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            print("Calibrando...")
            recognizer.adjust_for_ambient_noise(source, duration=1)
            print("Habla ahora.")
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
        return recognizer.recognize_google(audio, language="es-MX")
    except (sr.WaitTimeoutError, sr.UnknownValueError, sr.RequestError) as exc:
        raise ValueError("Speech recognition failed") from exc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mic", action="store_true", help="Send speech to Google")
    parser.add_argument("--voice", action="store_true", help="Send reply to ElevenLabs")
    parser.add_argument("--model", default="llama3.2:1b")
    args = parser.parse_args()
    try:
        text = (listen() if args.mic else input("Tú: ")).strip()
    except (ImportError, AttributeError, OSError, ValueError, EOFError):
        print("Revisa el micrófono, la conexión y las dependencias o usa texto.")
        return 1
    if not text:
        return 1
    try:
        reply = ask(text, args.model)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        print("Revisa que Ollama esté activo y el modelo esté instalado.")
        return 1
    print("ADA:", reply)
    if args.voice:
        try:
            print("Audio:", speak(reply))
        except (ValueError, OSError):
            print("Revisa ELEVENLABS_API_KEY, ELEVENLABS_VOICE_ID, conexión y cuota.")
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
