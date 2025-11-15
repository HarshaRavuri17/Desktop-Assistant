# backend/data_analysis.py
import os
import pandas as pd
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("⚠️ GEMINI_API_KEY not set in .env")

# Configure Gemini client
genai.configure(api_key=API_KEY)

# Preferred and fallback models
MODEL_PRO = "gemini-2.5-pro"
MODEL_FALLBACK = "gemini-2.5-flash"

def _analyze_with_model(model_name, df, prompt):
    """Helper: run Gemini analysis with a specific model."""
    model = genai.GenerativeModel(model_name)
    response = model.generate_content(prompt)
    return response.text.strip()

def analyze_file(file_path: str = None):
    """
    Analyze a CSV or Excel file using Gemini 2.5 Pro (fallback to Flash if needed).
    Returns path to report file.
    """
    # Auto-find CSV/Excel if not provided
    if not file_path:
        for f in os.listdir("."):
            if f.endswith(".csv") or f.endswith(".xlsx"):
                file_path = f
                break

    if not file_path:
        return "⚠️ No CSV/Excel file found in current directory."

    # Load file
    if file_path.endswith(".csv"):
        df = pd.read_csv(file_path)
    else:
        df = pd.read_excel(file_path)

    # Build analysis prompt
    prompt = (
        f"You are a data analyst AI. Analyze this dataset and provide:\n"
        f"1. Dataset summary\n"
        f"2. Key statistics\n"
        f"3. Interesting insights\n"
        f"4. Potential anomalies or warnings\n\n"
        f"Data (first 5 rows):\n{df.head().to_string()}\n\n"
        f"Columns: {list(df.columns)}"
    )

    # Try Pro first, fallback to Flash
    try:
        summary = _analyze_with_model(MODEL_PRO, df, prompt)
    except Exception as e:
        print(f"⚠️ Pro failed: {e}, falling back to Flash")
        summary = _analyze_with_model(MODEL_FALLBACK, df, prompt)

    # Save report
    out_path = "analysis_report.txt"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(summary)

    return out_path
