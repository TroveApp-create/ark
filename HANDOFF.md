# Ark — handoff notes for the next session

Read this first, then `README.md`. Everything below is committed on `main`.

## What Ark is
An offline survival/knowledge library ("doomsday prep") that runs on a Raspberry Pi
(its own Wi-Fi hotspot + captive portal), as Windows/Mac desktop apps, or on any laptop.
Python stdlib server (`ark/`), vanilla-JS web app (`web/`), Markdown guides (`content/`).
Owner's GitHub account: **TroveApp-create**, repo **TroveApp-create/ark** (currently private;
the owner intends to make it public in GitHub Settings — this session could not change it).

## Built so far
- **Search & AI:** SQLite FTS5 index of guides (splits at ## and ### headings, reranks by heading
  match), Kiwix ZIM library search (Wikipedia etc.), local llama.cpp AI named **Noah**, always on by default (`ARK_LLM_ALWAYS_ON=off` for on-demand).
- **Guides with SVG diagrams** (diagram sources in `tools/diagrams/*.py`, output in `content/img/`):
  survival (fire, shelter, water, food, knots, navigation, cooking, edible berries, growing food),
  medical (first aid, illness & sanitation, common illnesses, wounds & injuries, medicines),
  build (tools, framing a house, perimeter & walls, welding), utilities (electricity/solar,
  plumbing, making fuel, making gasoline & diesel), hunting (handmade weapons, bullet casting &
  reloading — no powder charges, no homemade powder/primers), technology (radios, radio control,
  soldering), vehicles (maintenance, tire change, engines/transmissions).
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
- **Auto-updates:** `ark/updater.py` — code (git or GitHub zip; needs repo public or ARK_GITHUB_TOKEN),
  library, vault, maps, drugs, photos, translations whenever online.
- **Packaging:** Ark OS Pi image (`os/build_image.py`, `os/firstboot.sh`, version in `os/VERSION`,
  currently 000.001.002) built by `.github/workflows/build-os.yml`; Windows .exe / Mac .dmg via
  PyInstaller (`desktop/`), built by `.github/workflows/build-desktop.yml`, which also saves each app
  to a `download-<platform>` branch. Native Apple Silicon Mac build keeps getting cancelled for lack
  of GitHub macOS arm64 capacity; the Intel .dmg works on all Macs via Rosetta.
- Tests: `python3 -m unittest tests.test_ark` (28 tests, all passing).

## Conventions
- One guide at a time: diagrams (draw with `tools/diagrams/svg.py`, render-check them), very
  detailed plain-language content, practice questions with `:::answers`, then run tests, commit
  and push. Add search keywords to headings if test queries land in the wrong section.
- Commit trailer used in this project:
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
- No injuring traps or weapon content beyond what's already there; keep safety warnings short and practical.

## Queue (in order) — next up
1. Battery power source guide (banks, series/parallel, power box, salvaged cells, charging)
2. How to build a door
3. How to build a basement
4. How to dig a hole
5. How to make clothes
6. How to make shoes
7. How to make drinks
8. Power generation (all types)
9. Local network / intranet guide (incl. running Ark's multiplayer games with no internet)
10. Cleaning agents, soap, detergent, laundry
11. Telling time (analog clocks + without clocks)
12. Games section: 25+ ORIGINAL offline games in classic genres (falling-block, block-placement,
    arcade delivery driving, snake, merge, mines, sudoku, solitaire, checkers, chess, etc.) plus
    competitive multiplayer over the local network and shared leaderboards — no clones of named games
13. Smart multilingual dictionary (Wiktionary/kaikki data, translations to the 10 languages)
14. "Ask Noah" AI section: its own page/tile where people chat with Noah (multi-turn). Noah
    searches the library for each question and answers from what it finds, citing sources; it
    may reason about what things are (not only exact matches), and when the library has no exact
    answer it may answer generally from its own knowledge, clearly saying so (no invented doses).
    Hooks: `/api/ask` in `ark/server.py` (`ask()`), `ai.build_messages` / `SYSTEM_PROMPT` in `ark/ai.py`.

Dropped: the native Apple Silicon Mac build — the owner is happy with Windows and the Raspberry Pi.
