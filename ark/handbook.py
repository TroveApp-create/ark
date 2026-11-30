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
    slug TEXT PRIMARY KEY, title TEXT, category TEXT, summary TEXT, body TEXT
);
CREATE VIRTUAL TABLE IF NOT EXISTS sections USING fts5(
    slug UNINDEXED, anchor UNINDEXED, category UNINDEXED,
    title, heading, body,
    tokenize = 'porter unicode61'
);
"""


def _slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def parse_guide(path: Path, content_dir: Path):
    """Return (doc, sections) for one Markdown file."""
    text = path.read_text(encoding="utf-8")
    rel = path.relative_to(content_dir).with_suffix("")
    slug = rel.as_posix()
    category = rel.parts[0] if len(rel.parts) > 1 else "general"
    m = re.search(r"^# (.+)$", text, re.M)
    title = m.group(1).strip() if m else rel.name.replace("-", " ").title()

    sections, heading, buf = [], "Overview", []
    for line in text.splitlines():
        if line.startswith("# "):
            continue
        if line.startswith("## "):
            if "".join(buf).strip():
                sections.append((heading, "\n".join(buf).strip()))
            heading, buf = line[3:].strip(), []
        else:
            buf.append(line)
    if "".join(buf).strip():
        sections.append((heading, "\n".join(buf).strip()))

    summary = ""
    if sections and sections[0][0] == "Overview":
        summary = sections[0][1].split("\n\n")[0][:300]
    doc = dict(slug=slug, title=title, category=category, summary=summary, body=text)
    return doc, [
        dict(slug=slug, anchor=_slugify(h), category=category, title=title, heading=h, body=b)
        for h, b in sections
    ]


def build_index(content_dir=None, index_path=None):
    content_dir = Path(content_dir or config.CONTENT_DIR)
    index_path = Path(index_path or config.INDEX_PATH)
    index_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = index_path.with_suffix(".building")
    tmp.unlink(missing_ok=True)
    db = sqlite3.connect(tmp)
    db.executescript(SCHEMA)
    n_docs = n_sec = 0
    for path in sorted(content_dir.rglob("*.md")):
        doc, secs = parse_guide(path, content_dir)
        db.execute("INSERT INTO docs VALUES (:slug,:title,:category,:summary,:body)", doc)
        db.executemany(
            "INSERT INTO sections VALUES (:slug,:anchor,:category,:title,:heading,:body)", secs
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


def to_fts_query(q: str) -> str:
    """Turn free text into a forgiving FTS5 query (OR of terms, prefix match)."""
    terms = [t.lower() for t in _FTS_TOKEN.findall(q)]
    keep = [t for t in terms if t not in _STOP] or terms
    return " OR ".join(f'"{t}"*' for t in keep[:12])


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

    def search(self, q, limit=8):
        fq = to_fts_query(q)
        if not fq:
            return []
        rows = self._db().execute(
            """SELECT slug, anchor, category, title, heading, body,
                      snippet(sections, 5, '<mark>', '</mark>', ' … ', 40) AS snip,
                      bm25(sections, 0, 0, 0, 6.0, 4.0, 1.0) AS score
               FROM sections WHERE sections MATCH ? ORDER BY score LIMIT ?""",
            (fq, limit),
        ).fetchall()
        return [
            dict(
                source="handbook",
                source_title="Ark Handbook",
                title=f"{r['title']} › {r['heading']}",
                url=f"/guide/{r['slug']}#{r['anchor']}",
                snippet=r["snip"],
                text=r["body"],
                category=r["category"],
            )
            for r in rows
        ]

    def list_guides(self):
        rows = self._db().execute(
            "SELECT slug, title, category, summary FROM docs ORDER BY category, slug"
        ).fetchall()
        return [dict(r) for r in rows]

    def get_guide(self, slug):
        r = self._db().execute("SELECT * FROM docs WHERE slug = ?", (slug,)).fetchone()
        return dict(r) if r else None
