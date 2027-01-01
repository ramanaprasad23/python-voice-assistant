"""Load optional settings without overriding exported environment variables."""

import os
from pathlib import Path

from dotenv import load_dotenv


def configure():
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    return os.getenv("ASSISTANT_NAME", "").strip() or "Python Voice Assistant"
