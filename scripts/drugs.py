#!/usr/bin/env python3
"""Build the offline Drug Reference from FDA drug labels (openFDA, public domain).

    python3 scripts/drugs.py update        download the labels (~1.5 GB) and build
    python3 scripts/drugs.py build         rebuild from already-downloaded files
    python3 scripts/drugs.py update --clean   delete the raw downloads afterwards

Result: data/drugs.sqlite (a few hundred MB): one current label per drug
(generic name + route + Rx/OTC), with indications, dosing, warnings,
interactions, pregnancy, children, overdose, and storage sections.
"""
import argparse
import io
import json
import os
import sqlite3
import sys
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ark.drugs import SECTIONS  # noqa: E402

DATA = Path(os.environ.get("ARK_DATA_DIR", ROOT / "data"))
RAW = DATA / "drugs-raw"
OUT = DATA / "drugs.sqlite"
KEEP_TYPES = {"HUMAN PRESCRIPTION DRUG", "HUMAN OTC DRUG"}


def iter_results(path):
    """Stream label objects out of a (multi-GB once unzipped) openFDA JSON file."""
    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.endswith(".json"))
        with z.open(name) as raw:
            f = io.TextIOWrapper(raw, encoding="utf-8")
            buf = ""
            while True:
                i = buf.find('"results"')
                j = buf.find("[", i) if i >= 0 else -1
                if j >= 0:
                    buf = buf[j + 1:]
                    break
                chunk = f.read(1 << 16)
                if not chunk:
                    return
                buf += chunk
            dec = json.JSONDecoder()
            while True:
                buf = buf.lstrip(" \r\n\t,")
                if buf.startswith("]"):
                    return
                try:
                    obj, end = dec.raw_decode(buf)
                except ValueError:
                    chunk = f.read(1 << 20)
                    if not chunk:
                        return
                    buf += chunk
                    continue
                yield obj
                buf = buf[end:]


def first(lst):
    return (lst or [""])[0].strip()


def build(all_labels=False):
    files = sorted(RAW.glob("*.zip"))
    if not files:
        sys.exit(f"No label files in {RAW}. Run: drugs.py update")
    tmp = OUT.with_suffix(".building")
    tmp.unlink(missing_ok=True)
    db = sqlite3.connect(tmp)
    db.executescript("""
        CREATE TABLE stage (k TEXT, generic TEXT, brands TEXT, route TEXT, type TEXT,
                            manufacturer TEXT, effective TEXT, nsec INT, sections BLOB);
        CREATE TABLE drugs (id INTEGER PRIMARY KEY, generic TEXT, brands TEXT, route TEXT,
                            type TEXT, manufacturer TEXT, effective TEXT, sections BLOB);
    """)
    n = kept = 0
    for path in files:
        print(f"  reading {path.name}")
        rows = []
        for r in iter_results(path):
            n += 1
            of = r.get("openfda") or {}
            ptype = first(of.get("product_type"))
            if not all_labels and ptype not in KEEP_TYPES:
                continue
            generic = first(of.get("generic_name")) or first(of.get("substance_name"))
            if not generic:
                continue
            route = ", ".join(sorted(of.get("route") or []))
            secs = {k: "\n\n".join(r[k]).strip() for k, _ in SECTIONS if r.get(k)}
            if not secs:
                continue
            brands = sorted({b.strip() for b in of.get("brand_name") or [] if b.strip()})
            key = f"{generic.lower()}|{route.lower()}|{ptype}"
            rows.append((key, generic, json.dumps(brands), route, ptype, first(of.get("manufacturer_name")),
                         r.get("effective_time", ""), len(secs), zlib.compress(json.dumps(secs).encode(), 6)))
            kept += 1
            if len(rows) >= 2000:
                db.executemany("INSERT INTO stage VALUES (?,?,?,?,?,?,?,?,?)", rows)
                rows = []
        db.executemany("INSERT INTO stage VALUES (?,?,?,?,?,?,?,?,?)", rows)
        db.commit()
    print(f"  {n:,} labels read, {kept:,} human drug labels kept; choosing the newest per drug…")
    db.executescript("""
        CREATE INDEX stage_k ON stage(k);
        INSERT INTO drugs (generic, brands, route, type, manufacturer, effective, sections)
        SELECT generic, brands, route, type, manufacturer, effective, sections FROM (
            SELECT *, ROW_NUMBER() OVER (PARTITION BY k ORDER BY effective DESC, nsec DESC) AS rn FROM stage
        ) WHERE rn = 1;
    """)
    # every brand name seen for a drug, from any manufacturer
    allbrands = {}
    for k, b in db.execute("SELECT k, brands FROM stage"):
        allbrands.setdefault(k, set()).update(json.loads(b))
    for rid, g, route, t in db.execute("SELECT id, generic, route, type FROM drugs").fetchall():
        k = f"{g.lower()}|{route.lower()}|{t}"
        db.execute("UPDATE drugs SET brands=? WHERE id=?", (json.dumps(sorted(allbrands.get(k, []))[:40]), rid))
    db.executescript("""
        DROP TABLE stage;
        CREATE VIRTUAL TABLE drug_fts USING fts5(generic, brands, uses, tokenize='porter unicode61');
    """)
    for rid, g, b, s in db.execute("SELECT id, generic, brands, sections FROM drugs").fetchall():
        secs = json.loads(zlib.decompress(s))
        uses = (secs.get("indications_and_usage") or secs.get("purpose") or "")[:3000]
        db.execute("INSERT INTO drug_fts(rowid, generic, brands, uses) VALUES (?,?,?,?)",
                   (rid, g, " ".join(json.loads(b)), uses))
    count = db.execute("SELECT COUNT(*) FROM drugs").fetchone()[0]
    db.commit()
    db.execute("VACUUM")
    db.close()
    tmp.replace(OUT)
    print(f"Drug Reference ready: {count:,} drugs, {OUT.stat().st_size / 1e6:,.0f} MB → {OUT}")


def update(a):
    from vault import download, get
    index = json.loads(get("https://api.fda.gov/download.json"))
    parts = index["results"]["drug"]["label"]["partitions"]
    print(f"{len(parts)} label files, about {sum(float(p.get('size_mb', 0)) for p in parts):,.0f} MB")
    RAW.mkdir(parents=True, exist_ok=True)
    wanted = set()
    for p in parts:
        name = p["file"].rsplit("/", 1)[-1]
        wanted.add(name)
        if (RAW / name).exists():
            continue
        print(f"\n==> {name}")
        download(p["file"], RAW / name)
    for old in RAW.glob("*.zip"):  # files from a previous FDA export
        if old.name not in wanted:
            old.unlink()
    build(a.all_labels)
    if a.clean:
        for f in RAW.glob("*.zip"):
            f.unlink()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["update", "build"])
    p.add_argument("--clean", action="store_true", help="delete raw downloads after building")
    p.add_argument("--all-labels", action="store_true", help="also keep animal/other labels")
    a = p.parse_args()
    update(a) if a.cmd == "update" else build(a.all_labels)


if __name__ == "__main__":
    main()
