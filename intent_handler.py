# backend/intent_handler.py
import re
import eel
import os
import datetime
from backend.news_finance import get_market_data

import google.generativeai as genai

from backend.utils import detect_language
from backend.auth import verify_pin, set_pin
from backend.image_gen import generate_image
from backend.story_gen import generate_story
from backend.weather import get_weather_summary
from backend.codegen import generate_code_file
from backend.file_organizer import organize_downloads_once
from backend.data_analysis import analyze_file
from backend.app_launcher import launch_app
from backend.voice import speak

_last_pin_entered = None

# ================== PIN HANDLING ==================
@eel.expose
def submit_pin(pin: str):
    global _last_pin_entered
    _last_pin_entered = pin

def _ask_for_pin_and_execute(prompt_text, action_fn, *args, **kwargs):
    """
    Show PIN prompt in GUI, wait briefly for input (30s), then run action if verified.
    """
    global _last_pin_entered
    _last_pin_entered = None

    speak(prompt_text)
    eel.DisplayMessage("🔑 PIN required. Check GUI")
    eel.requestPinFromUser()

    # Wait up to 30 seconds for PIN to be set via submit_pin()
    import time
    for _ in range(30):
        if _last_pin_entered:
            break
        time.sleep(1)

    if not _last_pin_entered:
        speak("No PIN entered. Action cancelled.")
        eel.DisplayMessage("❌ No PIN entered. Action cancelled.")
        return None

    if verify_pin(_last_pin_entered):
        speak("Authentication success.")
        eel.DisplayMessage("✅ PIN verified.")
        return action_fn(*args, **kwargs)
    else:
        speak("Authentication failed.")
        eel.DisplayMessage("❌ Wrong PIN")
        return None

# Expose fetcher to frontend for polling
@eel.expose
def fetch_market_data():
    """
    Called from frontend to get latest market + news JSON.
    """
    try:
        return get_market_data()
    except Exception as e:
        print("[fetch_market_data] error:", e)
        return {"indices": {}, "news": [], "timestamp": None}

# ================== INTENT HANDLER ==================
def handle_command(text: str):
    txt = (text or "").lower()
    lang = detect_language(txt)
    eel.DisplayMessage(f"Handling ({lang}): {txt}")

    # ---- Change PIN ----
    m = re.search(r"set (?:new )?pin (\d{4})", txt)
    if m:
        new_pin = m.group(1)
        try:
            set_pin(new_pin)
            speak(f"PIN updated to {new_pin}", lang=lang)
            eel.DisplayMessage(f"✅ PIN updated to {new_pin}")
            eel.ShowFullResponse(f"PIN updated to {new_pin}")
            return {"action": "set_pin"}
        except Exception as e:
            eel.DisplayMessage(f"⚠️ Could not set PIN: {e}")
            eel.ShowFullResponse(f"Error setting PIN: {e}")
            return {"action": "error", "msg": str(e)}

    # ---- Date & Time ----
    if any(w in txt for w in ["time", "date", "day", "what is the time", "what's the time", "today"]):
        now = datetime.datetime.now()
        current_time = now.strftime("%I:%M %p")
        current_date = now.strftime("%A, %d %B %Y")
        msg = f"Today is {current_date} and the time is {current_time}."
        speak(msg, lang=lang)
        eel.DisplayMessage(msg)
        eel.ShowFullResponse(msg)
        return {"action": "datetime", "text": msg}

    # ---- Image Generation ----
    if "generate image" in txt or "create image" in txt or "image of" in txt:
        speak("Generating image, please wait.", lang=lang)
        path = generate_image(text)
        if path:
            eel.DisplayMessage(f"🖼 Image saved: {path}")
            eel.ShowFullResponse(f"🖼 Image generated and saved at {path}")
        else:
            eel.DisplayMessage("⚠️ Image generation failed.")
            eel.ShowFullResponse("Image generation failed. Check logs.")
        return {"action": "image", "path": path}

    # ---- Story Writing ----
    if "story" in txt:
        if "hindi" in txt:
            out_lang = "hi"
        elif "telugu" in txt:
            out_lang = "te"
        else:
            out_lang = lang
        story = generate_story(prompt=text, language=out_lang)
        eel.DisplayMessage("📖 Story generated")
        eel.ShowFullResponse(story)
        speak(story, lang=out_lang)
        return {"action": "story", "text": story}

    # ---- Weather ----
    m = re.search(r"weather in ([\w\s,]+)", txt)
    if m:
        city = m.group(1).strip()
        try:
            summary = get_weather_summary(city)
            speak(summary, lang=lang)
            eel.DisplayMessage(summary)
            eel.ShowFullResponse(summary)
            return {"action": "weather", "city": city, "summary": summary}
        except Exception as e:
            eel.DisplayMessage(f"⚠️ Weather lookup failed: {e}")
            eel.ShowFullResponse("Weather lookup failed.")
            return {"action": "error", "msg": str(e)}

    # ---- Automatic Coding (SENSITIVE: requires PIN) ----
    if "generate code" in txt or "create code" in txt or "write script" in txt:
        def _do_code():
            path = generate_code_file(text)
            if path:
                eel.DisplayMessage(f"💻 Code saved: {path}")
                eel.ShowFullResponse(f"Generated code saved at: {path}")
                # Tell frontend to show it in Generated Code panel (frontend should implement ShowGeneratedCode)
                try:
                    eel.ShowGeneratedCode(path)
                except Exception:
                    # If front-end function missing, still continue
                    eel.DisplayMessage("⚠️ frontend hook ShowGeneratedCode missing.")
                speak("Code generated and saved.", lang=lang)
                # Attempt to auto-open in code editor/viewer (best-effort)
                try:
                    if os.name == "nt":  # Windows
                        os.system(f'code "{path}" || start notepad "{path}"')
                    else:
                        os.system(f'code "{path}" || open "{path}"')
                except Exception as e:
                    eel.DisplayMessage(f"⚠️ Could not auto-open file: {e}")
            else:
                eel.DisplayMessage("⚠️ Code generation failed.")
                eel.ShowFullResponse("Code generation failed. Check logs.")
            return {"action": "code", "path": path}
        return _ask_for_pin_and_execute("Please provide PIN to generate code.", _do_code)

    # ---- File Organize (SENSITIVE: requires PIN) ----
    if "organize" in txt:
        # Extract folder path if given, e.g., "organize folder D:\Work" or "organize downloads"
        m = re.search(r"organize (?:my )?folder(?: named)? ([\w:\\/.\- ]+)", txt)
        folder = None
        if m:
            folder = m.group(1).strip()
        # If the user says "organize downloads" or "organize my downloads", normalize:
        if "downloads" in txt and not folder:
            folder = None  # leave None -> default Downloads in organizer
        def _do_organize():
            try:
                result = organize_downloads_once(folder)
                eel.DisplayMessage("✅ Folder organized by file types.")
                eel.ShowFullResponse(f"Organize result: {result}")
                speak("Organization complete.", lang=lang)
                return {"action": "organize", "result": result}
            except Exception as e:
                eel.DisplayMessage(f"⚠️ Organize failed: {e}")
                eel.ShowFullResponse("Organize failed.")
                return {"action": "error", "msg": str(e)}
        return _ask_for_pin_and_execute("Provide PIN to start file organizer.", _do_organize)

    # ---- Data Analysis (SENSITIVE: requires PIN) ----
    if "analyze" in txt and ("csv" in txt or "excel" in txt or "dataset" in txt):
        def _do_analysis():
            try:
                res = analyze_file(None)
                # handle both return styles (either path, or (path, summary))
                if isinstance(res, tuple) or isinstance(res, list):
                    out_path = res[0]
                    summary = res[1] if len(res) > 1 else None
                else:
                    out_path = res
                    summary = None

                if out_path:
                    eel.DisplayMessage(f"📊 Analysis complete ✅. Report saved: {out_path}")
                    if summary:
                        eel.ShowFullResponse(summary)
                    else:
                        eel.ShowFullResponse(f"Analysis report saved: {out_path}")
                    speak("Data analysis complete. Report saved.", lang=lang)
                else:
                    eel.DisplayMessage(f"⚠️ Analysis failed: {summary}")
                    eel.ShowFullResponse("Analysis failed.")
                return {"action": "analysis", "path": out_path, "summary": summary}
            except Exception as e:
                eel.DisplayMessage(f"⚠️ Analysis failed: {e}")
                eel.ShowFullResponse("Analysis failed.")
                return {"action": "error", "msg": str(e)}
        return _ask_for_pin_and_execute("Provide PIN to run data analysis.", _do_analysis)

    # ---- Show Business / Market Dashboard ----
    if any(kw in txt for kw in ["show business", "show market", "show indices", "business info", "market dashboard", "show dashboard"]):
        try:
            data = get_market_data()
            try:
                eel.ShowBusinessDashboard(data)
            except Exception as e:
                print("[intent_handler] eel.ShowBusinessDashboard failed:", e)
            eel.DisplayMessage("📊 Business dashboard updated.")
            eel.ShowFullResponse("Displayed live market dashboard.")
        except Exception as e:
            eel.DisplayMessage(f"⚠️ Could not fetch market data: {e}")
            eel.ShowFullResponse("Failed to fetch market data.")
        return {"action": "business_dashboard"}

    # ---- Open Applications or Websites (NON-SENSITIVE by default) ----
    m = re.search(r"open (.+)", txt)
    if m:
        appname = m.group(1).strip()
        try:
            result = launch_app(appname)
            if result and result.get("status") == "ok":
                msg = f"Opened {appname}."
                eel.DisplayMessage(msg)
                eel.ShowFullResponse(msg)
                speak(msg, lang=lang)
            else:
                eel.DisplayMessage(f"⚠️ Could not open: {result}")
                eel.ShowFullResponse("Could not open application/website.")
            return {"action": "open", "appname": appname, "result": result}
        except Exception as e:
            eel.DisplayMessage(f"⚠️ Launch failed: {e}")
            eel.ShowFullResponse("Could not launch application.")
            return {"action": "error", "msg": str(e)}

    # ---- Default Fallback (Chat / Q&A) ----
    try:
        model = genai.GenerativeModel("gemini-2.5-pro")
        response = model.generate_content(f"Answer briefly: {text}")
        answer = response.text.strip()
    except Exception:
        answer = "⚠️ Could not fetch answer."

    eel.DisplayMessage(answer)
    eel.ShowFullResponse(answer)
    speak(answer, lang=lang)
    return {"action": "chat", "text": answer}
