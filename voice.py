import speech_recognition as sr
import pyttsx3
import eel
import re
from backend.utils import detect_language

# Initialize TTS engine once
_engine = None

def get_engine():
    global _engine
    if _engine is None:
        _engine = pyttsx3.init()
        _engine.setProperty('rate', 160)
    return _engine

def speak(text: str, lang: str = "en"):
    """
    Speak the full text (your original version).
    """
    engine = get_engine()

    # Select language-specific voice if available
    voices = engine.getProperty('voices')
    for v in voices:
        if lang == "hi" and "Hindi" in v.name:
            engine.setProperty("voice", v.id)
            break
        if lang == "te" and "Telugu" in v.name:
            engine.setProperty("voice", v.id)
            break

    # 🔹 Split into sentences to avoid freeze
    chunks = re.split(r'(?<=[.!?]) +', text)
    for chunk in chunks:
        if chunk.strip():
            engine.say(chunk.strip())

    engine.runAndWait()
    eel.DisplayMessage(f"Spoken: {text[:100]}...")

def listen_once(timeout=10, phrase_time_limit=10, language="en-IN"):
    """
    Always create a fresh recognizer+mic for each query.
    """
    r = sr.Recognizer()
    with sr.Microphone() as source:
        eel.DisplayMessage("🎤 Listening...")
        r.adjust_for_ambient_noise(source, duration=0.7)
        try:
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        except sr.WaitTimeoutError:
            eel.DisplayMessage("⚠️ No speech detected (timeout).")
            return None

    eel.DisplayMessage("🔎 Recognizing...")
    try:
        text = r.recognize_google(audio, language=language)
        eel.DisplayMessage(f"✅ You said: {text}")
        return text
    except sr.UnknownValueError:
        eel.DisplayMessage("⚠️ Could not understand audio.")
        return None
    except sr.RequestError as e:
        eel.DisplayMessage(f"⚠️ API error: {e}")
        return None

# Expose to Eel frontend
@eel.expose
def takeincommand():
    try:
        txt = listen_once()
        if txt:
            speak(txt, lang=detect_language(txt))
            return txt.lower()
        else:
            return "repeat what you said"
    except Exception as e:
        eel.DisplayMessage(f"⚠️ Error: {str(e)}")
        speak("Say that again please ...")
        return "repeat what you said"
