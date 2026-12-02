"""Runtime configuration. Every value can be overridden with an ARK_* env var."""
import os
from pathlib import Path

import sys

# In the desktop app (PyInstaller) the code, guides and web pages are unpacked to sys._MEIPASS.
# ARK_ROOT points the desktop app at a newer copy of Ark downloaded by the updater (data/app).
ROOT = Path(os.environ.get("ARK_ROOT") or getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))


def _env(name, default):
    return os.environ.get("ARK_" + name, default)


CONTENT_DIR = Path(_env("CONTENT_DIR", ROOT / "content"))
WEB_DIR = Path(_env("WEB_DIR", ROOT / "web"))
DATA_DIR = Path(_env("DATA_DIR", ROOT / "data"))
ZIM_DIR = Path(_env("ZIM_DIR", DATA_DIR / "zim"))
INDEX_PATH = Path(_env("INDEX_PATH", DATA_DIR / "handbook.sqlite"))

HOST = _env("HOST", "0.0.0.0")
PORT = int(_env("PORT", "8000"))

# Hard budget for a search request. Sources that miss it are skipped, so the
# page always comes back in under 2 seconds.
SEARCH_BUDGET_S = float(_env("SEARCH_BUDGET_S", "1.5"))
RESULTS_PER_SOURCE = int(_env("RESULTS_PER_SOURCE", "5"))

# Local LLM (llama.cpp `llama-server`, OpenAI-compatible). Optional.
LLM_URL = _env("LLM_URL", "http://127.0.0.1:8081")
LLM_MAX_TOKENS = int(_env("LLM_MAX_TOKENS", "350"))
LLM_CHAT_MAX_TOKENS = int(_env("LLM_CHAT_MAX_TOKENS", "500"))
# How much earlier conversation Noah sees in the chat (characters; small models have small context windows).
LLM_CHAT_HISTORY_CHARS = int(_env("LLM_CHAT_HISTORY_CHARS", "1500"))
LLM_CONTEXT_PASSAGES = int(_env("LLM_CONTEXT_PASSAGES", "4"))
LLM_PASSAGE_CHARS = int(_env("LLM_PASSAGE_CHARS", "700"))

# Idle handling: close library archives and stop the AI model when unused, to
# save RAM and battery. Data on disk is always compressed either way.
IDLE_CLOSE_S = int(_env("IDLE_CLOSE_S", "600"))
LLM_IDLE_STOP_S = int(_env("LLM_IDLE_STOP_S", "600"))
# Keep the AI model loaded at all times ("on", default): it starts with Ark and
# is restarted if it ever stops. "off" = start on demand and stop after idling.
LLM_ALWAYS_ON = _env("LLM_ALWAYS_ON", "on").lower() not in ("off", "0", "no", "false")
# Command to launch llama-server. Empty = assume it is managed elsewhere.
LLM_COMMAND = _env("LLM_COMMAND", "")
# Install Noah automatically when online (llama.cpp + a small model in data/ai/): "on" or "off".
AUTO_AI = _env("AUTO_AI", "on")
# Which model: "auto" (8 GB+ RAM: a large and a small model, picked by demand; 3 GB+: small; else tiny),
# or one fixed model: "large", "small" or "tiny".
AI_MODEL = _env("AI_MODEL", "auto")
# Demand switching (with two models): busy = this many questions at once, or this many in 5 minutes →
# the small, faster model; back to the large one after this many quiet minutes.
LLM_BUSY_ACTIVE = int(_env("LLM_BUSY_ACTIVE", "2"))
LLM_BUSY_PER_5MIN = int(_env("LLM_BUSY_PER_5MIN", "6"))
LLM_CALM_MIN = float(_env("LLM_CALM_MIN", "10"))
LLM_START_TIMEOUT_S = int(_env("LLM_START_TIMEOUT_S", "60"))

# Fetch the Software Vault's small essential apps automatically when online:
# "essential" (default: essential items under 500 MB), "all" (every essential
# item, including multi-GB OS images), or "off".
AUTO_VAULT = _env("AUTO_VAULT", "essential")
# Download the whole Books shelf (~70 public-domain books) and the archive.org field manuals: "on" or "off".
AUTO_BOOKS = _env("AUTO_BOOKS", "on")

# Automatic updates whenever there's internet (see ark/updater.py).
AUTO_UPDATE = _env("AUTO_UPDATE", "on")                 # "off" to disable everything below
UPDATE_HOURS = float(_env("UPDATE_HOURS", "6"))
AUTO_LIBRARY = _env("AUTO_LIBRARY", "essential")        # auto | essential | standard | full | off
# "auto" picks by the size of the drive holding the library: full on 450 GB+, standard on 200 GB+, else essential.
AUTO_DRUGS = _env("AUTO_DRUGS", "on")
# Build the offline dictionary from Wiktionary (~530 MB download, refreshed every 90 days): "on" or "off".
AUTO_DICTIONARY = _env("AUTO_DICTIONARY", "on")
REPO = _env("REPO", "TroveApp-create/ark")
GITHUB_TOKEN = _env("GITHUB_TOKEN", "")                 # only needed while the repo is private

# Ark OS (the Raspberry Pi image): shows the system bar and power/hotspot controls.
OS_MODE = _env("OS_MODE", "") == "1"

# Extra languages to machine-translate the guides into (and download Wikipedia in),
# e.g. "es,fr" or "all". Empty = English only (the interface is always translated).
LANGUAGES = _env("LANGUAGES", "")

# Offline maps fetched automatically when online: "world" plus places, separated by ";"
# e.g. "world;Texas;Home=-98.1,30.0,-97.4,30.6"  ("" to disable)
MAPS = _env("MAPS", "world")

# Running as the Windows/Mac desktop app: shows a Quit button, no self-update of code.
DESKTOP = _env("DESKTOP", "") == "1"

# Set by the server at start-up (the desktop app may pick a free port).
PORT_IN_USE = None
