# backend/hotword_listener.py
import threading
import time
from backend.voice import listen_once, speak
from backend.intent_handler import handle_command
from backend.utils import detect_language
import eel

HOTWORD = "point break"

def _hotword_loop(stop_event: threading.Event):
    """
    Very simple hotword loop: continuously listen in short chunks and check
    for HOTWORD phrase. When hotword seen, listen once for the actual command and dispatch.
    """
    eel.DisplayMessage("Hotword listener started. Say 'point break' to wake me.")
    while not stop_event.is_set():
        try:
            text = listen_once(timeout=8, phrase_time_limit=5)  # listens shorter for hotword
            if not text:
                continue
            lower = text.lower()
            eel.DisplayMessage(f"Detected speech: {lower}")
            if HOTWORD in lower:
                eel.DisplayMessage("Hotword detected. Listening for command...")
                speak("Yes? What can I do for you?", lang=detect_language(lower))
                # next utterance is the real command
                try:
                    cmd = listen_once(timeout=8, phrase_time_limit=20)
                    eel.DisplayMessage(f"Command: {cmd}")
                    # hand off to intent handler
                    handle_command(cmd)
                except Exception as e:
                    eel.DisplayMessage("Couldn't hear command after hotword.")
                    speak("I didn't catch that. Please try again.")
        except Exception as e:
            # ignore transient errors, continue listening
            eel.DisplayMessage(f"Hotword listen error: {str(e)}")
            time.sleep(0.5)

def start_background_hotword():
    stop_event = threading.Event()
    t = threading.Thread(target=_hotword_loop, args=(stop_event,), daemon=True)
    t.start()
    return stop_event
