import speech_recognition as sr

reconocedor = sr.Recognizer()

try:
    with sr.Microphone() as microfono:
        print("Ajustando al ruido del ambiente...")
        reconocedor.adjust_for_ambient_noise(microfono, duration=1)

        print("Habla ahora. Tienes 5 segundos para empezar.")
        audio = reconocedor.listen(
            microfono,
            timeout=5,
            phrase_time_limit=8
        )

    print("Reconociendo...")
    texto = reconocedor.recognize_google(
        audio,
        language="es-MX"
    )

    print("Dijiste:", texto)

except sr.WaitTimeoutError:
    print("No detecté que hablaras. Ejecuta de nuevo.")

except sr.UnknownValueError:
    print("No entendí la frase. Intenta hablar más claro.")

except sr.RequestError:
    print("No pude conectar con el servicio de reconocimiento.")

except OSError as error:
    print("No pude acceder al micrófono:", error)