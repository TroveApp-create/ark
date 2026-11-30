#!/usr/bin/env python3
"""Translate the Handbook into other languages, offline, with Argos Translate.

    pip install argostranslate                     # once (uses ~1 GB including models)
    python3 scripts/translate.py es fr ar          # translate guides into these languages
    python3 scripts/translate.py all               # every language Ark's interface supports

Translations go to data/translations/<lang>/<guide>.md and appear in Ark
automatically, marked as machine-translated with a link to the English original.
Only changed paragraphs are re-translated (cached), so re-running is fast. The
hand-written emergency cards (content/emergency/) are never machine-translated.
Ark's updater runs this when ARK_LANGUAGES is set and there's internet for the
first model download.
"""
import hashlib
import os
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
DATA = Path(os.environ.get("ARK_DATA_DIR", ROOT / "data"))
OUT = DATA / "translations"
ALL = ["es", "fr", "pt", "de", "zh", "ar", "hi", "ru", "vi"]


class Translator:
    def __init__(self, lang):
        self.lang = lang
        if os.environ.get("ARK_TRANSLATOR") == "mock":   # for tests
            self.fn = lambda t: f"[{lang}] {t}"
            return
        import argostranslate.package
        import argostranslate.translate
        installed = {(p.from_code, p.to_code) for p in argostranslate.package.get_installed_packages()}
        if ("en", lang) not in installed:
            print(f"  downloading the English→{lang} model…")
            argostranslate.package.update_package_index()
            pkg = next(p for p in argostranslate.package.get_available_packages()
                       if p.from_code == "en" and p.to_code == lang)
            argostranslate.package.install_from_path(pkg.download())
        self.fn = argostranslate.translate.get_translation_from_codes("en", lang).translate


class Cache:
    def __init__(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS t (lang TEXT, h TEXT, out TEXT, PRIMARY KEY (lang, h))")

    def get(self, lang, text, translate):
        h = hashlib.sha1(text.encode()).hexdigest()
        row = self.db.execute("SELECT out FROM t WHERE lang=? AND h=?", (lang, h)).fetchone()
        if row:
            return row[0]
        out = translate(text)
        self.db.execute("INSERT OR REPLACE INTO t VALUES (?,?,?)", (lang, h, out))
        return out


LIST = re.compile(r"^(\s*(?:[-*]|\d+\.)\s+)(.*)$")
HEAD = re.compile(r"^(#{1,4}\s+)(.*)$")
IMG = re.compile(r"^!\[([^\]]*)\](\([^)]*\))\s*$")


def translate_markdown(md, tr):
    """Translate the words, keep the Markdown structure (headings, lists, tables, images, code)."""
    out, para, in_code = [], [], False

    def flush():
        if para:
            out.append(tr(" ".join(para)))
            para.clear()

    for line in md.split("\n"):
        if line.startswith("```"):
            flush()
            in_code = not in_code
            out.append(line)
            continue
        if in_code or not line.strip() or line.startswith(":::") or re.match(r"^\s*\|?[\s|:-]+\|?\s*$", line) or re.match(r"^---+$", line):
            flush()
            out.append(line)
            continue
        if line.lstrip().startswith("|"):
            flush()
            cells = line.strip().strip("|").split("|")
            out.append("| " + " | ".join(tr(c.strip()) if re.search(r"[A-Za-z]", c) else c.strip() for c in cells) + " |")
            continue
        m = IMG.match(line)
        if m:
            flush()
            out.append(f"![{tr(m.group(1))}]{m.group(2)}")
            continue
        quote = ""
        if line.startswith(">"):
            flush()
            quote, line = "> ", line.lstrip("> ")
            if not line.strip():
                out.append(">")
                continue
        for rx in (HEAD, LIST):
            m = rx.match(line)
            if m:
                flush()
                out.append(quote + m.group(1) + tr(m.group(2)))
                break
        else:
            if quote:
                out.append(quote + tr(line))
            else:
                para.append(line.strip())
    flush()
    return "\n".join(out)


def guides():
    for p in sorted(CONTENT.rglob("*.md")):
        rel = p.relative_to(CONTENT)
        if rel.parts[0] == "emergency":
            continue
        yield p, rel


def run(langs):
    cache = Cache(OUT / "cache.sqlite")
    for lang in langs:
        print(f"== {lang}")
        try:
            t = Translator(lang)
        except Exception as e:
            print(f"  can't translate into {lang}: {e}")
            continue
        n = 0
        for src, rel in guides():
            dest = OUT / lang / rel
            if dest.exists() and dest.stat().st_mtime >= src.stat().st_mtime:
                continue
            body = translate_markdown(src.read_text(encoding="utf-8"), lambda s: cache.get(lang, s, t.fn) if s else s)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(body, encoding="utf-8")
            cache.db.commit()
            n += 1
            print(f"  {rel}")
        print(f"  {n} guide(s) translated into {lang}")


if __name__ == "__main__":
    args = sys.argv[1:] or sys.exit(__doc__)
    run(ALL if args == ["all"] else args)
