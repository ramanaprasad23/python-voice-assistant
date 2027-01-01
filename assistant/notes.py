"""Personal files stay outside the source tree."""

from datetime import datetime
from pathlib import Path

HOME = Path.home() / ".voice-assistant"


def write(text):
    HOME.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (HOME / "notes.txt").open("a", encoding="utf8") as file:
        file.write(f"{datetime.now():%Y-%m-%d %H:%M}  {text}\n")
    return "Saved your note."


def read():
    path = HOME / "notes.txt"
    return path.read_text(encoding="utf8").strip() if path.exists() else "No notes yet."
