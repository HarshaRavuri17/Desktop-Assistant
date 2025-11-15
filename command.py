import pyttsx3
import speech_recognition as sr
import eel

def speak(text):
    """Speak the given text using pyttsx3."""
    engine = pyttsx3.init('sapi5')
    voices = engine.getProperty('voices')
    # Optionally select voice: engine.setProperty('voice', voices[0].id)
    print(voices)
    engine.say(text)
    engine.runAndWait()

@eel.expose
def takeincommand():
    """
    Listen once from microphone, display status and result in mic GUI via JS,
    repeat recognized text aloud, and return it.
    """
    r = sr.Recognizer()
    with sr.Microphone() as source:
        # Fixed: Sending live 'Listening...' status to JS
        eel.DisplayMessage('Listening...')
        r.pause_threshold = 1
        r.adjust_for_ambient_noise(source)
        audio = r.listen(source, timeout=10, phrase_time_limit=0)

    try:
        # Fixed: Sending live 'Recognizing...' status to JS
        eel.DisplayMessage('Recognizing...')
        query = r.recognize_google(audio, language='en-in')
        # Fixed: Sending final recognized phrase to JS in proper format
        eel.DisplayMessage(f'You said: {query}')
        speak(query)
    except Exception as e:
        # Fixed: Show error prompt on JS side if recognition fails
        eel.DisplayMessage("Say that again please ...")
        speak("Say that again please ...")
        return "repeat what you said"
    return query.lower()

if __name__ == "__main__":
    text = takeincommand()
    print(f"Final recognized text: {text}")
