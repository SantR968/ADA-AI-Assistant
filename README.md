# ADA 2.0 · Spanish voice assistant

ADA runs Qwen locally through Ollama and reads replies using Windows Speech. It keeps the last six exchanges in RAM and requires no ElevenLabs account or API key. This portfolio prototype was developed with AI assistance.

## Inicio rápido en Windows

Extrae todos los archivos en una carpeta nueva. Usa Python 3.13, Windows PowerShell 5.1 y Ollama con el modelo local qwen2.5:1.5b. Si ya probaste el micrófono y el modelo de ADA 1, puedes abrir directamente uno de los dos archivos.

| Archivo | Uso |
|---|---|
| Iniciar_ADA.bat | Espera “Habla ahora”, di “Hola Ada” y espera el saludo antes de tu pregunta. |
| ADA_Teclado.bat | Escribe tus preguntas y escucha las respuestas. Funciona sin internet con el modelo instalado. |

Cada acceso intenta iniciar Ollama si hace falta. Si Windows oculta las extensiones, busca Iniciar_ADA o ADA_Teclado. Si la consola falla, abre PowerShell en esta carpeta y ejecuta el comando correspondiente de abajo.

- **Pausa** espera otro saludo. El micrófono sigue activo y Google sigue recibiendo las frases.
- **Borra memoria** elimina el historial del modelo. Lo ya impreso sigue en pantalla.
- **Adiós**, **salir** o **Ctrl+C** terminan la sesión. Usa Ctrl+C para detener de inmediato la escucha.
- Si falla el reconocimiento, continúa por teclado. Reinicia para recuperar el micrófono.

## Setup and tests

Run only the missing installation steps. The microphone dependency is optional for keyboard use.

~~~powershell
ollama list
ollama pull qwen2.5:1.5b
python -m pip install -r requirements.txt
~~~

From the extracted directory, choose one command at a time.

~~~powershell
python ada.py --start --mic --voice --wake
python ada.py --start --voice
python ada.py --start
python -m unittest -v
~~~

The launcher reuses an existing local server or starts a CPU-only instance. Requests use a 2048-token context, so the model may lose details in long sessions. If CUDA errors recur, quit the tray instance and reopen the launcher. The default voice falls back to Windows' default if no Spanish voice is available.

## Privacy and limits

Microphone mode uses SpeechRecognition's Google service for es-MX transcription. It requires internet and availability is not guaranteed. The greeting is matched **after** transcription. Keep sensitive speech out of microphone mode. Keyboard mode skips this service. The app writes no audio or conversation files. No credentials are needed.

Offline tests simulate external services and hardware. For a manual check, introduce yourself, ask for your name, clear memory and exit. The Arduino sketch is a separate button and LED experiment.
