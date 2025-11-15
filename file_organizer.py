# backend/file_organizer.py
import shutil
from pathlib import Path
import time
import os

DOWNLOADS = Path.home() / "Downloads"

TYPE_MAP = {
    "images": [".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".heic"],
    "documents": [".pdf", ".docx", ".doc", ".txt", ".pptx", ".xlsx", ".xls"],
    "audio": [".mp3", ".wav", ".aac", ".ogg", ".m4a"],
    "video": [".mp4", ".mkv", ".mov", ".avi", ".flv"],
    "archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".tgz"]
}

def categorize_file(path: Path):
    ext = path.suffix.lower()
    for cat, exts in TYPE_MAP.items():
        if ext in exts:
            return cat
    return "others"

def organize_downloads_once(downloads_path: str = None):
    downloads = Path(downloads_path) if downloads_path else DOWNLOADS
    if not downloads.exists():
        return {"status":"error", "msg": f"{downloads} not found"}
    moved = []
    for item in downloads.iterdir():
        if item.is_dir():
            continue
        cat = categorize_file(item)
        dest = downloads / cat
        dest.mkdir(exist_ok=True)
        try:
            shutil.move(str(item), str(dest / item.name))
            moved.append((str(item), str(dest / item.name)))
        except Exception as e:
            # ignore move problems
            continue
    return {"status":"ok", "moved": moved}
