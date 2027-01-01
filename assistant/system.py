import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import psutil

from . import notes

POWER = {"shutdown": "/s", "restart": "/r", "log out": "/l"}


def status():
    battery = psutil.sensors_battery() if hasattr(psutil, "sensors_battery") else None
    charge = f"{battery.percent:.0f}%" if battery else "unavailable"
    return f"CPU {psutil.cpu_percent(interval=0.2):.0f}% · Battery {charge}"


def screenshot():
    from PIL import ImageGrab

    image = ImageGrab.grab()
    folder = notes.HOME / "screenshots"
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    target = folder / f"{datetime.now():%Y%m%d-%H%M%S-%f}.png"
    image.save(target)
    return f"Screenshot saved as {target.name}."


def open_word():
    path = os.getenv("WORD_PATH", "").strip()
    if not path or not Path(path).is_absolute() or not Path(path).is_file():
        return "Set WORD_PATH to the absolute path of the Word executable."
    subprocess.Popen([path])
    return "Started Word."


def music():
    directory = Path(os.getenv("MUSIC_DIR") or "~/Music").expanduser()
    if not directory.is_dir():
        return "Set MUSIC_DIR to a folder containing music."
    tracks = sorted(
        p
        for p in directory.iterdir()
        if p.is_file() and p.suffix.lower() in {".mp3", ".wav", ".flac", ".m4a"}
    )
    if not tracks:
        return "No music files found."
    if sys.platform == "win32":
        os.startfile(str(tracks[0]))
    else:
        subprocess.Popen(
            ["open" if sys.platform == "darwin" else "xdg-open", str(tracks[0])]
        )
    return "Opened the first track."


def power(command, enabled):
    if not enabled or platform.system() != "Windows":
        return "Power controls are disabled. They require Windows and --allow-power."
    executable = shutil.which("shutdown.exe")
    if not executable or not sys.stdin.isatty():
        return "Power action unavailable."
    if input(f"Save your work. Type '{command}' to confirm: ").strip() != command:
        return "Cancelled."
    args = [executable, POWER[command]]
    if command != "log out":
        args.extend(["/t", "0"])
    subprocess.run(args, check=True)
    return "Request sent."
