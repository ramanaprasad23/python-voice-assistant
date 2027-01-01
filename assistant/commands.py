"""Route complete commands and explicit prefixes. Never execute arbitrary text."""

import time
from datetime import datetime

import pyjokes

from . import notes, search, system

HELP = """Local     time | date | cpu | joke | write a note TEXT | read notes
Desktop   screenshot | play music | word | stop listening SECONDS
Web       search google TOPIC | search youtube TOPIC | where is PLACE
Lookup    wikipedia TITLE | news | calculate EXPR | what is TOPIC | who is NAME
Session   help | quit"""
PREFIXES = (
    "write a note",
    "stop listening",
    "don't listen",
    *search.SEARCH,
    "wikipedia",
    "calculate",
    "what is",
    "who is",
)


def dispatch(text, allow_power=False):
    command = " ".join(text.split())
    key = command.lower()
    if key == "help":
        return HELP
    if key == "date":
        return datetime.now().strftime("%A, %d %B %Y")
    if key == "time":
        return datetime.now().strftime("%I:%M %p")
    if key in system.POWER:
        return system.power(key, allow_power)
    handlers = {
        "cpu": system.status,
        "joke": pyjokes.get_joke,
        "word": system.open_word,
        "play music": system.music,
        "screenshot": system.screenshot,
        "note": notes.read,
        "read notes": notes.read,
        "news": lambda: search.lookup("news", ""),
    }
    if key in handlers:
        return handlers[key]()
    for prefix in PREFIXES:
        if key == prefix:
            return f"Include a value after '{prefix}'."
        if not key.startswith(prefix + " "):
            continue
        argument = command[len(prefix) + 1 :]
        if prefix == "write a note":
            return notes.write(argument)
        if prefix in ("stop listening", "don't listen"):
            seconds = argument.removesuffix(" seconds")
            if (
                not seconds.isascii()
                or not seconds.isdecimal()
                or len(seconds) > 3
                or not 1 <= int(seconds) <= 300
            ):
                return "Choose 1 to 300 seconds."
            time.sleep(int(seconds))
            return "Ready."
        if prefix in search.SEARCH:
            return search.browse(prefix, argument)
        return search.lookup(
            prefix, command if prefix in ("what is", "who is") else argument
        )
    return "Unknown command. Type help for examples."
