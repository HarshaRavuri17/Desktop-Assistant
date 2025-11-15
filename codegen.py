import os
from pathlib import Path
import google.generativeai as genai
from dotenv import load_dotenv
from backend.utils import safe_filename
import re

# Load API key
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY not set in .env")

genai.configure(api_key=API_KEY)

# Output folder
OUT_DIR = Path("backend/generated_code")
OUT_DIR.mkdir(parents=True, exist_ok=True)

MODEL_NAME = "gemini-2.5-pro"

def clean_code(raw_text: str) -> str:
    """
    Remove Markdown-style code fences (```python ... ```) if present.
    """
    if not raw_text:
        return ""
    # Regex to extract code block inside ``` ```
    match = re.search(r"```(?:\w+)?\n([\s\S]*?)```", raw_text)
    if match:
        return match.group(1).strip()
    return raw_text.strip()

def generate_code_file(prompt: str) -> str:
    """
    Generate code using Gemini and save to a file.
    """
    try:
        model = genai.GenerativeModel(MODEL_NAME)

        system = "You are a coding assistant. Generate only code, no explanation."
        response = model.generate_content(f"{system}\n\nUser request: {prompt}")

        raw_text = response.text.strip()
        code_text = clean_code(raw_text)

        if not code_text:
            raise ValueError("Empty response from Gemini")

        # Pick extension by language keyword in prompt
        if "python" in prompt.lower():
            ext = ".py"
        elif "java" in prompt.lower():
            ext = ".java"
        elif "html" in prompt.lower():
            ext = ".html"
        elif "javascript" in prompt.lower() or "node" in prompt.lower():
            ext = ".js"
        else:
            ext = ".txt"

        fname = OUT_DIR / f"{safe_filename(prompt)[:50]}{ext}"
        with open(fname, "w", encoding="utf8") as f:
            f.write(code_text)

        print(f"✅ Code generated and saved: {fname}")
        return str(fname)

    except Exception as e:
        print(f"❌ Error generating code: {e}")
        return None
