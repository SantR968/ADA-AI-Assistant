"""ADA 2.0 | Conversación en español con memoria temporal."""
import argparse
import base64
import json
import os
import re
import subprocess
import time
import unicodedata
from urllib.error import HTTPError
from urllib.request import Request, urlopen

HOST = "http://127.0.0.1:11434"
MODEL = "qwen2.5:1.5b"
SYSTEM = ("Eres ADA, una asistente de voz. Habla en español mexicano, con respuestas "
          "breves y naturales, sin Markdown. No inventes datos sobre el usuario.")

# The response travels through stdin as data, never as executable PowerShell.
TTS = r"""
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
    $voices = @($s.GetInstalledVoices() | Where-Object {
        $_.Enabled -and $_.VoiceInfo.Culture.TwoLetterISOLanguageName -eq 'es'
    })
    if ($voices.Count -gt 0) { $s.SelectVoice($voices[0].VoiceInfo.Name) }
    $data = [Convert]::FromBase64String([Console]::In.ReadToEnd())
    $s.Speak([Text.Encoding]::UTF8.GetString($data))
} finally { $s.Dispose() }
"""


def speak(text):
    subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", TTS],
                   input=base64.b64encode(text.encode()), timeout=120, check=True)


def ask(text, history, model=MODEL):
    turn = {"role": "user", "content": text}
    payload = dict(model=model, stream=False,
                   messages=[dict(role="system", content=SYSTEM), *history, turn],
                   options=dict(num_predict=160, num_ctx=2048, num_gpu=0))
    request = Request(HOST + "/api/chat", json.dumps(payload).encode(),
                      {"Content-Type": "application/json"})
    with urlopen(request, timeout=120) as response:
        reply = json.load(response)["message"]["content"].strip()
    if not reply:
        raise ValueError("Respuesta vacía")
    history.extend([turn, dict(role="assistant", content=reply)])
    del history[:-12]
    return reply


def running():
    try:
        with urlopen(HOST + "/api/tags", timeout=2) as response:
            return "models" in json.load(response)
    except (OSError, ValueError, TypeError):
        return False


def start_server():
    if running():
        return None
    print("Iniciando Ollama con CPU...")
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="-1", OLLAMA_VULKAN="0",
               OLLAMA_HOST="127.0.0.1:11434")
    server = subprocess.Popen(["ollama", "serve"], env=env, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL)
    try:
        for _ in range(40):
            time.sleep(.5)
            if running():
                return server
            if server.poll() is not None:
                break
        raise OSError("Ollama no inició")
    except BaseException:
        if server.poll() is None:
            server.terminate()
        raise


def listen():
    import speech_recognition as sr
    rec = sr.Recognizer()
    rec.operation_timeout = 20
    try:
        with sr.Microphone() as source:
            print("Calibrando...")
            rec.adjust_for_ambient_noise(source, duration=.7)
            print("Habla ahora.", flush=True)
            audio = rec.listen(source, timeout=7, phrase_time_limit=15)
        return rec.recognize_google(audio, language="es-MX")
    except (sr.WaitTimeoutError, sr.UnknownValueError):
        print("No entendí. Intenta otra vez.")
        return ""
    except sr.RequestError as exc:
        raise OSError("Transcripción no disponible") from exc


def normalize(text):
    folded = unicodedata.normalize("NFD", text.casefold())
    return " ".join(re.findall(r"[a-z0-9]+", "".join(
        c for c in folded if not unicodedata.combining(c))))


def conversation(args):
    memory = []
    paused = args.wake
    print("ADA 2.0 | Adiós para salir · Borra memoria · Pausa · Ctrl+C para detener")
    if args.mic:
        print("El micrófono envía cada frase a Google, incluso durante la pausa.")
    while True:
        if paused:
            print("Di o escribe 'Hola Ada' para activar.")
        try:
            text = (listen() if args.mic else input("Tú: ")).strip()
        except (ImportError, OSError, AttributeError, ValueError):
            print("Micrófono o transcripción no disponibles. Sigue con el teclado.")
            args.mic = False
            continue
        if not text:
            continue
        if args.mic:
            print("Tú:", text)
        command = normalize(text)
        if command in {"adios", "adios ada", "salir", "hasta luego"}:
            print("ADA: ¡Hasta luego!")
            return
        if command in {"borra memoria", "borrar memoria", "olvida todo"}:
            memory.clear()
            print("Memoria de conversación borrada.")
            continue
        if paused:
            if command not in {"ada", "hola ada", "hola hada", "hola ida", "hola aida"}:
                continue
            paused = False
            reply = "Hola, soy Ada. ¿En qué te ayudo?"
        elif command in {"pausa", "descansa", "pausa ada"}:
            paused = True
            continue
        else:
            try:
                reply = ask(text, memory, args.model)
            except HTTPError as exc:
                print("Ollama HTTP", exc.code, "· Revisa el modelo con ollama list.")
                continue
            except (OSError, ValueError, KeyError, TypeError, AttributeError):
                print("Ollama no respondió correctamente. Revisa el servidor local.")
                continue
        print("ADA:", reply)
        if args.voice:
            try:
                speak(reply)
            except (OSError, subprocess.SubprocessError):
                args.voice = False
                print("Voz de Windows no disponible. Continúo por pantalla.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mic", action="store_true", help="Transcripción con Google")
    parser.add_argument("--voice", action="store_true", help="Voz local de Windows")
    parser.add_argument("--wake", action="store_true", help="Esperar el saludo Hola Ada")
    parser.add_argument("--start", action="store_true", help="Iniciar Ollama si hace falta")
    parser.add_argument("--model", default=MODEL)
    args = parser.parse_args()
    server = None
    try:
        if args.start:
            server = start_server()
        conversation(args)
    except (KeyboardInterrupt, EOFError):
        print("Sesión terminada.")
    except OSError:
        print("No pude iniciar Ollama. Comprueba que esté instalado y abre ollama serve.")
        return 1
    finally:
        if server is not None and server.poll() is None:
            server.terminate()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
