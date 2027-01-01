import argparse
import subprocess

from assistant.commands import dispatch
from assistant.config import configure
from assistant.speech import Voice


def main():
    parser = argparse.ArgumentParser(description="Personal desktop assistant")
    parser.add_argument(
        "--voice",
        action="store_true",
        help="Send microphone audio to Google for recognition",
    )
    parser.add_argument(
        "--allow-power",
        action="store_true",
        help="Enable Windows power controls with typed confirmation",
    )
    args = parser.parse_args()
    name = configure()
    voice = None
    if args.voice:
        print("Voice recognition sends microphone clips to Google.")
        try:
            voice = Voice()
        except (ImportError, OSError, RuntimeError, AttributeError, ValueError):
            print("Audio unavailable. Using text mode.")
    print(name + "  /  " + ("Voice" if voice else "Text") + " mode")
    print("Enter help for commands or quit to exit.")
    while True:
        try:
            if voice:
                print("Listening…")
                text = voice.listen()
            else:
                text = input("> ")
            if text.strip().lower() in {"quit", "offline", "exit"}:
                break
            if not text.strip():
                continue
            reply = dispatch(text, allow_power=args.allow_power)
            print(reply)
            if voice:
                voice.say(reply)
        except (KeyboardInterrupt, EOFError):
            break
        except (OSError, RuntimeError, subprocess.SubprocessError):
            print("Action unavailable. Check device settings and permissions.")
            if voice:
                voice = None
                print("Using text mode.")


if __name__ == "__main__":
    main()
