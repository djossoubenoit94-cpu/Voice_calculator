"""Speech-to-text adapters. No fake transcription: errors are reported to the user."""
import io
import os
import speech_recognition as sr


def transcribe(audio_bytes: bytes, provider="google", language="fr-FR", api_key=None) -> str:
    if provider == "google":
        recognizer = sr.Recognizer()
        with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
            audio = recognizer.record(source)
        try:
            return recognizer.recognize_google(audio, language=language)
        except sr.UnknownValueError as exc:
            raise ValueError("La parole n'a pas été comprise. Réessayez plus clairement.") from exc
        except sr.RequestError as exc:
            raise RuntimeError(f"Service de reconnaissance vocale indisponible : {exc}") from exc
    if provider == "whisper":
        key = api_key or os.getenv("OPENAI_API_KEY")
        if not key:
            raise ValueError("Configurez OPENAI_API_KEY pour utiliser le fournisseur Whisper.")
        try:
            from openai import OpenAI
            client = OpenAI(api_key=key)
            result = client.audio.transcriptions.create(model="whisper-1", file=("audio.wav", audio_bytes), language="fr")
            return result.text
        except ImportError as exc:
            raise RuntimeError("Installez le paquet openai pour activer Whisper.") from exc
