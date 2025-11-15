import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY not set in .env")

# Configure Gemini client
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel("gemini-2.5-pro")  # ✅ student/pro access

def generate_story(prompt: str, language: str = "en", max_tokens: int = 400) -> str:
    """
    Generate a short story using Gemini and return text.
    """
    system = "You are a creative assistant that writes short stories."
    if language == "hi":
        system += " Respond in Hindi only."
    elif language == "te":
        system += " Respond in Telugu only."
    else:
        system += " Respond in English only."

    try:
        response = model.generate_content(f"{system}\n\nUser request: {prompt}")
        print("🔹 Raw Gemini Response:", response)   # DEBUG PRINT
        return response.text.strip()
    except Exception as e:
        print("⚠️ Gemini Error:", e)
        return f"⚠️ Error generating story: {e}"
