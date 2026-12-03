# ⛵ Ark — an offline library for when the internet is gone

> **Ark OS 000.001.002** (test build): flash Ark straight onto a Raspberry Pi
> SD card — see [Ark OS](#ark-os-test-build-000001002).

Ark turns a Raspberry Pi into a self-contained knowledge server. It makes its
own Wi-Fi network; any phone, tablet, or laptop that joins it gets a library
with all of Wikipedia, survival and building manuals, medical references, and
a school curriculum for kids. No internet, no app to install, no accounts.

- **Ark Handbook** (included): hands-on guides for fire, shelter and tents,
  water, food, knots, navigation, first aid, sanitation, framing a small house,
  solar power and electricity, and plumbing.
- **Hunting & Defense** (included): spears, fishing gigs, throwing sticks,
  slings, atlatls, bows and arrows, knives from scrap steel, casting lead
  bullets, and reloading ammunition with stored powder and primers.
- **Drug Reference**: doses, warnings, and interactions for thousands of
  medicines, plus a plain-language guide to using medicines without a doctor.
- **Books**: ~70 public-domain books on shelves from picture books (ages 3–7)
  to chapter books, teen adventure, adult classics, and nonfiction, plus
  archive.org field manuals. Read in the browser or save the EPUB to a phone.
- **Software Vault**: offline GPS apps and maps, operating systems to rebuild a
  PC or this Pi, bootable-USB and rescue tools, everyday programs, and Android
  apps — every file fingerprinted, checked weekly, and repairable.
- **Ask Noah**: a chat with Noah, the AI helper running on the Ark itself. It looks
  up every question in the library and cites sources; when the library doesn't cover
  something it says it's answering from general knowledge.
- **Dictionary** (downloaded once, ~550 MB): 800,000+ English words from Wiktionary with
  meanings, examples and translations into all 10 languages. Type a word in any of
  them ("perro", "собака", "狗"), a form ("geese"), a misspelling, or a meaning
  ("fear of heights").
- **Games** (included): 28 original offline games — arcade, puzzles, Solitaire and
  board games (chess, checkers, and more) — with high scores shared by everyone on
  the same Ark, and 📶 multiplayer over the Wi-Fi with no internet.
- **School** (included): lessons with answer keys in **Math, English, Science,
  and History**, plus an endless math practice game.
- **Library** (downloaded once): Wikipedia, WikiHow, iFixit, MDWiki and WikEM
  (medicine), post-disaster and water manuals, Appropedia, Stack Exchange
  (DIY, electronics, outdoors, gardening, cooking), Simple English Wikipedia,
  Wikibooks, PhET science simulations, Project Gutenberg, and more.
- **Search everything at once** in well under 2 seconds, with an optional
  **AI helper, Noah**, that writes an answer from what was found and cites the sources.
  Noah is a small AI model that runs on the device itself, always on.

## On an iPhone or Android phone

No app to install: Ark runs in the phone's browser. Open **📱 Use on your phone**
on the home page (or `/connect`) and print it — it shows a QR code to join Ark's
Wi-Fi, a QR code to open Ark (`http://ark.local` on the Pi), and how to add Ark
to the home screen (iPhone: Safari → Share → **Add to Home Screen**). Ark then
opens full-screen from its own ⛵ icon, like an app.

## Automatic updates

Whenever Ark has internet it keeps itself current, every 6 hours and a minute
after it starts (or press **Check for updates now** on the Updates page, linked
at the bottom of every page):

1. **Ark itself**: new guides, fixes and features from GitHub. It restarts
   itself to use them (only when nothing is downloading). Local edits are never
   overwritten.
   The Windows and Mac apps update the same way: the newest Ark is kept in
   `~/Ark/data/app` and the app restarts into it (if it ever fails to start,
   the app falls back to its built-in version).
2. **Noah, the AI helper**: installed the first time (see below), then kept
   current.
3. **Software Vault essentials** that aren't saved yet.
   Plus the whole **Books** shelf (about 70 public-domain books, read in the
   browser or as EPUB) and the archive.org **field manuals** (survival, medical,
   fuel, food), refreshed every 90 days. `ARK_AUTO_BOOKS=off` skips them.
4. **The library**: downloads the chosen set and swaps in newer monthly
   versions, deleting the old copy afterwards. It always leaves 5 GB free.
5. **The Drug Reference**, refreshed monthly, and the **Dictionary** every 90 days.

With no internet everything keeps working; it just waits. Settings (environment
variables, or `/etc/systemd/system/ark.service` on the Pi):

| Setting | Default | Meaning |
|---|---|---|
| `ARK_AUTO_UPDATE` | `on` | `off` turns all of this off |
| `ARK_AUTO_LIBRARY` | `essential` (laptop), `standard` (Pi) | `essential` ~22 GB, `standard` ~113 GB, `full` ~245 GB, or `off` |
| `ARK_UPDATE_HOURS` | `6` | how often to check |
| `ARK_AUTO_DICTIONARY` | `on` | `off` skips the ~530 MB Wiktionary dictionary download |
| `ARK_GITHUB_TOKEN` | — | not needed (the repo is public); only for a private fork |

**No account or token needed:** the GitHub repository is public, so every Ark —
the Pi, laptops and the Windows app — updates itself straight from it.

**Start automatically with the computer:** the Pi does this already. On a
laptop run once: `python3 scripts/autostart.py install` (Windows:
`py scripts\autostart.py install`). Ark then runs quietly in the background —
open http://localhost:8000 any time. `autostart.py remove` undoes it.

## Desktop app: Windows .exe

The easiest way to run Ark on a computer — nothing to install, no Python:

- **Windows:** download `Ark-…-windows.exe` and double-click it. Ark opens in
  your browser. Keep the black window open while you use Ark; close it (or press
  **⏻ Quit Ark** at the top of the page) to stop. The first time, Windows may say
  "Windows protected your PC": click **More info → Run anyway** (the app isn't
  signed with a paid certificate).
- **Mac:** there's no Mac app download; run Ark with `start.command` (see
  "Run it on a laptop" below).

Everything is inside the app: all guides, pictures, languages, maps viewer,
drug reference, School. Downloads (Wikipedia, maps, Software Vault, books)
are saved in an **Ark** folder in your home folder and kept up to date
automatically whenever you're online — and so is Ark itself: new guides, games
and features download in the background and the app restarts into them.

**Get it:** the `download-windows` branch on GitHub always holds the newest
`.exe`, or GitHub → **Actions** → **Build desktop app** → latest run →
*Artifacts*. (Maintainers: run the workflow, or push a `v…` tag.)

## Run it on a laptop (Windows, Mac, Linux)

Ark runs the same on a laptop as on the Pi; it just uses the laptop's own
screen instead of a Wi-Fi hotspot.

1. **Get Ark:** download the zip (GitHub → Code → Download ZIP, or the
   `ark-laptop.zip` release) and unzip it anywhere, e.g. your Documents folder.
2. **Install Python 3** if the laptop doesn't have it: python.org, or the
   installer saved in the Software Vault. On Windows, tick **"Add python.exe
   to PATH"**.
3. **Start it:**
   - **Windows:** double-click `start.bat`
   - **Mac:** double-click `start.command` (first time: right-click → Open, because it's unsigned)
   - **Linux:** run `./start.sh`

   Your browser opens Ark at http://localhost:8000. Keep the black window open
   while you use it; close it to stop Ark.
4. **Add the library and vault** (needs internet), from a terminal in the Ark folder:
   ```bash
   python3 scripts/download_content.py --profile essential   # Windows: py scripts\download_content.py ...
   python3 scripts/vault.py books
   python3 scripts/vault.py software --set essential
   ```
   Or **copy them from the Pi**: copy the Pi's `/opt/ark/data` folder into
   the Ark folder as `data` — or keep it on an external drive and start with
   `ARK_DATA_DIR=/path/to/data` (Windows: `set ARK_DATA_DIR=E:\data` before `start.bat`).

**No internet at all?** The first start needs the `libzim` package. The
`ark-laptop.zip` release includes it in a `wheels/` folder for Windows, Mac
and Linux, so setup works completely offline (run `scripts/save_wheels.sh` to
refresh it). Without it, everything except the Wikipedia library still works.

**Share from the laptop:** start with `ARK_HOST=0.0.0.0` (Windows:
`set ARK_HOST=0.0.0.0`) and other devices on the same network can open
`http://<laptop's IP>:8000`.

**Noah, the AI helper, installs itself** — on the Pi, laptops and the desktop apps.
The first time Ark is online it downloads a llama.cpp server built for your system
(or builds it from source on a Pi without a ready-made one; Ark OS installs the
compiler tools for that by itself) and the AI models into `data/ai/`, then keeps
them updated:

- **8 GB+ of memory** (e.g. a Pi 5 8 GB): two models — **Qwen2.5 3B** (2.1 GB,
  smarter) and **Qwen2.5 1.5B** (1.1 GB, about twice as fast). Noah switches by
  demand: the 3B model when it's quiet, the 1.5B model as soon as Ark gets busy
  (2+ people asking at once, or 6+ questions in 5 minutes), and back to the 3B
  after 10 quiet minutes. It only switches between answers.
- **3–8 GB:** the 1.5B model. **Under 3 GB:** Qwen2.5 0.5B.

Noah starts with Ark and stays loaded; `ARK_LLM_ALWAYS_ON=off` loads it only when
asked, `ARK_AUTO_AI=off` skips the install, `ARK_AI_MODEL=large|small|tiny` fixes
one model, `ARK_LLM_BUSY_ACTIVE`, `ARK_LLM_BUSY_PER_5MIN` and `ARK_LLM_CALM_MIN`
tune the switching, and `ARK_LLM_COMMAND` uses your own llama-server instead.
(The 3B model's licence allows free non-commercial use; the 1.5B is Apache 2.0.)

## Ark OS (test build 000.001.002)

Ark OS is a ready-to-flash Raspberry Pi image: write it to an SD card, power
on, and the Pi **is** Ark. No setup, no internet needed.

- **First boot** (a few minutes, reboots once): installs Ark from the card,
  creates the `ark` user, starts the **"Ark Library"** Wi-Fi hotspot, and turns
  on the display.
- **With a screen** (TV, monitor, touchscreen): Ark fills the screen, with a top
  bar showing the Ark OS version, clock, hotspot name, connected devices, free
  storage and temperature, and a ⏻ menu to restart, shut down, or change the
  hotspot name/password. Those controls only work on the Pi's own screen, never
  from phones on the Wi-Fi.
- **Without a screen**: phones and laptops join "Ark Library" and are sent to Ark.
- **With internet** (Ethernet, or a USB Wi-Fi stick): it updates itself and
  downloads the library (standard set) automatically.

**Get the image:**

1. **Build it on GitHub (easiest):** repo → **Actions** → **Build Ark OS
   image** → **Run workflow**. After ~20–30 min, download `ark-os-….img.xz`
   from the run's *Artifacts*.
2. **Or build it yourself** on Linux/Mac (needs Python 3, `mtools`, `xz`):
   ```bash
   python3 os/build_image.py                         # desktop (with screen support)
   python3 os/build_image.py --lite                  # headless, hotspot only
   python3 os/build_image.py --ssid "Smith Family Ark" --wifi-password "longpassword" --country GB
   ```

**Flash it:** Raspberry Pi Imager → *Choose OS* → *Use custom* → pick the
`.img.xz` → choose the SD card → **No** to "apply OS customisation settings".
Use a 32 GB+ card or USB stick for the system, and plug in a **data drive** (USB
SSD or hard drive, 256 GB–1 TB+). Ark OS finds it at every boot, mounts it and
keeps all its data there — nothing to set up. It uses the drive's existing
format (ext4, exFAT, NTFS) and keeps any files already on it; only a brand-new,
completely blank drive is formatted. The library is sized to the drive
automatically: **full** (Wikipedia with pictures, 60,000 books…) on 500 GB+,
**standard** on 200 GB+, **essential** below that. Without a drive, Ark keeps its
data on the system disk and moves it over when you add one.

**Defaults:** login `ark` / `ark` (change it: `passwd`), Wi-Fi "Ark Library"
(open unless you set a password), Ark at http://10.42.0.1 from any device.
First-boot log: `ark/firstboot.log` on the SD card's boot partition.

Works on Pi 5, Pi 4, Pi 400 and Zero 2 W (Zero: headless/lite recommended).
This is a test build: please report anything that doesn't work.

## What to buy

| Part | Recommended | Notes |
|---|---|---|
| Computer | Raspberry Pi 5, 8 GB | A Pi 4 (4 GB+) works; use `--no-ai` or the tiny model on 4 GB |
| Storage | 256 GB–1 TB USB 3 SSD (or NVMe HAT) | SD cards are slow and wear out; keep the library on the SSD |
| SD card | 32 GB, for the operating system | |
| Power | Official 27 W USB-C supply | |
| Off-grid power | USB-C PD power bank (100 W), a 12 V battery with a USB-C car adapter, or a 50–100 W solar panel + charge controller | The Pi uses ~5–10 W, roughly 120–240 Wh per day |
| Case | Case with a fan or heatsink | The AI helper works the CPU hard |

Spares worth keeping: a second SD card with the system cloned, and a second SSD
with the library copied (`rsync -a /opt/ark/data/ /media/backup/`).

## Setup (needs internet once)

1. Flash **Raspberry Pi OS (64-bit, Bookworm or newer)** with Raspberry Pi Imager.
2. Plug in the data drive (SSD). The installer sets Ark up to use it automatically.
3. Install:
   ```bash
   git clone <this repo> ark && cd ark
   sudo ./scripts/install_pi.sh            # add --no-ai on a 2-4 GB Pi
   ```
4. Download the library. Check sizes first, then pick a profile that fits:
   ```bash
   sudo -u ark /opt/ark/venv/bin/python /opt/ark/scripts/download_content.py --list
   sudo -u ark /opt/ark/venv/bin/python /opt/ark/scripts/download_content.py --profile standard
   sudo systemctl restart ark
   ```
   | Profile | Size | What's in it |
   |---|---|---|
   | essential | ~20 GB | Wikipedia summaries, all survival/medical manuals, Simple Wikipedia, PhET |
   | standard | ~110 GB | Full Wikipedia text, WikiHow, iFixit, Stack Exchange, Wikibooks, Wiktionary |
   | full | ~245 GB | Wikipedia with pictures, plus Wikiversity, Wikivoyage, Project Gutenberg |

   Downloads resume if interrupted; just run the command again. Add any other
   Kiwix book with `--add <name>` (browse names at library.kiwix.org).
5. Turn on the hotspot:
   ```bash
   sudo /opt/ark/scripts/setup_hotspot.sh                       # open network "Ark Library"
   sudo /opt/ark/scripts/setup_hotspot.sh "Ark Library" secret  # with a password
   ```
6. Optional: `sudo /opt/ark/scripts/setup_usb_gadget.sh` lets a computer reach
   Ark through a single USB cable (best on a Pi Zero 2 W; a Pi 4/5 may not get
   enough power from a laptop port).

## Maps

The 🗺️ **Maps** page shows real offline maps (OpenStreetMap): zoom and pan,
tap for coordinates (decimal and degrees/minutes/seconds), **measure**
distances, and jump to a latitude/longitude. Ark downloads a **world overview**
map automatically when online; add street-level maps of your area with
`ARK_MAPS="world;Texas;Home=-98.1,30.0,-97.4,30.6"` or
`python3 scripts/maps.py region "Texas"`. A US state at street level is roughly
0.5–3 GB. For turn-by-turn GPS on phones, use Organic Maps or OsmAnd from the
Software Vault.

## Languages

Pick a language with the 🌐 menu at the top: **English, Español, Français,
Português, Deutsch, 中文, العربية, हिन्दी, Русский, Tiếng Việt**.

- **Menus and buttons** are translated by hand in all 10 languages.
- **Emergency card** (🆘 on the home page): bleeding, CPR, choking, recovery
  position, burns, shock, rehydration drink, safe water, and danger signs —
  **hand-translated** into all 10 languages, so the most critical steps are
  never machine-translated.
- **Every guide** is machine-translated **offline** with Argos Translate (open
  source, runs on the device) and marked as such, with a link to the English
  original. Set `ARK_LANGUAGES=all` (the default on the Pi and Ark OS) or e.g.
  `es,fr`; the updater installs the translator and models the first time it has
  internet (~1 GB), then translates only what changed. Manually:
  `pip install argostranslate && python3 scripts/translate.py all`.
- **Wikipedia** in each chosen language is downloaded alongside English.
- The **AI helper** answers in the selected language.

## Drug Reference

Official label text for thousands of medicines: what each is for, dosing for
adults and children, warnings, side effects, overdose, storage, and an
interaction checker that also catches class warnings ("NSAIDs", "blood
thinners", "opioids"). Built from the FDA's public-domain label data, one
current label per medicine:

```bash
sudo -u ark /opt/ark/venv/bin/python /opt/ark/scripts/drugs.py update --clean   # ~1.5 GB download → ~300 MB
```

Re-run it now and then while you have internet to pick up new labels.

## Books & Software Vault

**Automatic:** whenever Ark has internet, it downloads the small essential apps
on its own (GPS apps, F-Droid, Kiwix, Rufus, Ventoy, 7-Zip, Python…). The
Books and Software pages show everything in the catalog with **Download**
buttons for the rest, including the big operating-system images. Set
`ARK_AUTO_VAULT=all` to fetch those automatically too, or `off` to disable.

Or from a terminal — run these on the Ark box while you still have internet (each can be re-run; it
skips what's already saved and resumes broken downloads):

```bash
V="sudo -u ark /opt/ark/venv/bin/python /opt/ark/scripts/vault.py"
$V books                              # ~70 books, ~1-2 GB (or --shelf kids)
$V software                           # everything (~15-20 GB, mostly OS images)
$V software --set essential           # just the must-haves
$V maps Us_texas_northamerica         # OsmAnd offline GPS maps for your region(s)
$V preset survival-manuals            # US Army survival/first-aid/rigging manuals,
                                      # Where There Is No Doctor, and more from archive.org
$V preset usda-food                   # USDA canning, drying, and gardening guides
$V preset fuel-and-energy             # FEMA wood gas generator plans, fuel alcohol manuals
$V search "solar cooker plans"        # search archive.org
$V archive <identifier> --glob '*.pdf'   # save any archive.org item
$V protect                            # add 10% PAR2 repair data to every file
```

OsmAnd region names are the file names on download.osmand.net without the
`_2.obf.zip` ending (e.g. `Us_california_northamerica`, `Gb_england_europe`).

**Corruption protection.** Every file's SHA-256 fingerprint is recorded when
it's saved, and checked against the publisher's own checksum where one exists
(Ubuntu/Debian, archive.org, GitHub). A weekly job (`ark-verify.timer`) re-checks
every file and, if any have rotted, repairs them from the PAR2 data that
`vault.py protect` creates. Run `vault.py verify` any time; the Software
page shows ✅ or ❌ for each file. Keep a second copy of the drive too: PAR2
fixes damaged bits, not a dead drive.

**Copyright.** The built-in lists are public-domain books and free/open-source
software. archive.org also hosts copyrighted material; when you add your own
items, stick to things you have the right to keep.

## Dictionary

`scripts/dictionary.py update` downloads English Wiktionary as extracted by
kaikki.org (~530 MB, resumable) and builds `data/dictionary.sqlite` (~550 MB):
definitions, an example, pronunciation, synonyms, word origin, every word form,
and translations into es fr pt de zh ar hi ru vi — indexed both ways, so any of
the 10 languages can be looked up (English is the bridge between them). Ark does
this by itself when online and refreshes it every 90 days (`ARK_AUTO_DICTIONARY=off`
to skip). Lookups take a few milliseconds; single-word searches in the main search
box also show the dictionary entry first. Content: CC BY-SA 4.0, Wiktionary
contributors.

## Games

Open **🎮 Games** on the home page. Everything runs in the browser and works
offline; scores go to a leaderboard on the Ark itself (`data/games/scores.json`),
shared by every phone and laptop connected to it.

- **Arcade:** Rubble (falling pieces of 3–5 blocks), Serpent, Courier (delivery
  driving), Wall Breaker, Paddle Duel, Rock Field, Updraft, Type Fast.
- **Puzzle:** Block Fit, Merge, Mines, Sudoku, Slide Puzzle, Lanterns, Memory
  Match, Echo, Picture Logic, Code Breaker, Math Race.
- **Cards:** Solitaire. **Board:** Chess, Checkers, Four in a Row, Noughts &
  Crosses, Reversi, Dots & Boxes, Mancala, Sea Battle — each against the
  computer (3 levels), two people on one device, or over the Wi-Fi.

**Playing together (📶):** everyone joins the same Ark (its Wi-Fi, or the same
network as the computer running it), opens the game and picks *With others on
this Wi-Fi*; one person starts a game, the others tap *Join*. The Ark server
relays the moves (`ark/games.py`); nothing leaves the local network. The
Windows/Mac apps only accept connections from their own computer unless you set
`ARK_HOST=0.0.0.0`.

Games live in `web/g/<id>.js` and share `web/g/kit.js` (controls, leaderboards,
the Wi-Fi lobby and a turn-based board-game framework with an alpha-beta search
for computer players).

## Using it

Join the **Ark Library** Wi-Fi. Most phones pop up the library automatically;
otherwise open **http://10.42.0.1** — or type any web address and you'll land
on Ark. Ten or more devices can use it at once.

## How it stays fast and small

- **Everything on disk stays compressed.** Library books are Kiwix ZIM files:
  compressed archives split into small blocks with a built-in full-text index.
  Opening an article unpacks only the block that holds it (milliseconds);
  nothing is ever unpacked in bulk.
- **Idle things are put away.** Library files are closed after 10 minutes
  unused, and the AI model (1–2 GB of RAM) only runs while someone is using it
  and shuts down after 10 idle minutes. Change with `ARK_IDLE_CLOSE_S` and
  `ARK_LLM_IDLE_STOP_S` in `/etc/systemd/system/ark.service`.
- **Search has a hard 1.5-second budget.** All books are searched in parallel;
  any book that is too slow is skipped for that search rather than holding
  up the page.

### Speed you can expect

- **Search:** tested at ~90 ms median and ~150 ms worst case over 500,000
  articles in 5 books on a single CPU core. Full Wikipedia is much bigger and a
  Pi core is slower, so expect a few hundred ms on a Pi 5 with an SSD. The
  1.5 s budget is the ceiling either way. Measure your own with
  `python3 scripts/bench.py http://10.42.0.1`.
- **AI answers:** the sources appear instantly, then the answer streams in word
  by word. On a Pi 5 with the default 1.5B model, expect the first words after
  roughly 3–10 seconds (plus a few seconds to load the model if it was idle),
  then a few words per second. The small model can make mistakes, which is why
  every answer cites its sources and the sources are shown above it.

## Adding your own guides

Drop a Markdown file into `content/<section>/` (sections: `survival`,
`medical`, `build`, `utilities`, `hunting`, `school/<subject>`). To add books or
software to the Vault, edit `scripts/catalog_vault.py`. Start it with `# Title`,
split it with `## Headings`, and put practice answers between `:::answers` and
`:::`. Then run `sudo systemctl restart ark` — the index rebuilds automatically
on start if missing, or force it with `python -m ark --reindex`.

## Development

```bash
pip install libzim
python3 -m ark --port 8000            # http://localhost:8000
python3 -m unittest -v tests.test_ark # end-to-end tests (real ZIM, mock AI)
```

Code: `ark/server.py` (HTTP, captive portal, SSE), `ark/handbook.py` (SQLite
FTS5 over the guides), `ark/library.py` (ZIM search/reading, idle closing),
`ark/ai.py` (on-demand llama.cpp), `ark/vault.py` (books read from zips,
resumable file downloads), `scripts/vault.py` (downloads, archive.org,
verify/repair), `web/` (offline UI, no CDNs).

> The guides are carefully written but are not a substitute for professional
> medical, electrical, or structural expertise when that is available.
