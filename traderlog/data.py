"""
Data persistence layer for TraderLog.
All data stored as JSON in ~/.traderlog/data.json
Screenshots stored in ~/.traderlog/screenshots/
"""

import json
import os
import shutil
from datetime import datetime, date
from pathlib import Path
from typing import Any

BASE_DIR = Path.home() / ".traderlog"
DATA_FILE = BASE_DIR / "data.json"
SCREENSHOTS_DIR = BASE_DIR / "screenshots"


def ensure_dirs():
    BASE_DIR.mkdir(exist_ok=True)
    SCREENSHOTS_DIR.mkdir(exist_ok=True)


def load_data() -> dict:
    ensure_dirs()
    if DATA_FILE.exists():
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"trades": [], "journal": [], "insights": [], "watchlist": []}


def save_data(data: dict):
    ensure_dirs()
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2, default=str)


def save_screenshot(trade_id: str, uploaded_file) -> str:
    """Save an uploaded screenshot and return its path."""
    ensure_dirs()
    ext = Path(uploaded_file.name).suffix.lower()
    filename = f"{trade_id}{ext}"
    dest = SCREENSHOTS_DIR / filename
    with open(dest, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return str(dest)


def get_screenshot_path(trade_id: str) -> Path | None:
    """Return path to screenshot if it exists."""
    ensure_dirs()
    for ext in [".png", ".jpg", ".jpeg", ".webp"]:
        p = SCREENSHOTS_DIR / f"{trade_id}{ext}"
        if p.exists():
            return p
    return None


def delete_trade(data: dict, trade_id: str) -> dict:
    data["trades"] = [t for t in data["trades"] if t["id"] != trade_id]
    # remove screenshot if any
    for ext in [".png", ".jpg", ".jpeg", ".webp"]:
        p = SCREENSHOTS_DIR / f"{trade_id}{ext}"
        if p.exists():
            p.unlink()
    return data


def new_trade_id() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S_%f")
