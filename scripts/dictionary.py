#!/usr/bin/env python3
"""Build Ark's offline multilingual dictionary from English Wiktionary (via kaikki.org).

    python3 scripts/dictionary.py update          download (~530 MB, resumable) and build
    python3 scripts/dictionary.py build           rebuild from the downloaded file
    python3 scripts/dictionary.py update --clean  delete the download afterwards
    python3 scripts/dictionary.py build --src FILE.jsonl[.gz]   build from another extract

Result: data/dictionary.sqlite — English words with pronunciation, parts of speech,
definitions, an example, synonyms and translations into Ark's other 9 languages
(es fr pt de zh ar hi ru vi). Translations are also indexed in reverse, so a word
typed in any of those languages finds its English entry (and from there the
other languages). Word forms ("ran", "geese") point to their base word.
Wiktionary text is CC BY-SA 4.0: https://en.wiktionary.org (extracted by kaikki.org / wiktextract).
"""
import argparse
import gzip
import json
import os
import re
import sqlite3
import sys
import time
import unicodedata
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("ARK_DATA_DIR", ROOT / "data"))
RAW = DATA / "dictionary-raw"
OUT = DATA / "dictionary.sqlite"
URL = os.environ.get("ARK_DICT_URL", "https://kaikki.org/dictionary/English/kaikki.org-dictionary-English.jsonl.gz")
LANGS = ("es", "fr", "pt", "de", "zh", "ar", "hi", "ru", "vi")
MAX_SENSES, MAX_TR = 8, 6

SCHEMA = """
CREATE TABLE entries (id INTEGER PRIMARY KEY, word TEXT, word_lc TEXT, pos TEXT, ipa TEXT,
                      etym TEXT, senses TEXT, syn TEXT, tr TEXT, rank INTEGER);
CREATE TABLE forms (form_lc TEXT, lemma_lc TEXT, how TEXT);
CREATE TABLE trans (lang TEXT, key TEXT, entry INTEGER);
CREATE VIRTUAL TABLE meaning USING fts5(entry UNINDEXED, word, gloss, tokenize='porter unicode61');
CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT);
"""


def fold(s):
    """Lower-case and strip accents/diacritics used only as reading aids (Russian stress, Arabic vowels)."""
    s = unicodedata.normalize("NFD", s.lower())
    keep = {"\u0303", "\u0308", "\u0327", "\u0306"}  # keep ñ ü ç й: they change the word
    s = "".join(ch for ch in s if not (("\u0300" <= ch <= "\u036f" and ch not in keep)  # Latin/Cyrillic accents
                                      or "\u064b" <= ch <= "\u065f" or ch == "\u0670"))  # Arabic short-vowel marks
    return unicodedata.normalize("NFC", s).strip()


def trans_lang(t):
    code = t.get("lang_code") or t.get("code")
    if t.get("lang") == "Chinese Mandarin" or code == "cmn":
        return "zh"
    if t.get("lang") == "Chinese":  # other Chinese varieties (Cantonese, Min, Dungan...) are skipped
        return None
    return code if code in LANGS else None


def clean(text, n):
    text = re.sub(r"\s+", " ", text or "").strip()
    return text if len(text) <= n else text[:n - 1].rsplit(" ", 1)[0] + "…"


def convert(e):
    """One kaikki entry -> (entry row or None, [form rows])."""
    word = e.get("word") or ""
    if not word or e.get("lang_code") not in (None, "en"):
        return None, []
    pos = e.get("pos") or ""
    forms, senses = [], []
    for s in e.get("senses") or []:
        target = (s.get("form_of") or s.get("alt_of") or [{}])[0].get("word")
        if target and (s.get("form_of") or s.get("alt_of")):
            forms.append((fold(word), fold(target), "form" if s.get("form_of") else "alt"))
            if not s.get("glosses") or "form-of" in (s.get("tags") or []) or "alt-of" in (s.get("tags") or []):
                continue
        gl = (s.get("glosses") or s.get("raw_glosses") or [""])
        gloss = clean("; ".join(gl[-1:]) if gl else "", 320)
        if not gloss:
            continue
        ex = next((clean(x.get("text"), 220) for x in s.get("examples") or [] if x.get("text") and x.get("type") != "quotation"), "")
        tags = [t for t in s.get("tags") or [] if t in ("informal", "slang", "archaic", "obsolete", "rare", "formal",
                                                         "US", "UK", "vulgar", "offensive", "dialectal", "figuratively", "medicine")]
        senses.append({"g": gloss, "x": ex, "t": tags})
    for f in e.get("forms") or []:  # inflections listed on the lemma ("pies", "running")
        tags = f.get("tags") or []
        form = f.get("form") or ""
        if form and form != word and " " not in form and not {"table-tags", "inflection-template", "romanization"} & set(tags):
            forms.append((fold(form), fold(word), "form"))
    if not senses:
        return None, forms
    ipa = next((s["ipa"] for s in e.get("sounds") or [] if s.get("ipa")), "")
    syn = []
    for s in (e.get("synonyms") or []) + [x for se in e.get("senses") or [] for x in se.get("synonyms") or []]:
        w = s.get("word")
        if w and w not in syn and w != word and not (word.islower() and w[:1].isupper() and " " in w):  # skip Latin species names
            syn.append(w)
    tr = {}
    # translations sit at the top of the entry in some extracts and under each sense in others
    sense_tr = [dict(t, sense=t.get("sense") or (se.get("glosses") or [""])[0])
                for se in e.get("senses") or [] for t in se.get("translations") or []]
    every = (e.get("translations") or []) + sense_tr
    # the main meaning has by far the biggest translation table, so list its words first
    table = {}
    for t in every:
        table[t.get("sense") or ""] = table.get(t.get("sense") or "", 0) + 1
    every.sort(key=lambda t: -table[t.get("sense") or ""])
    for t in every:
        lang, w = trans_lang(t), (t.get("word") or "").strip()
        if not lang or not w or w in ("please add this translation if you can",):
            continue
        lst = tr.setdefault(lang, [])
        if len(lst) < MAX_TR and all(x["w"] != w for x in lst):
            lst.append({"w": w, "r": t.get("roman") or "", "s": clean(t.get("sense") or "", 60)})
    rank = len(senses) * 2 + len(tr) * 3 + (5 if e.get("wikipedia") else 0)
    row = dict(word=word, word_lc=fold(word), pos=pos, ipa=ipa, etym=clean(e.get("etymology_text") or "", 400),
               senses=senses[:MAX_SENSES], syn=syn[:10], tr=tr, rank=rank)
    return row, forms


def iter_jsonl(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as f:
        for line in f:
            try:
                yield json.loads(line)
            except ValueError:
                continue


def build(src, out=None):
    out = Path(out or OUT)
    tmp = out.with_suffix(".building")
    tmp.unlink(missing_ok=True)
    db = sqlite3.connect(tmp)
    db.executescript(SCHEMA)
    n = nf = 0
    t0 = time.time()
    for e in iter_jsonl(src):
        row, forms = convert(e)
        if forms:
            db.executemany("INSERT INTO forms VALUES (?,?,?)", forms)
            nf += len(forms)
        if not row:
            continue
        cur = db.execute("INSERT INTO entries (word, word_lc, pos, ipa, etym, senses, syn, tr, rank) VALUES (?,?,?,?,?,?,?,?,?)",
                         (row["word"], row["word_lc"], row["pos"], row["ipa"], row["etym"],
                          json.dumps(row["senses"], ensure_ascii=False), json.dumps(row["syn"], ensure_ascii=False),
                          json.dumps(row["tr"], ensure_ascii=False), row["rank"]))
        eid = cur.lastrowid
        keys = {(lang, fold(re.sub(r"\s*/\s*.*$", "", t["w"]) if lang == "zh" else t["w"])) for lang, lst in row["tr"].items() for t in lst}
        for lang, lst in row["tr"].items():  # Chinese entries look like "詞典 /词典": index both scripts
            if lang == "zh":
                for t in lst:
                    for part in t["w"].split("/"):
                        keys.add(("zh", fold(part)))
        db.executemany("INSERT INTO trans VALUES (?,?,?)", [(l, k, eid) for l, k in keys if k])
        db.execute("INSERT INTO meaning (entry, word, gloss) VALUES (?,?,?)", (eid, row["word"], " ".join(s["g"] for s in row["senses"])))
        n += 1
        if n % 100000 == 0:
            db.commit()
            print(f"  {n:,} entries, {nf:,} word forms ({time.time() - t0:.0f} s)", flush=True)
    print("Indexing…", flush=True)
    db.executescript("""
        CREATE INDEX e_word ON entries(word_lc);
        CREATE INDEX f_form ON forms(form_lc);
        CREATE INDEX t_key ON trans(key, lang);
        INSERT INTO meaning(meaning) VALUES('optimize');
    """)
    db.execute("INSERT INTO meta VALUES ('built', ?)", (time.strftime("%Y-%m-%d"),))
    db.execute("INSERT INTO meta VALUES ('entries', ?)", (str(n),))
    db.execute("INSERT INTO meta VALUES ('source', ?)", ("English Wiktionary via kaikki.org (CC BY-SA 4.0)",))
    db.commit()
    db.execute("VACUUM")
    db.close()
    tmp.replace(out)
    print(f"Dictionary: {n:,} entries, {nf:,} word forms → {out} ({out.stat().st_size / 1e6:.0f} MB)")
    return n


def download(url=URL, dest=None):
    """Resumable download; returns the local path."""
    dest = Path(dest or RAW / url.rsplit("/", 1)[-1])
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "Ark-offline-library"})
    with urllib.request.urlopen(urllib.request.Request(url, method="HEAD", headers=req.headers), timeout=60) as r:
        total = int(r.headers.get("Content-Length") or 0)
    if dest.exists() and (not total or dest.stat().st_size == total):
        return dest
    have = part.stat().st_size if part.exists() else 0
    if have and have < total:
        req.add_header("Range", f"bytes={have}-")
    print(f"Downloading {url} ({total / 1e6:.0f} MB)…", flush=True)
    with urllib.request.urlopen(req, timeout=120) as r, open(part, "ab" if have and r.status == 206 else "wb") as f:
        done, last = (have if r.status == 206 else 0), time.time()
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
            done += len(chunk)
            if time.time() - last > 15:
                last = time.time()
                print(f"  {done / 1e6:.0f} / {total / 1e6:.0f} MB", flush=True)
    if total and part.stat().st_size != total:
        raise SystemExit("Download incomplete; run again to resume.")
    part.replace(dest)
    return dest


def update(args):
    path = download()
    build(path)
    if getattr(args, "clean", False):
        path.unlink(missing_ok=True)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["update", "build"])
    p.add_argument("--src", help="kaikki JSONL (.gz) file to build from")
    p.add_argument("--out", help="output database (default data/dictionary.sqlite)")
    p.add_argument("--clean", action="store_true", help="delete the download after building")
    a = p.parse_args(argv)
    if a.command == "update":
        return update(a)
    src = Path(a.src) if a.src else RAW / URL.rsplit("/", 1)[-1]
    if not src.exists():
        raise SystemExit(f"{src} not found — run: python3 scripts/dictionary.py update")
    build(src, a.out)


if __name__ == "__main__":
    main()
