# Python Voice Assistant

Use a microphone or keyboard to take notes, check your computer's status, launch desktop tools and look up information. Text mode works without an audio device or API credentials.

![Terminal session showing the help command](docs/session.svg)

## Quick start

Use Python 3.10 or 3.11 in a virtual environment. On Windows, activate with `.venv\Scripts\activate` instead of the second command.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Try `write a note Review the demo`, `read notes`, `cpu`, then `quit`. Notes append to `~/.voice-assistant/notes.txt`. Screenshots go into the adjacent `screenshots/` directory. Both are local and unencrypted.

## Voice mode

Install a working microphone, PortAudio and a speech engine first. On Ubuntu the development packages include `portaudio19-dev`, `python3-dev` and `espeak-ng`.

```sh
python -m pip install -r requirements-voice.txt
python main.py --voice
```

Voice mode sends microphone clips to Google for English speech recognition. It waits up to six seconds for speech and records up to twelve seconds per phrase. Responses are spoken aloud, including saved notes. Say “stop listening 30 seconds” to pause or “offline” to exit. Audio initialization failures switch to text mode.

## Optional features

Copy `.env.example` to `.env` and fill in only the settings you need. Exported environment variables take precedence. Keep real credentials private.

| Command | Behavior or setting |
| --- | --- |
| `time`, `date`, `joke`, `cpu` | Local utilities |
| `screenshot` | Requires a graphical desktop and screen capture permission |
| `word` | Set `WORD_PATH` to the absolute path of a trusted Word executable |
| `play music` | Opens the first supported file in `MUSIC_DIR` or `~/Music` |
| `search google pandas`, `search youtube Python`, `where is Chennai` | Sends a search to the default browser |
| `wikipedia Ada Lovelace` | Requests a summary from English Wikipedia |
| `news` | Set `NEWS_API_KEY` for US headlines |
| `calculate 8*7`, `who is Ada Lovelace` | Set `WOLFRAM_APP_ID` for Wolfram short answers |

Set `ASSISTANT_NAME` to customize the startup banner. Windows power controls require `--allow-power` and exact typed confirmation in an interactive terminal. Save your work first. Confirming `restart`, `shutdown` or `log out` acts immediately.

## Development

`main.py` passes text or recognized speech to `assistant/commands.py`. The dispatcher routes recognized commands to the notes, system and search modules. The speech adapter only loads audio dependencies in voice mode.

```sh
python -m unittest discover -v
python -m pip install ruff==0.17.8
ruff check .
ruff format --check .
```

Tests simulate external services and power controls. The GitHub Actions workflow runs the offline suite.

## Credits

Ramana Prasad's college voice assistant, reorganized for local use and testing. The original archive included Mak's Jarvis-AI project. Its [MIT notice](THIRD_PARTY_LICENSE.txt) is preserved for any adapted portions. See [rights and attribution](LICENSE).
