import os
import base64
import subprocess
import platform
from pathlib import Path
import google.generativeai as genai
from dotenv import load_dotenv
import requests
from backend.utils import safe_filename
import time

# Load environment variables
load_dotenv()
GEMINI_KEY = os.getenv("GEMINI_API_KEY")
HF_TOKEN = os.getenv("HUGGINGFACE_TOKEN")

if GEMINI_KEY:
    genai.configure(api_key=GEMINI_KEY)

OUT_DIR = Path("backend/generated_images")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Gemini image-capable model
GEMINI_IMAGE_MODEL = "models/gemini-2.5-flash-image-preview"

def open_file(path: str):
    """Open a file with the default viewer depending on OS."""
    try:
        if platform.system() == "Windows":
            os.startfile(path)
        elif platform.system() == "Darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])
    except Exception as e:
        print(f"⚠️ Could not auto-open: {e}")

# --- Try Gemini first ---
def _generate_with_gemini(prompt: str):
    """Generate an image using Google's Gemini model."""
    if not GEMINI_KEY:
        return None
    try:
        model = genai.GenerativeModel(GEMINI_IMAGE_MODEL)

        # Gemini expects a simple prompt string
        response = model.generate_content(prompt)

        # Extract inline image data from response
        img_data = None
        for cand in getattr(response, "candidates", []):
            parts = getattr(cand.content, "parts", [])
            for part in parts:
                if hasattr(part, "inline_data") and getattr(part.inline_data, "data", None):
                    img_data = part.inline_data.data
                    break
            if img_data:
                break

        if not img_data:
            print("❌ Gemini did not return image data.")
            return None

        # Decode and save image
        image_bytes = base64.b64decode(img_data)
        fname = OUT_DIR / f"{safe_filename(prompt)[:60]}-{int(time.time())}.png"
        with open(fname, "wb") as f:
            f.write(image_bytes)

        print(f"✅ Gemini image saved: {fname}")
        open_file(str(fname))
        return str(fname)

    except Exception as e:
        print(f"❌ Gemini image generation error: {e}")
        return None

# --- Fallback: Hugging Face ---
def _generate_with_hf(prompt: str, model: str = "stabilityai/stable-diffusion-xl-base-1.0"):
    """Generate an image using Hugging Face's inference API."""
    if not HF_TOKEN:
        print("⚠️ No Hugging Face token in .env")
        return None
    try:
        # Updated endpoint per new Hugging Face router
        url = f"https://router.huggingface.co/hf-inference/models/{model}"
        headers = {"Authorization": f"Bearer {HF_TOKEN}"}
        payload = {"inputs": prompt}

        resp = requests.post(url, headers=headers, json=payload, timeout=120)
        if resp.status_code != 200:
            print(f"❌ HF API error {resp.status_code}: {resp.text}")
            return None

        # Save returned image bytes
        image_bytes = resp.content
        fname = OUT_DIR / f"{safe_filename(prompt)[:60]}-hf-{int(time.time())}.png"
        with open(fname, "wb") as f:
            f.write(image_bytes)

        print(f"✅ HF image saved: {fname}")
        open_file(str(fname))
        return str(fname)

    except Exception as e:
        print(f"❌ Hugging Face image generation error: {e}")
        return None

# --- Public function ---
def generate_image(prompt: str) -> str:
    """
    Generate an image from a text prompt.
    Tries Gemini first; if that fails, falls back to Hugging Face.
    """
    print(f"🎨 Generating image for prompt: {prompt}")

    # 1) Try Gemini
    gemini_result = _generate_with_gemini(prompt)
    if gemini_result:
        return gemini_result

    # 2) Fallback to Hugging Face
    hf_result = _generate_with_hf(prompt)
    if hf_result:
        return hf_result

    print("⚠️ Both Gemini and Hugging Face failed to generate image.")
    return None