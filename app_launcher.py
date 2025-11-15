import subprocess
import shutil
import os
import webbrowser
from pathlib import Path

COMMON_APPS = {
    "vscode": r"C:\Users\%USERNAME%\AppData\Local\Programs\Microsoft VS Code\Code.exe",
    "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "edge": r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "notepad": "notepad.exe",
    "calculator": "calc.exe"
}

def launch_app(name_or_path: str):
    """
    Try to launch a local application or a website.
    """
    key = name_or_path.lower().strip()

    # 🔹 If looks like a website or URL, open in browser
    if key.startswith("http") or "." in key:  
        try:
            if not key.startswith("http"):
                key = "https://" + key
            webbrowser.open(key)
            return {"status": "ok", "web": key}
        except Exception as e:
            return {"status": "error", "msg": f"Web launch failed: {e}"}

    # 🔹 If a path exists, try opening directly
    p = Path(name_or_path.strip('"'))
    if p.exists():
        subprocess.Popen([str(p)])
        return {"status": "ok", "path": str(p)}

    # 🔹 Otherwise try common apps mapping
    for k, v in COMMON_APPS.items():
        if k in key:
            path = os.path.expandvars(v)
            if shutil.which(path) or Path(path).exists():
                subprocess.Popen([path])
                return {"status": "ok", "app": k, "path": path}

    # 🔹 Try to open by shell name (calc, notepad, etc.)
    try:
        subprocess.Popen([name_or_path])
        return {"status": "ok", "attempt": name_or_path}
    except Exception as e:
        return {"status": "error", "msg": str(e)}
