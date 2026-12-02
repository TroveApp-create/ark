# Ark — handoff notes for the next session

Read this first, then `README.md`. Everything below is committed on `main`.

## What Ark is
An offline survival/knowledge library ("doomsday prep") that runs on a Raspberry Pi
(its own Wi-Fi hotspot + captive portal), as Windows/Mac desktop apps, or on any laptop.
Python stdlib server (`ark/`), vanilla-JS web app (`web/`), Markdown guides (`content/`).
Owner's GitHub account: **TroveApp-create**, repo **TroveApp-create/ark** (public since 2026-12-02, so devices update without a token).

## Built so far
- **Search & AI:** SQLite FTS5 index of guides (splits at ## and ### headings, reranks by heading
  match), Kiwix ZIM library search (Wikipedia etc.), local llama.cpp AI named **Noah**, always on by default (`ARK_LLM_ALWAYS_ON=off` for on-demand).
- **Guides with SVG diagrams** (diagram sources in `tools/diagrams/*.py`, output in `content/img/`):
  survival (fire, shelter, water, food, knots, navigation, cooking, edible berries, growing food),
  medical (first aid, illness & sanitation, common illnesses, wounds & injuries, medicines, fitness & calisthenics),
  build (tools, framing a house, perimeter & walls, welding, building a door, building a basement,
  digging holes), utilities (electricity/solar, plumbing, making fuel, making gasoline & diesel,
  batteries & power banks, power generation), hunting (handmade weapons, bullet casting &
  reloading — no powder charges, no homemade powder/primers), technology (radios, radio control,
  soldering, local network/intranet), vehicles (maintenance, tire change, engines/transmissions),
  home & crafts — new `home` section tile in `web/app.js` (making clothes, making shoes, making
  drinks, cleaning/soap/laundry, telling time).
- **Everything installs/updates itself** (owner's request: nothing should need running Python by hand):
  `ark/ai_setup.py` installs Noah (llama.cpp build for the platform from the newest numbered release —
  `/releases/latest` is a tag without builds — `.zip` on Windows, `.tar.gz` on Linux/Mac, Pi = ubuntu-arm64,
  else build from source; Qwen2.5 1.5B or 0.5B by RAM) from the updater, before the library download.
  Ark OS adds `ark-build-tools.timer` (apt cmake/g++ once online). Desktop apps update into
  `~/Ark/data/app` (`update_desktop_copy`, swapped in whole) and `desktop/ark_app.py` starts from it via
  `ARK_ROOT`, falling back to the bundle; the spec bundles extra stdlib modules for newer code.
- **Data drive (Ark OS / Pi):** `scripts/setup_storage.sh` via `ark-storage.service` at every boot picks
  the largest non-system drive/partition (32 GB+), uses its filesystem as-is, formats ONLY a fully blank
  disk (no partitions, no signature), mounts at /mnt/ark-drive and links /opt/ark/data → ark-data there,
  moving earlier downloads over. `ARK_AUTO_LIBRARY=auto` (new default for the Pi) = full on 450 GB+,
  standard on 200 GB+, else essential (`updater.library_profile`). The owner will use a 1 TB drive.
- **Noah's models by demand:** with 8 GB+ RAM `ai_setup.plan_models()` installs large (Qwen2.5 3B) +
  small (1.5B); `ai.ModelManager.wanted()` picks small when busy (`LLM_BUSY_ACTIVE`=2 at once or
  `LLM_BUSY_PER_5MIN`=6) and large after `LLM_CALM_MIN`=10 quiet minutes; switches only between answers.
- **Books & manuals download themselves:** updater → `Jobs.fetch_books_and_manuals()` (whole Books shelf;
  archive.org presets once per 90 days, marker `vault/.manuals.json`). gutenberg.org can answer 503 to
  automated downloads, so `vault.download_first()` falls back to the gutenberg.pglaf.org mirror.
  Library ZIM sizes: the Kiwix catalog rounds to KiB — `download_content.size_ok()`.
- **Ask Noah (chat):** `/noah` page (web/app.js `showNoah`), `POST /api/chat` (ark/server.py `chat()`):
  each message is searched in the library (short follow-ups are searched together with the previous
  question), history is trimmed to `ARK_LLM_CHAT_HISTORY_CHARS`, and `ai.CHAT_SYSTEM_PROMPT` lets Noah
  reason from sources or answer from general knowledge when it says so — never inventing safety-critical
  numbers. Conversation kept in sessionStorage.
- **Dictionary:** `scripts/dictionary.py` (kaikki.org English Wiktionary → `data/dictionary.sqlite`,
  ~810k entries, ~550 MB; translations are read from both top-level and per-sense `translations`),
  `ark/dictionary.py` (word → form → reverse translation in the user's language → FTS meaning search →
  edit-distance suggestions; `fold()` strips Russian stress/Arabic vowel marks but keeps ñ ü ё),
  `/api/dict`, `/dictionary` page, auto-built by the updater every 90 days (`ARK_AUTO_DICTIONARY`).
- **Games (28, all original):** hub at `/games`, code in `web/g/` (`kit.js` + one file per game);
  shared leaderboards and Wi-Fi rooms in `ark/games.py` (`/api/games/*`, SSE relay). Board games use
  the kit's `api.board(def)` framework (vs computer / same device / Wi-Fi) and `ArkGames.util.search`.
  Chess move generation is perft-verified. Tests: leaderboard, rooms relay, every game script served.
- **School:** math, English, science, history lessons; interactive `:::quiz` blocks in every
  lesson and a final test per subject; math practice game.
- **10 languages:** UI strings in `web/i18n.js`; hand-written emergency cards `content/emergency/<lang>.md`;
  offline machine translation of guides via Argos (`scripts/translate.py`, `ARK_LANGUAGES`).
- **Drug Reference:** openFDA labels → `data/drugs.sqlite` (`scripts/drugs.py`), interaction checker
  with drug-class matching.
- **Books & Software Vault:** catalog in `scripts/catalog_vault.py`, downloader/verify/PAR2 repair in
  `scripts/vault.py`, pages list everything with Download buttons; small essentials auto-download.
- **Offline maps:** MapLibre + PMTiles (`web/vendor/`, generated label fonts), `scripts/maps.py`
  (world overview automatically; regions on request).
- **Photos:** `scripts/photos.py` pulls Wikipedia/Commons photos (plants) with credits when online.
- **Auto-updates:** `ark/updater.py` — code (git or GitHub zip; the repo is public, no token needed),
  library, vault, maps, drugs, photos, translations whenever online.
- **Packaging:** Ark OS Pi image (`os/build_image.py`, `os/firstboot.sh`, version in `os/VERSION`,
  currently 000.001.002) built by `.github/workflows/build-os.yml`; Windows .exe / Mac .dmg via
  PyInstaller (`desktop/`), built by `.github/workflows/build-desktop.yml`, which also saves each app
  to a `download-<platform>` branch. Native Apple Silicon Mac build keeps getting cancelled for lack
  of GitHub macOS arm64 capacity; the Intel .dmg works on all Macs via Rosetta.
- Tests: `python3 -m unittest tests.test_ark` (43 tests, all passing).

## Conventions
- One guide at a time: diagrams (draw with `tools/diagrams/svg.py`, render-check them), very
  detailed plain-language content, practice questions with `:::answers`, then run tests, commit
  and push. Add search keywords to headings if test queries land in the wrong section.
- Commit trailer used in this project:
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
- No injuring traps or weapon content beyond what's already there; keep safety warnings short and practical.

## Queue (in order) — next up
Done this session: all queued items — guides 1–11, 12 (Games), 13 (Dictionary), 14 (Ask Noah).

Nothing queued. Ideas: translate the new guides' UI strings (Games/Dictionary/Noah tiles are English-only),
more guides, more games.

Dropped: the native Apple Silicon Mac build — the owner is happy with Windows and the Raspberry Pi.
