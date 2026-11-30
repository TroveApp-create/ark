#!/usr/bin/env python3
"""Download offline maps (OpenStreetMap data via Protomaps) for Ark's Maps page.

    python3 scripts/maps.py world                    # whole world, overview detail (zoom 0-6)
    python3 scripts/maps.py region "Texas"           # street-level map of a place (looked up online)
    python3 scripts/maps.py region "Home" --bbox -98.1,30.0,-97.4,30.6 --maxzoom 15
    python3 scripts/maps.py list

Uses the `pmtiles` tool (downloaded automatically) to cut just the area you ask
for out of the latest planet map, so only that part is downloaded. Ark's
updater fetches the maps in ARK_MAPS (default: world) whenever it's online.
"""
import argparse
import io
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import time
import urllib.parse
import urllib.request
import zipfile
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("ARK_DATA_DIR", ROOT / "data")) / "maps"
TOOLS = Path(os.environ.get("ARK_DATA_DIR", ROOT / "data")) / "tools"
UA = {"User-Agent": "ArkOfflineLibrary/0.3 (offline maps)"}


def get(url, timeout=60):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.read()


def pmtiles_tool():
    exe = TOOLS / ("pmtiles.exe" if os.name == "nt" else "pmtiles")
    if exe.exists():
        return exe
    if shutil.which("pmtiles"):
        return Path(shutil.which("pmtiles"))
    system = {"Linux": "Linux", "Darwin": "Darwin", "Windows": "Windows"}[platform.system()]
    arch = "arm64" if platform.machine().lower() in ("arm64", "aarch64") else "x86_64"
    rel = json.loads(get("https://api.github.com/repos/protomaps/go-pmtiles/releases/latest"))
    asset = next(a for a in rel["assets"] if f"_{system}_{arch}" in a["name"] and a["name"].endswith((".zip", ".tar.gz")))
    print(f"Downloading the pmtiles tool ({asset['name']})…")
    data = get(asset["browser_download_url"], 300)
    TOOLS.mkdir(parents=True, exist_ok=True)
    if asset["name"].endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            name = next(n for n in z.namelist() if n.split("/")[-1].startswith("pmtiles"))
            exe.write_bytes(z.read(name))
    else:
        with tarfile.open(fileobj=io.BytesIO(data)) as t:
            member = next(m for m in t.getmembers() if m.name.split("/")[-1] == "pmtiles")
            exe.write_bytes(t.extractfile(member).read())
    exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
    return exe


def latest_build():
    """URL of the newest daily planet build."""
    try:
        keys = re.findall(r"(\d{8})\.pmtiles", get("https://build-metadata.protomaps.dev/builds.json").decode())
        if keys:
            return f"https://build.protomaps.com/{max(keys)}.pmtiles"
    except Exception:
        pass
    for back in range(0, 21):
        d = (date.today() - timedelta(days=back)).strftime("%Y%m%d")
        url = f"https://build.protomaps.com/{d}.pmtiles"
        try:
            urllib.request.urlopen(urllib.request.Request(url, headers=UA, method="HEAD"), timeout=20).close()
            return url
        except Exception:
            continue
    raise RuntimeError("could not find a recent Protomaps build")


def place_bbox(place):
    q = urllib.parse.urlencode({"q": place, "format": "json", "limit": 1})
    res = json.loads(get(f"https://nominatim.openstreetmap.org/search?{q}"))
    if not res:
        raise RuntimeError(f"place not found: {place}")
    s, n, w, e = (float(x) for x in res[0]["boundingbox"])
    return f"{w},{s},{e},{n}", res[0]["display_name"]


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60] or "map"


def save_title(name, title):
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / "maps.json"
    meta = json.loads(f.read_text()) if f.exists() else {}
    meta[name] = {"title": title, "updated": time.strftime("%Y-%m-%d")}
    f.write_text(json.dumps(meta, indent=1))


def extract(name, title, bbox=None, maxzoom=6):
    OUT.mkdir(parents=True, exist_ok=True)
    tool, src = pmtiles_tool(), latest_build()
    dest, part = OUT / f"{name}.pmtiles", OUT / f"{name}.pmtiles.part"
    args = [str(tool), "extract", src, str(part), f"--maxzoom={maxzoom}"]
    if bbox:
        args.append(f"--bbox={bbox}")
    print(f"Cutting '{title}' (zoom 0–{maxzoom}) from {src.rsplit('/', 1)[-1]}…")
    subprocess.run(args, check=True)
    part.replace(dest)   # Ark only sees the map once it's complete
    save_title(name, title)
    print(f"Saved {dest} ({dest.stat().st_size / 1e6:,.0f} MB)")


def sync(spec, max_age_days=120):
    """spec: 'world;Texas;Home=-98.1,30.0,-97.4,30.6' — fetch missing or old maps."""
    problems = 0
    for item in [s.strip() for s in spec.split(";") if s.strip()]:
        name, _, bbox = item.partition("=")
        key = "world" if name.lower() == "world" else slug(name)
        f = OUT / f"{key}.pmtiles"
        if f.exists() and time.time() - f.stat().st_mtime < max_age_days * 86400:
            continue
        try:
            if key == "world":
                extract("world", "World (overview)", maxzoom=6)
            else:
                title = name
                if not bbox:
                    bbox, title = place_bbox(name)
                extract(key, title, bbox, maxzoom=14)
        except Exception as e:
            problems += 1
            print(f"  map '{name}': {e}")
    return problems


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("world")
    w.add_argument("--maxzoom", type=int, default=6)
    r = sub.add_parser("region")
    r.add_argument("place")
    r.add_argument("--bbox", help="west,south,east,north")
    r.add_argument("--maxzoom", type=int, default=14)
    sub.add_parser("list")
    a = p.parse_args()
    if a.cmd == "world":
        extract("world", "World (overview)", maxzoom=a.maxzoom)
    elif a.cmd == "region":
        bbox, title = (a.bbox, a.place) if a.bbox else place_bbox(a.place)
        extract(slug(a.place), title, bbox, a.maxzoom)
    else:
        for f in sorted(OUT.glob("*.pmtiles")):
            print(f"  {f.stem:30s} {f.stat().st_size / 1e6:10,.0f} MB")


if __name__ == "__main__":
    main()
