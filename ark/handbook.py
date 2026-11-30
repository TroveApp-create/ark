"""The Ark Handbook: our own Markdown guides, indexed with SQLite FTS5.

Each guide is split into sections at `##` headings so search returns the exact
part that answers a question rather than a whole document.
"""
import re
import sqlite3
import threading
from pathlib import Path

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS docs (
    slug TEXT, lang TEXT, title TEXT, category TEXT, summary TEXT, body TEXT,
    PRIMARY KEY (slug, lang)
);
CREATE VIRTUAL TABLE IF NOT EXISTS sections USING fts5(
    slug UNINDEXED, anchor UNINDEXED, category UNINDEXED, lang UNINDEXED,
    title, heading, body,
    tokenize = 'porter unicode61'
);
"""


def _slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def parse_guide(path: Path, content_dir: Path, lang="en"):
    """Return (doc, sections) for one Markdown file."""
    text = path.read_text(encoding="utf-8")
    rel = path.relative_to(content_dir).with_suffix("")
    slug = rel.as_posix()
    category = rel.parts[0] if len(rel.parts) > 1 else "general"
    if category == "emergency":  # hand-written cards: emergency/<lang>.md
        lang = rel.name
    m = re.search(r"^# (.+)$", text, re.M)
    title = m.group(1).strip() if m else rel.name.replace("-", " ").title()

    sections, heading, buf = [], "Overview", []
    for line in text.splitlines():
        if line.startswith("# ") or line.startswith("![") or line[:2] in ("? ", "+ ", "= ") or line == ":::quiz":
            continue
        if line.startswith(("## ", "### ")):  # sub-headings get their own search entry too
            if "".join(buf).strip():
                sections.append((heading, "\n".join(buf).strip()))
            heading, buf = line.lstrip("#").strip(), []
        else:
            buf.append(line)
    if "".join(buf).strip():
        sections.append((heading, "\n".join(buf).strip()))

    summary = ""
    if sections and sections[0][0] == "Overview":
        summary = sections[0][1].split("\n\n")[0][:300]
    doc = dict(slug=slug, lang=lang, title=title, category=category, summary=summary, body=text)
    return doc, [
        dict(slug=slug, anchor=_slugify(h), category=category, lang=lang, title=title, heading=h, body=b)
        for h, b in sections
    ]


def translation_dirs(translations_dir=None):
    base = Path(translations_dir or config.DATA_DIR / "translations")
    return [d for d in sorted(base.iterdir()) if d.is_dir()] if base.exists() else []


def build_index(content_dir=None, index_path=None, translations_dir=None):
    content_dir = Path(content_dir or config.CONTENT_DIR)
    index_path = Path(index_path or config.INDEX_PATH)
    index_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = index_path.with_suffix(".building")
    tmp.unlink(missing_ok=True)
    db = sqlite3.connect(tmp)
    db.executescript(SCHEMA)
    n_docs = n_sec = 0
    sources = [(p, content_dir, "en") for p in sorted(content_dir.rglob("*.md"))]
    for tdir in translation_dirs(translations_dir):  # machine translations: <lang>/<category>/<guide>.md
        sources += [(p, tdir, tdir.name) for p in sorted(tdir.rglob("*.md"))]
    for path, base, lang in sources:
        doc, secs = parse_guide(path, base, lang)
        db.execute("INSERT OR REPLACE INTO docs VALUES (:slug,:lang,:title,:category,:summary,:body)", doc)
        db.executemany(
            "INSERT INTO sections VALUES (:slug,:anchor,:category,:lang,:title,:heading,:body)", secs
        )
        n_docs += 1
        n_sec += len(secs)
    db.execute("INSERT INTO sections(sections) VALUES('optimize')")
    db.commit()
    db.close()
    tmp.replace(index_path)  # atomic swap: a running server never sees a half-built index
    return n_docs, n_sec


_FTS_TOKEN = re.compile(r"[\w']+", re.UNICODE)
_STOP = set("a an and are as at be by can do does for from how i in is it me my of on or "
            "should the to what when where which who why will with you your".split())


def query_terms(q: str):
    terms = [t.lower() for t in _FTS_TOKEN.findall(q)]
    return [t for t in terms if t not in _STOP] or terms


def to_fts_query(q: str) -> str:
    """Turn free text into a forgiving FTS5 query (OR of terms, prefix match)."""
    return " OR ".join(f'"{t}"*' for t in query_terms(q)[:12])


def _stem(w):
    for suf in ("ing", "ed", "es", "s"):
        if len(w) > len(suf) + 2 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def rerank(rows, q):
    """BM25 finds candidates; prefer sections whose heading names the topic,
    and text that contains the words together as a phrase."""
    terms = [_stem(t) for t in query_terms(q)]
    phrase = " ".join(query_terms(q))

    def score(r):
        heading = {_stem(w) for w in _FTS_TOKEN.findall(r["heading"].lower())}
        title = {_stem(w) for w in _FTS_TOKEN.findall(r["title"].lower())}
        body = r["body"].lower()
        bonus = 3.0 * sum(t in heading for t in terms) + 1.0 * sum(t in title for t in terms)
        if len(terms) > 1 and phrase in body:
            bonus += 3.0
        return r["score"] - bonus  # bm25 scores are negative: lower is better

    return sorted(rows, key=score)


class Handbook:
    def __init__(self, index_path=None):
        self.index_path = Path(index_path or config.INDEX_PATH)
        self._local = threading.local()

    def _db(self):
        db = getattr(self._local, "db", None)
        if db is None:
            db = sqlite3.connect(f"file:{self.index_path}?mode=ro", uri=True, check_same_thread=False)
            db.row_factory = sqlite3.Row
            self._local.db = db
        return db

    def search(self, q, limit=8, lang="en"):
        fq = to_fts_query(q)
        if not fq:
            return []
        rows = self._db().execute(
            """SELECT slug, anchor, category, lang, title, heading, body,
                      snippet(sections, 6, '<mark>', '</mark>', ' … ', 40) AS snip,
                      bm25(sections, 0, 0, 0, 0, 6.0, 4.0, 1.0) AS score
               FROM sections WHERE sections MATCH ? AND lang IN (?, 'en') ORDER BY score LIMIT 40""",
            (fq, lang),
        ).fetchall()
        rows = rerank(rows, q)
        if lang != "en":  # same section in both languages: keep the user's language
            have = {r["slug"] for r in rows if r["lang"] == lang}
            rows = sorted((r for r in rows if r["lang"] == lang or r["slug"] not in have),
                          key=lambda r: r["lang"] != lang)
        rows = rows[:limit]
        return [
            dict(
                source="handbook",
                source_title="Ark Handbook",
                lang=r["lang"],
                title=f"{r['title']} › {r['heading']}",
                url=f"/guide/{r['slug']}#{r['anchor']}",
                snippet=r["snip"],
                text=r["body"],
                category=r["category"],
            )
            for r in rows
        ]

    def list_guides(self, lang="en"):
        """One entry per guide, titled in the user's language when translated."""
        rows = self._db().execute(
            """SELECT slug, title, category, summary, lang FROM docs
               WHERE category != 'emergency' AND (lang = ? OR (lang = 'en' AND slug NOT IN
                     (SELECT slug FROM docs WHERE lang = ?)))
               ORDER BY category, slug""", (lang, lang)).fetchall()
        return [dict(r) for r in rows]

    def get_guide(self, slug, lang="en"):
        db = self._db()
        r = db.execute("SELECT * FROM docs WHERE slug = ? AND lang = ?", (slug, lang)).fetchone()
        if r is None:
            r = db.execute("SELECT * FROM docs WHERE slug = ? ORDER BY lang != 'en'", (slug,)).fetchone()
        if r is None:
            return None
        d = dict(r)
        d["machine_translated"] = d["lang"] != "en" and d["category"] != "emergency"
        d["requested_lang"] = lang
        return d
