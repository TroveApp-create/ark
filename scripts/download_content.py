#!/usr/bin/env python3
"""Download the offline library (Kiwix ZIM files) and the AI model.

Looks up the newest version of each book in the Kiwix catalog, so this keeps
working as new monthly builds are published. Downloads resume if interrupted.

    python3 scripts/download_content.py --list
    python3 scripts/download_content.py --profile standard
    python3 scripts/download_content.py --profile standard --dry-run
    python3 scripts/download_content.py --add wikipedia_en_all_maxi
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZIM_DIR = Path(os.environ.get("ARK_ZIM_DIR", ROOT / "data" / "zim"))
MODEL_DIR = ROOT / "data" / "models"
CATALOG = "https://library.kiwix.org/catalog/v2/entries"

# name candidates are tried in order (Kiwix occasionally renames books).
# priority: lower shows first in search results. Sizes are rough, for planning.
BOOKS = [
    # --- survival & practical -------------------------------------------------
    dict(key="post-disaster", names=["zimgit-post-disaster_en"], title="Post-Disaster Resources",
         section="survival", priority=5, gb=0.6, profiles="essential standard full"),
    dict(key="water", names=["zimgit-water_en"], title="Water & Sanitation Manuals",
         section="survival", priority=5, gb=0.2, profiles="essential standard full"),
    dict(key="medicine", names=["zimgit-medicine_en"], title="Medical Manuals",
         section="medical", priority=5, gb=0.1, profiles="essential standard full"),
    dict(key="food", names=["zimgit-food-preparation_en"], title="Food Preparation",
         section="survival", priority=6, gb=0.1, profiles="essential standard full"),
    dict(key="knots", names=["zimgit-knots_en"], title="Knots", section="survival",
         priority=6, gb=0.1, profiles="essential standard full"),
    dict(key="mdwiki", names=["mdwiki_en_all_maxi", "mdwiki_en_all_nopic", "mdwiki_en_all"],
         title="MDWiki (medical encyclopedia)", section="medical", priority=8, gb=2,
         profiles="essential standard full"),
    dict(key="wikipedia-medicine", names=["wikipedia_en_medicine_maxi", "wikipedia_en_medicine_nopic"],
         title="Wikipedia: Medicine (diseases, drugs, anatomy)", section="medical", priority=7, gb=2,
         profiles="essential standard full"),
    dict(key="wikem", names=["wikem_en_all_maxi", "wikem_en_all"], title="WikEM (emergency medicine)",
         section="medical", priority=8, gb=0.5, profiles="standard full"),
    dict(key="appropedia", names=["appropedia_en_all_maxi", "appropedia_en_all"],
         title="Appropedia (sustainable living, DIY tech)", section="build", priority=10, gb=1,
         profiles="essential standard full"),
    dict(key="wikihow", names=["wikihow_en_maxi", "wikihow_en_all_maxi"], title="WikiHow",
         section="survival", priority=12, gb=30, profiles="standard full"),
    dict(key="ifixit", names=["ifixit_en_all", "ifixit_en_all_maxi"], title="iFixit repair guides",
         section="build", priority=14, gb=3.5, profiles="standard full"),
    dict(key="se-diy", names=["diy.stackexchange.com_en_all"], title="Home Improvement Q&A",
         section="build", priority=16, gb=1.5, profiles="standard full"),
    dict(key="se-electronics", names=["electronics.stackexchange.com_en_all"],
         title="Electronics Q&A", section="utilities", priority=16, gb=3.5, profiles="standard full"),
    dict(key="se-outdoors", names=["outdoors.stackexchange.com_en_all"], title="Outdoors Q&A",
         section="survival", priority=16, gb=0.3, profiles="standard full"),
    dict(key="se-gardening", names=["gardening.stackexchange.com_en_all"], title="Gardening Q&A",
         section="survival", priority=16, gb=0.8, profiles="standard full"),
    dict(key="se-cooking", names=["cooking.stackexchange.com_en_all"], title="Cooking Q&A",
         section="survival", priority=18, gb=0.3, profiles="standard full"),
    dict(key="se-sustainability", names=["sustainability.stackexchange.com_en_all"],
         title="Sustainable Living Q&A", section="survival", priority=18, gb=0.1, profiles="standard full"),
    # --- general knowledge ----------------------------------------------------
    dict(key="wikipedia", names=["wikipedia_en_all_nopic"], title="Wikipedia (text only)",
         section="library", priority=20, gb=50, profiles="standard"),
    dict(key="wikipedia-maxi", names=["wikipedia_en_all_maxi"], title="Wikipedia (with pictures)",
         section="library", priority=20, gb=110, profiles="full"),
    dict(key="wikipedia-mini", names=["wikipedia_en_all_mini"], title="Wikipedia (summaries)",
         section="library", priority=20, gb=13, profiles="essential"),
    dict(key="wiktionary", names=["wiktionary_en_all_nopic", "wiktionary_en_all_maxi"],
         title="Wiktionary (dictionary)", section="library", priority=30, gb=8, profiles="standard full"),
    dict(key="wikivoyage", names=["wikivoyage_en_all_maxi", "wikivoyage_en_all_nopic"],
         title="Wikivoyage (maps & places)", section="library", priority=40, gb=1, profiles="full"),
    # --- school ---------------------------------------------------------------
    dict(key="simple-wikipedia", names=["wikipedia_en_simple_all_maxi", "wikipedia_en_simple_all_nopic"],
         title="Simple English Wikipedia (for kids)", section="school", priority=22, gb=3,
         profiles="essential standard full"),
    dict(key="wikibooks", names=["wikibooks_en_all_maxi", "wikibooks_en_all_nopic"],
         title="Wikibooks (free textbooks)", section="school", priority=24, gb=5, profiles="standard full"),
    dict(key="phet", names=["phet_en_all", "phet_en"], title="PhET science & math simulations",
         section="school", priority=24, gb=0.1, profiles="essential standard full"),
    dict(key="wikiversity", names=["wikiversity_en_all_maxi", "wikiversity_en_all_nopic"],
         title="Wikiversity (courses)", section="school", priority=26, gb=2, profiles="full"),
    dict(key="gutenberg", names=["gutenberg_en_all"], title="Project Gutenberg (60,000+ books)",
         section="school", priority=50, gb=70, profiles="full"),
]

MODELS = {
    # Qwen2.5 instruct GGUFs: small, good at following "answer from sources" prompts.
    "small": ("qwen2.5-1.5b-instruct-q4_k_m.gguf",
              "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf"),
    "tiny": ("qwen2.5-0.5b-instruct-q4_k_m.gguf",
             "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf"),
}

NS = {"a": "http://www.w3.org/2005/Atom"}


def resolve(name):
    """Return (url, size_bytes) of the newest ZIM for a catalog book name."""
    url = f"{CATALOG}?{urllib.parse.urlencode({'name': name, 'count': 5})}"
    with urllib.request.urlopen(url, timeout=30) as r:
        feed = ET.fromstring(r.read())
    best = None
    for entry in feed.findall("a:entry", NS):
        for link in entry.findall("a:link", NS):
            href = link.get("href", "")
            if link.get("type") == "application/x-zim" or href.endswith(".zim.meta4"):
                href = re.sub(r"\.meta4$", "", href)
                size = int(link.get("length") or 0)
                if best is None or href > best[0]:  # filenames end in _YYYY-MM.zim
                    best = (href, size)
    return best


def exact_size(url, catalog_size=0):
    """The file's real size. The Kiwix catalog rounds sizes up to whole KiB, so ask the server first."""
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Ark-offline-library"})
        with urllib.request.urlopen(req, timeout=30) as r:
            n = int(r.headers.get("Content-Length") or 0)
            if n:
                return n
    except (OSError, ValueError):
        pass
    return catalog_size


def size_ok(actual, expected):
    """Exact match, or within the catalog's KiB rounding when the server didn't give an exact size."""
    return not expected or actual == expected or (expected % 1024 == 0 and 0 <= expected - actual < 1024)


def download(url, dest: Path, size=0):
    size = exact_size(url, size)
    if dest.exists() and size and size_ok(dest.stat().st_size, size):
        print(f"  already complete: {dest.name}")
        return
    part = dest.with_name(dest.name + ".part")
    if shutil.which("aria2c"):
        subprocess.run(["aria2c", "-c", "-x4", "-s4", "--file-allocation=none",
                        "-d", str(part.parent), "-o", part.name, url], check=True)
    elif shutil.which("wget"):
        subprocess.run(["wget", "-c", "-O", str(part), url], check=True)
    else:
        have = part.stat().st_size if part.exists() else 0
        req = urllib.request.Request(url, headers={"Range": f"bytes={have}-"} if have else {})
        with urllib.request.urlopen(req, timeout=60) as r, open(part, "ab" if have else "wb") as f:
            total = have + int(r.headers.get("Content-Length") or 0)
            while chunk := r.read(1 << 20):
                f.write(chunk)
                have += len(chunk)
                print(f"\r  {have / 1e9:.2f} / {total / 1e9:.2f} GB", end="", flush=True)
        print()
    if not size_ok(part.stat().st_size, size):
        sys.exit(f"  size mismatch for {dest.name}; run again to resume")
    part.replace(dest)


def write_books_json(selected):
    meta_path = ZIM_DIR / "books.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    for b in selected:
        for n in b["names"]:
            meta[n] = dict(title=b["title"], section=b["section"], priority=b["priority"])
    meta_path.write_text(json.dumps(meta, indent=2))


def remove_old_versions(name, keep: Path, library=None):
    """After a newer monthly build finishes, delete older files of the same book."""
    pat = re.compile(re.escape(name) + r"_\d{4}-\d{2}\.zim$")
    for old in ZIM_DIR.glob(name + "_*.zim"):
        if old != keep and pat.match(old.name):
            if library is not None:
                library.forget(old.stem)  # close it first (Windows can't delete open files)
            try:
                old.unlink()
                print(f"  removed older version {old.name}")
            except OSError as e:
                print(f"  could not remove {old.name} yet ({e}); will retry next update")


def sync(profile=None, extra=(), model=None, dry_run=False, reserve_gb=5, library=None):
    """Download/refresh the books of a profile. Returns the number of problems."""
    selected = [b for b in BOOKS if profile and profile in b["profiles"]]
    for e in extra:
        b = next((b for b in BOOKS if e in (b["key"], *b["names"])), None)
        selected.append(b or dict(key=e, names=[e], title=e, section="library", priority=50, gb=0, profiles=""))
    ZIM_DIR.mkdir(parents=True, exist_ok=True)
    plan, failed = [], []
    for b in selected:
        found, name = None, None
        for name in b["names"]:
            try:
                found = resolve(name)
            except Exception as e:
                print(f"  catalog error for {name}: {e}")
            if found:
                break
        if not found:
            failed.append(b["key"])
            print(f"  {b['title']:45s} NOT FOUND in catalog (tried {', '.join(b['names'])})")
            continue
        dest = ZIM_DIR / found[0].rsplit("/", 1)[-1]
        have = dest.exists() and size_ok(dest.stat().st_size, found[1])
        print(f"  {b['title']:45s} {found[1] / 1e9:7.2f} GB  {dest.name}{'  (up to date)' if have else ''}")
        if not have:
            plan.append((b, name, found[0], found[1], dest))
    need = sum(p[3] for p in plan)
    free = shutil.disk_usage(ZIM_DIR).free
    print(f"\nTo download: {need / 1e9:.1f} GB, free space {free / 1e9:.1f} GB")
    if dry_run:
        return len(failed)
    write_books_json(selected)
    for b, name, url, size, dest in plan:
        free = shutil.disk_usage(ZIM_DIR).free
        if size and size + reserve_gb * 1e9 > free:
            print(f"\n  skipping {b['title']}: needs {size / 1e9:.1f} GB plus {reserve_gb} GB spare, "
                  f"only {free / 1e9:.1f} GB free")
            failed.append(b["key"])
            continue
        print(f"\n==> {b['title']}")
        try:
            download(url, dest, size)
            remove_old_versions(name, dest, library)
        except (Exception, SystemExit) as e:
            print(f"  FAILED: {e}")
            failed.append(b["key"])
    if model and model != "none":
        fname, url = MODELS[model]
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        if not (MODEL_DIR / fname).exists():
            print(f"\n==> AI model {fname}")
            download(url, MODEL_DIR / fname)
        link = MODEL_DIR / "model.gguf"
        link.unlink(missing_ok=True)
        try:
            link.symlink_to(fname)
        except OSError:  # Windows without symlink rights
            shutil.copyfile(MODEL_DIR / fname, link)
    if failed:
        print("\nNot downloaded: " + ", ".join(failed))
    print(f"\nDone. Saved to {ZIM_DIR}. A running Ark picks up new books within 30 seconds.")
    return len(failed)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--profile", choices=["essential", "standard", "full"])
    p.add_argument("--add", nargs="*", default=[], help="extra book keys or catalog names")
    p.add_argument("--model", choices=list(MODELS) + ["none"], default=None)
    p.add_argument("--list", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()

    if a.list or not (a.profile or a.add or a.model):
        print("Profiles (approximate sizes):")
        for prof in ("essential", "standard", "full"):
            gb = sum(b["gb"] for b in BOOKS if prof in b["profiles"])
            print(f"  {prof:10s} ~{gb:.0f} GB")
        print("\nBooks:")
        for b in BOOKS:
            print(f"  {b['key']:18s} ~{b['gb']:>5} GB  [{b['profiles']}]  {b['title']}")
        print("\nModels: " + ", ".join(f"{k} ({v[0]})" for k, v in MODELS.items()))
        return
    model = a.model or ("small" if a.profile else "none")
    sys.exit(1 if sync(a.profile, a.add, model, a.dry_run) else 0)


if __name__ == "__main__":
    main()
