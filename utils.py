# backend/utils.py
import re
import unicodedata
import os
from langdetect import detect, DetectorFactory

DetectorFactory.seed = 0

def safe_filename(s: str):
    s = unicodedata.normalize("NFKD", s)
    s = re.sub(r"[^\w\s-]", "", s).strip().lower()
    return re.sub(r"[-\s]+", "-", s)

def detect_language(text: str) -> str:
    """
    Return 'en', 'hi', 'te' where possible. langdetect gives many codes;
    we map them to en/hi/te for our app.
    """
    try:
        code = detect(text)
        if code.startswith("en"):
            return "en"
        if code.startswith("hi"):
            return "hi"
        if code.startswith("te"):
            return "te"
        # fallback: check for key words (quick heuristic)
        if any(word in text for word in ["namaskaram", "నమస్కారం", "మీరు"]):
            return "te"
        return "en"
    except Exception:
        return "en"
