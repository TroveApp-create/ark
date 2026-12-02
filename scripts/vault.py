#!/usr/bin/env python3
"""Fill and protect the Vault: books, software, maps, and archive.org items.

    vault.py books [--shelf kids]          download the bookshelf (Project Gutenberg)
    vault.py software [--set essential]    download recovery software, GPS apps, installers
    vault.py maps <OsmAnd region> ...      offline GPS maps, e.g. Us_texas_northamerica
    vault.py search "where there is no doctor"            search archive.org
    vault.py archive <identifier> [--glob '*.pdf']        download an archive.org item
    vault.py preset survival-manuals       archive.org field manuals & handbooks
    vault.py list                          what is stored
    vault.py verify                        re-check every file's SHA-256 (detects corruption)
    vault.py protect [--percent 10]        add PAR2 repair data so corrupt files can be fixed
    vault.py repair                        fix corrupt files using the PAR2 data

Every downloaded file's SHA-256 is recorded in manifest.json. Where the
publisher supplies a checksum (Ubuntu/Debian SHA256SUMS, archive.org MD5s,
GitHub release digests) it is checked during download.
"""
import argparse
import fnmatch
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog_vault import BOOKS, SOFTWARE, PRESETS  # noqa: E402

VAULT = Path(os.environ.get("ARK_VAULT_DIR", ROOT / "data" / "vault"))
UA = {"User-Agent": "ArkOfflineLibrary/0.2 (personal offline archive)"}
GUTENBERG = os.environ.get("ARK_GUTENBERG_MIRROR", "https://www.gutenberg.org")
# gutenberg.org sometimes refuses automated downloads (503); its official mirror serves the same files.
GUTENBERG_MIRRORS = [GUTENBERG, "https://gutenberg.pglaf.org"]


# ---------------------------------------------------------------- manifest --
def load():
    p = VAULT / "manifest.json"
    return json.loads(p.read_text()) if p.exists() else {"items": []}


def save(m):
    VAULT.mkdir(parents=True, exist_ok=True)
    tmp = VAULT / "manifest.json.tmp"
    tmp.write_text(json.dumps(m, indent=1))
    tmp.replace(VAULT / "manifest.json")


def upsert(m, item):
    m["items"] = [i for i in m["items"] if not (i["id"] == item["id"] and i["kind"] == item["kind"])]
    m["items"].append(item)
    save(m)


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------- download --
def get(url, timeout=60):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.read()


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def download(url, dest: Path, expect=None):
    """Download with resume. expect: {'sha256'|'md5'|'sha1': hex} to verify against."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    have = part.stat().st_size if part.exists() else 0
    headers = dict(UA, **({"Range": f"bytes={have}-"} if have else {}))
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60)
    except urllib.error.HTTPError as e:
        if e.code == 416 and have:  # already fully downloaded
            r = None
        else:
            raise
    if r is not None:
        mode = "ab" if have and r.status == 206 else "wb"
        have = have if mode == "ab" else 0
        total = have + int(r.headers.get("Content-Length") or 0)
        with r, open(part, mode) as f:
            last = 0
            while chunk := r.read(1 << 20):
                f.write(chunk)
                have += len(chunk)
                if time.monotonic() - last > 1:
                    last = time.monotonic()
                    print(f"\r    {have / 1e6:,.0f} / {total / 1e6:,.0f} MB", end="", flush=True)
        print(f"\r    {have / 1e6:,.1f} MB downloaded" + " " * 20)
    if expect:
        algo, want = next(iter(expect.items()))
        h = hashlib.new(algo)
        with open(part, "rb") as f:
            while chunk := f.read(1 << 20):
                h.update(chunk)
        if h.hexdigest().lower() != want.lower():
            part.unlink()
            raise RuntimeError(f"{algo} mismatch for {dest.name} (corrupt or tampered download, deleted)")
        print(f"    {algo} verified against publisher checksum")
    part.replace(dest)
    return dict(name=dest.name, size=dest.stat().st_size, sha256=sha256_file(dest),
                status="ok", source=url)


# ---------------------------------------------------------------- resolvers --
def links(url):
    page = get(url).decode("utf-8", "replace")
    return [html.unescape(h) for h in re.findall(r'href="([^"?#]+)"', page)]


def version_key(s):
    return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", s)]


def resolve(src):
    """Turn a catalog source into a list of (url, filename, expected-checksum)."""
    if "url" in src:
        return [(src["url"], src["filename"], None)]
    if "github" in src:
        rel = json.loads(get(f"https://api.github.com/repos/{src['github']}/releases/latest"))
        out = []
        for a in rel["assets"]:
            if re.search(src["asset"], a["name"]):
                d = a.get("digest") or ""
                out.append((a["browser_download_url"], a["name"],
                            {"sha256": d[7:]} if d.startswith("sha256:") else None))
        return out[:1]
    if "fdroid" in src:
        info = json.loads(get(f"https://f-droid.org/api/v1/packages/{src['fdroid']}"))
        code = info["suggestedVersionCode"]
        return [(f"https://f-droid.org/repo/{src['fdroid']}_{code}.apk", f"{src['fdroid']}.apk", None)]
    if "sums" in src:  # Ubuntu/Debian style SHA256SUMS next to the images
        base = src["sums"].rsplit("/", 1)[0] + "/"
        for line in get(src["sums"]).decode().splitlines():
            parts = line.split()
            if len(parts) == 2 and re.search(src["match"], parts[1]):
                name = parts[1].lstrip("*")
                return [(base + name, name, {"sha256": parts[0]})]
        return []
    if "chain" in src:  # walk directory listings, newest match first, backing off if a level is empty
        def walk(url, steps):
            if not steps:
                return url
            cands = sorted({h for h in links(url) if re.search(steps[0], h)}, key=version_key, reverse=True)
            for c in cands[:5]:
                found = walk(urllib.parse.urljoin(url, c), steps[1:])
                if found:
                    return found
            return None
        url = walk(src["chain"], src["steps"])
        return [(url, url.rstrip("/").rsplit("/", 1)[-1], None)] if url else []
    raise ValueError(f"unknown source {src}")


# ---------------------------------------------------------------- commands --
def cmd_books(a):
    m = load()
    have = {i["id"] for i in m["items"] if i["kind"] == "books"}
    for b in BOOKS:
        if a.shelf and b["shelf"] != a.shelf:
            continue
        bid = f"pg{b['pg']}"
        if bid in have and not a.force:
            continue
        print(f"\n==> {b['title']} ({b['author']})")
        d = VAULT / "books" / bid
        files = []
        try:
            # HTML with pictures, zipped by Gutenberg: read in the browser straight from the zip.
            n = b["pg"]
            files.append(download_first([f"{m}/cache/epub/{n}/pg{n}-h.zip" for m in GUTENBERG_MIRRORS], d / "book.zip"))
            files.append(download_first([f"{GUTENBERG}/ebooks/{n}.epub3.images"] +
                                        [f"{m}/cache/epub/{n}/pg{n}-images-3.epub" for m in GUTENBERG_MIRRORS],
                                        d / "book.epub"))
        except Exception as e:
            print(f"    FAILED: {e}")
            continue
        got = gutenberg_title(d / "book.zip")
        if got and not title_matches(b["title"], got):
            print(f"    WARNING: expected '{b['title']}' but the file says '{got}'. Check the ID in catalog_vault.py")
        upsert(m, dict(id=bid, kind="books", title=b["title"], author=b["author"], shelf=b["shelf"],
                       notes=b.get("notes", ""), source=f"Project Gutenberg #{b['pg']}",
                       files=files, checked_at=now()))
        time.sleep(2)  # be polite to Gutenberg's servers


def download_first(urls, dest):
    """Try each URL in turn (main site, then mirrors) until one works."""
    err = None
    for url in urls:
        try:
            return download(url, dest)
        except Exception as e:  # 503 from a busy/blocking server, 404 on a mirror, ...
            err = e
            part = dest.with_name(dest.name + ".part")
            part.unlink(missing_ok=True)
    raise err


def gutenberg_title(zpath):
    import zipfile
    try:
        with zipfile.ZipFile(zpath) as z:
            page = next(n for n in z.namelist() if n.endswith((".html", ".htm")))
            m = re.search(r"<title>(.*?)</title>", z.read(page).decode("utf-8", "replace"), re.S | re.I)
            return html.unescape(re.sub(r"\s+", " ", m.group(1))).strip() if m else ""
    except Exception:
        return ""


def title_matches(want, got):
    w = set(re.findall(r"[a-z]{4,}", want.lower()))
    return not w or bool(w & set(re.findall(r"[a-z]{4,}", got.lower())))


def cmd_software(a):
    m = load()
    for s in SOFTWARE:
        if a.set == "essential" and not s.get("essential"):
            continue
        if a.only and s["id"] not in a.only:
            continue
        print(f"\n==> {s['title']} [{s['platform']}]")
        try:
            targets = resolve(s["source"])
            if not targets:
                print("    not found (the publisher may have renamed it); skipped")
                continue
            files = [download(url, VAULT / "software" / s["id"] / name, expect)
                     for url, name, expect in targets]
        except Exception as e:
            print(f"    FAILED: {e}")
            continue
        upsert(m, dict(id=s["id"], kind="software", title=s["title"], category=s["category"],
                       platform=s["platform"], notes=s.get("notes", ""), files=files, checked_at=now(),
                       source=targets[0][0]))


def cmd_maps(a):
    m = load()
    for region in a.regions:
        name = f"{region}_2.obf.zip"
        print(f"\n==> OsmAnd offline map: {region}")
        try:
            f = download(f"https://download.osmand.net/download?standard=yes&file={name}",
                         VAULT / "software" / f"map-{region.lower()}" / name)
        except Exception as e:
            print(f"    FAILED: {e}")
            continue
        upsert(m, dict(id=f"map-{region.lower()}", kind="software", category="GPS & Maps",
                       title=f"OsmAnd map: {region.replace('_', ' ')}", platform="Android/iPhone (OsmAnd)",
                       notes="Unzip and copy the .obf file into OsmAnd's data folder (Android/obb or "
                             "OsmAnd → Settings → Data storage) to use GPS navigation offline.",
                       files=[f], checked_at=now(), source="download.osmand.net"))


def ia_search(query, rows=15, mediatype=None):
    q = query + (f" AND mediatype:{mediatype}" if mediatype else "")
    params = urllib.parse.urlencode({"q": q, "rows": rows, "output": "json", "sort[]": "downloads desc",
                                     "fl[]": ["identifier", "title", "mediatype", "item_size", "licenseurl"]},
                                    doseq=True)
    return json.loads(get(f"https://archive.org/advancedsearch.php?{params}"))["response"]["docs"]


def cmd_search(a):
    for d in ia_search(a.query, a.rows, a.mediatype):
        size = f"{int(d.get('item_size') or 0) / 1e6:,.0f} MB"
        print(f"  {d['identifier']:50s} {d.get('mediatype', ''):9s} {size:>10s}  {str(d.get('title'))[:70]}")
    print("\nDownload one with:  vault.py archive <identifier> [--glob '*.pdf']")


def ia_download(identifier, globs, category, title=None, max_mb=None):
    meta = json.loads(get(f"https://archive.org/metadata/{urllib.parse.quote(identifier)}"))
    if not meta.get("files"):
        raise RuntimeError("item not found or has no files")
    md = meta.get("metadata", {})
    files = []
    for f in meta["files"]:
        name = f["name"]
        if f.get("source") == "metadata" or name.endswith(("_meta.xml", "_files.xml", "_meta.sqlite")):
            continue
        if globs and not any(fnmatch.fnmatch(name.lower(), g.lower()) for g in globs):
            continue
        if max_mb and int(f.get("size") or 0) > max_mb * 1e6:
            print(f"    skipping {name} ({int(f['size']) / 1e6:,.0f} MB > --max-mb)")
            continue
        print(f"  -> {name}")
        url = f"https://archive.org/download/{urllib.parse.quote(identifier)}/{urllib.parse.quote(name)}"
        expect = {"md5": f["md5"]} if f.get("md5") else None
        files.append(download(url, VAULT / "archive" / identifier / Path(name).name, expect))
    if not files:
        raise RuntimeError("no files matched; use --glob to pick formats (see vault.py search)")
    t = md.get("title") or identifier
    return dict(id=identifier, kind="archive", title=title or (t if isinstance(t, str) else t[0]),
                author=md.get("creator") if isinstance(md.get("creator"), str) else None,
                category=category, notes=(md.get("licenseurl") and f"License: {md['licenseurl']}") or "",
                source=f"https://archive.org/details/{identifier}", files=files, checked_at=now())


def cmd_archive(a):
    m = load()
    item = ia_download(a.identifier, a.glob, a.category, max_mb=a.max_mb)
    upsert(m, item)
    print(f"Saved {len(item['files'])} file(s) from archive.org")


def cmd_preset(a):
    m = load()
    preset = PRESETS[a.name]
    for q in preset["queries"]:
        print(f"\n==> archive.org: {q['query']}")
        try:
            docs = ia_search(q["query"], rows=q.get("take", 1), mediatype=q.get("mediatype", "texts"))
            if not docs:
                print("    no results")
            for d in docs:
                print(f"    {d['identifier']}: {d.get('title')}")
                upsert(m, ia_download(d["identifier"], q.get("glob", ["*.pdf"]), preset["category"],
                                      max_mb=q.get("max_mb", 500)))
        except Exception as e:
            print(f"    FAILED: {e}")


def all_files(m):
    for it in m["items"]:
        for f in it.get("files", []):
            yield it, f, VAULT / it["kind"] / it["id"] / f["name"]


def cmd_list(a):
    m = load()
    total = 0
    for it, f, p in all_files(m):
        total += f["size"]
        print(f"  {it['kind']:8s} {f.get('status', '?'):9s} {f['size'] / 1e6:10,.1f} MB  {it['title'][:45]:45s} {f['name']}")
    print(f"\n{len(m['items'])} items, {total / 1e9:.2f} GB")


def cmd_verify(a):
    m = load()
    bad = 0
    for it, f, p in all_files(m):
        if not p.exists():
            f["status"] = "missing"
        else:
            f["status"] = "ok" if sha256_file(p) == f["sha256"] else "corrupt"
        if f["status"] != "ok":
            bad += 1
            print(f"  {f['status'].upper():8s} {p.relative_to(VAULT)}")
        it["checked_at"] = now()
    save(m)
    print(f"Checked {sum(1 for _ in all_files(m))} files: {bad} problem(s).")
    if bad:
        print("Run 'vault.py repair' (needs PAR2 data from 'vault.py protect') or re-download.")
    return bad


def need_par2():
    if not shutil.which("par2"):
        sys.exit("par2 is not installed:  sudo apt install par2")


def cmd_protect(a):
    need_par2()
    for it, f, p in all_files(load()):
        if p.exists() and not p.with_name(p.name + ".par2").exists():
            print(f"  protecting {p.relative_to(VAULT)}")
            subprocess.run(["par2", "create", "-q", f"-r{a.percent}", "-n1", str(p) + ".par2", str(p)], check=True)


def cmd_repair(a):
    need_par2()
    m = load()
    for it, f, p in all_files(m):
        par = p.with_name(p.name + ".par2")
        if f.get("status") in ("corrupt", "missing") and par.exists():
            print(f"  repairing {p.relative_to(VAULT)}")
            ok = subprocess.run(["par2", "repair", "-q", str(par)]).returncode == 0
            if ok and sha256_file(p) == f["sha256"]:
                f["status"] = "ok"
                for leftover in p.parent.glob(p.name + ".[0-9]*"):  # par2 keeps the damaged copy
                    leftover.unlink()
                print("    repaired and verified")
            else:
                print("    could not repair; re-download it")
    save(m)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("books")
    s.add_argument("--shelf")
    s.add_argument("--force", action="store_true")
    s = sub.add_parser("software")
    s.add_argument("--set", choices=["essential", "all"], default="all")
    s.add_argument("--only", nargs="*")
    s = sub.add_parser("maps")
    s.add_argument("regions", nargs="+", help="OsmAnd region names, e.g. Us_texas_northamerica")
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--rows", type=int, default=15)
    s.add_argument("--mediatype", help="texts, software, movies, audio, image")
    s = sub.add_parser("archive")
    s.add_argument("identifier")
    s.add_argument("--glob", nargs="*", help="e.g. '*.pdf' '*.epub' '*.iso'")
    s.add_argument("--category", default="From archive.org")
    s.add_argument("--max-mb", type=float)
    s = sub.add_parser("preset")
    s.add_argument("name", choices=list(PRESETS))
    sub.add_parser("list")
    sub.add_parser("verify")
    s = sub.add_parser("protect")
    s.add_argument("--percent", type=int, default=10)
    sub.add_parser("repair")
    a = p.parse_args()
    VAULT.mkdir(parents=True, exist_ok=True)
    sys.exit(globals()["cmd_" + a.cmd](a) and 1 or 0)


if __name__ == "__main__":
    main()
