import os
import eel
from backend.features import playAssistantSound
from backend.hotword_listener import start_background_hotword
from backend.voice import takeincommand
from backend.intent_handler import handle_command

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
START_PAGE = "index.html"



@eel.expose
def allCommands(query: str):
    """
    Handle typed queries only.
    """
    print("🔎 allCommands (text) called with:", query)
    result = handle_command(query)

    if isinstance(result, dict) and "text" not in result:
        if "summary" in result:
            result["text"] = result["summary"]
        elif "path" in result:
            result["text"] = f"✅ Completed: {result.get('action', '')} -> {result['path']}"
        else:
            result["text"] = "✅ Action completed."
    return result


@eel.expose
def allCommandsVoice():
    """
    Handle voice input only.
    """
    print("🎙️ allCommandsVoice called (mic)")
    text = takeincommand()
    if text and text.strip() != "repeat what you said":
        result = handle_command(text)
    else:
        result = {"status": "error", "text": "⚠️ Could not capture voice input."}

    if isinstance(result, dict) and "text" not in result:
        result["text"] = "✅ Action completed."
    return result


def start_app():
    eel.init(FRONTEND_DIR)

    try:
        playAssistantSound()
    except Exception as e:
        print("⚠️ Could not play startup sound:", e)

    try:
        start_background_hotword()
    except Exception as e:
        print("⚠️ Hotword listener failed:", e)

    try:
        os.system("start msedge.exe --app=http://localhost:8000")
    except Exception as e:
        print("⚠️ Could not launch Edge:", e)

    eel.start(START_PAGE, mode=None, host="localhost", port=8000, block=True)


if __name__ == "__main__":
    start_app()
