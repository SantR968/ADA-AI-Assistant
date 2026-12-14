# ADA | Spanish voice assistant prototype

ADA handles one interaction per run. Type a question or speak in Mexican Spanish, get an answer from a local Ollama model, and optionally hear it through ElevenLabs. The Arduino button is a separate hardware experiment.

## Quick start on Windows

Install Python 3.11 and Ollama. With Ollama running, open PowerShell in the project folder:

```powershell
ollama pull llama3.2:1b
py -3.11 ada.py
```

Enter a question when prompted. Text mode uses the Python standard library and sends the prompt to Ollama on this computer. Use `--model NAME` to select another installed model.

## Optional voice features

For microphone input, install the dependencies in the microphone section below. For speech output, set **ELEVENLABS_API_KEY** and **ELEVENLABS_VOICE_ID** in your local environment. The script does not read .env files. Never commit credentials.

```powershell
.\.venv\Scripts\python.exe ada.py --mic
py -3.11 ada.py --voice
.\.venv\Scripts\python.exe ada.py --mic --voice
```

**Privacy and cost:** `--mic` sends speech to Google. `--voice` sends the answer to ElevenLabs, may use paid credits and overwrites `ada_reply.mp3`. Windows opens it in the default player. Use non-sensitive prompts. Keep generated audio out of version control.

## Original experiments

## 1. Transcribe a phrase

From the project folder on Windows, run these commands with Python 3.11 installed:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe prueba_microfono.py
```

Allow microphone access and stay quiet during the first second of calibration. When prompted, start speaking within five seconds. Recording is limited to eight seconds per phrase. The program prints the transcript and exits.

Example output for a successful recognition:

```text
Ajustando al ruido del ambiente...
Habla ahora. Tienes 5 segundos para empezar.
Reconociendo...
Dijiste: hola Ada
```

**Privacy:** Running the microphone script sends recorded speech to Google's online recognition service. Use a non-sensitive test phrase. The script does not save recordings to disk.

## 2. Test the button

On an Arduino Uno R3, connect a normally open push button between D2 and GND with the board unplugged. Open `Arduino_Ada/Arduino_Ada.ino` in Arduino IDE, connect the board, select the board and port, and upload. The internal pull-up keeps the input HIGH until the button connects it to ground.

| Button | D2 | Onboard LED |
| --- | --- | --- |
| Released | HIGH | Off |
| Pressed | LOW | On |

## Offline tests

Run `py -m unittest -v` on Windows or `python3 -m unittest -v` on macOS/Linux. The tests simulate speech recognition, silence, unclear speech, service failure and microphone errors. They use only the Python standard library and do not record audio or contact Google.

Additional tests check the Ollama request, empty responses, missing credentials and the ElevenLabs audio request using mocks. Live services, physical audio devices and the board still need local validation.

## Credits and next step

Santiago Román Villalobos Bolaños ([@SantR968](https://github.com/SantR968)) provided the microphone script and Arduino sketch. The sketch was transcribed from a screenshot. The new assistant integration, tests and documentation were prepared with AI assistance. A future step is to trigger one recording from the button over USB serial.
