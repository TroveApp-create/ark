"""Search and read Kiwix ZIM archives (Wikipedia, WikiHow, iFixit, ...).

ZIM files ship with their own Xapian full-text index, so searching even all of
Wikipedia is fast without building anything ourselves. Each archive is
searched in parallel under a hard time budget.
"""
import html
import json
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, wait
from pathlib import Path

from . import config

try:
    from libzim.reader import Archive
    from libzim.search import Query, Searcher
    from libzim.suggestion import SuggestionSearcher
    HAVE_LIBZIM = True
    LIBZIM_ERROR = ""
except ImportError as e:  # the server still runs with just the Handbook
    HAVE_LIBZIM = False
    LIBZIM_ERROR = str(e)

# Optional per-book display settings: data/zim/books.json
#   {"wikihow_en_maxi": {"title": "WikiHow", "priority": 10, "section": "survival"}}
_TAG = re.compile(r"<(script|style)[^>]*>.*?</\1>|<[^>]+>", re.S | re.I)
_WS = re.compile(r"\s+")


def html_to_text(raw: str, limit=200_000) -> str:
    return _WS.sub(" ", html.unescape(_TAG.sub(" ", raw[:limit]))).strip()


def make_snippet(text, query, width=260):
    words = [w for w in re.findall(r"\w+", query.lower()) if len(w) > 2]
    low = text.lower()
    pos = min((p for p in (low.find(w) for w in words) if p >= 0), default=0)
    start = max(0, pos - width // 3)
    chunk = text[start:start + width]
    out = html.escape(chunk)
    for w in sorted(set(words), key=len, reverse=True):
        out = re.sub(rf"(?i)\b({re.escape(w)}\w*)", r"<mark>\1</mark>", out)
    return ("… " if start else "") + out + (" …" if start + width < len(text) else "")


def _results(search, limit):
    """libzim >= 4 uses get_results; 3.x used getResults."""
    fn = getattr(search, "get_results", None) or getattr(search, "getResults")
    return list(fn(0, limit))


def _highlight_index_snippet(snip):
    out = html.escape(html_to_text(snip.replace("<b>", "\x01").replace("</b>", "\x02")))
    return out.replace("\x01", "<mark>").replace("\x02", "</mark>")


class Book:
    """One ZIM archive. Opened on first use and closed again after it sits idle.

    The archive on disk is always compressed; libzim unpacks only the small
    cluster holding the requested article, so nothing is ever extracted in bulk.
    """

    def __init__(self, path: Path, meta: dict):
        self.path = path
        self.name = path.stem
        self.priority = int(meta.get("priority", 50))
        self.section = meta.get("section", "library")
        self._lock = threading.Lock()
        self._archive = None
        self._searchers = {}   # thread id -> searcher; dropped on close so memory is freed
        self.last_used = 0.0
        self.archive  # raises now if the file is corrupt or a partial download
        # Read titles once, then close: listing the library must not keep files open.
        self.title = meta.get("title") or self._metadata("Title") or self.name
        self.description = meta.get("description") or self._metadata("Description") or ""
        self.close()

    @property
    def archive(self):
        with self._lock:
            if self._archive is None:
                self._archive = Archive(str(self.path))
            self.last_used = time.monotonic()
            return self._archive

    @property
    def is_open(self):
        return self._archive is not None

    def close(self):
        with self._lock:
            self._archive = None
            self._searchers = {}

    def _metadata(self, key):
        try:
            return bytes(self.archive.get_metadata(key)).decode("utf-8", "replace")
        except Exception:
            return ""

    def _searcher(self):
        archive = self.archive  # (re)opens if it was closed while idle
        tid = threading.get_ident()
        s = self._searchers.get(tid)
        if s is None:
            if archive.has_fulltext_index:
                s = ("full", Searcher(archive))
            else:
                s = ("title", SuggestionSearcher(archive))
            self._searchers[tid] = s
        return s

    def search(self, q, limit, deadline):
        kind, searcher = self._searcher()
        if kind == "full":
            hits = _results(searcher.search(Query().set_query(q)), limit)
        else:
            hits = _results(searcher.suggest(q), limit)
        results = []
        for hit in hits:
            # libzim >= 4 gives SearchResult(path, title, snippet); older versions a path string
            path = getattr(hit, "path", hit)
            title = getattr(hit, "title", None)
            snippet = getattr(hit, "snippet", None)
            try:
                if snippet is not None:
                    snippet = _highlight_index_snippet(snippet)
                elif time.monotonic() < deadline:  # older libzim: build our own snippet
                    snippet = make_snippet(self.text(path), q)
                if not title:
                    title = self.archive.get_entry_by_path(path).title or path
            except Exception:
                continue
            results.append(dict(
                source=self.name,
                source_title=self.title,
                title=title,
                path=path,
                url=f"/zim/{self.name}/{path}",
                snippet=snippet or "",
                priority=self.priority,
            ))
        return results

    def text(self, path, limit=200_000):
        """Plain text of one article (unpacks only the cluster that holds it)."""
        entry = self.archive.get_entry_by_path(path)
        if entry.is_redirect:
            entry = entry.get_redirect_entry()
        item = entry.get_item()
        if not item.mimetype.startswith("text/html"):
            return ""
        return html_to_text(bytes(item.content).decode("utf-8", "replace"), limit)

    def get(self, path):
        """Return (bytes, mimetype) or a redirect path, or None."""
        if not path:
            entry = self.archive.main_entry
            if entry.is_redirect:
                entry = entry.get_redirect_entry()
            return ("redirect", entry.path)
        try:
            entry = self.archive.get_entry_by_path(path)
        except KeyError:
            return None
        if entry.is_redirect:
            return ("redirect", entry.get_redirect_entry().path)
        item = entry.get_item()
        return ("item", bytes(item.content), item.mimetype)


class Library:
    def __init__(self, zim_dir=None):
        self.zim_dir = Path(zim_dir or config.ZIM_DIR)
        self.books = {}
        self.errors = {}
        self.pool = ThreadPoolExecutor(max_workers=8, thread_name_prefix="zim")
        self.zim_dir.mkdir(parents=True, exist_ok=True)
        self.load()
        threading.Thread(target=self._reaper, daemon=True, name="zim-reaper").start()

    def _reaper(self):
        """Close archives nobody has touched for IDLE_CLOSE_S seconds."""
        while True:
            time.sleep(30)
            try:
                self.load()  # pick up finished downloads (they arrive as *.part, renamed when done)
                for stem, b in list(self.books.items()):
                    if not b.path.exists():  # replaced by a newer version
                        self.forget(stem)
            except Exception:
                pass
            cutoff = time.monotonic() - config.IDLE_CLOSE_S
            for b in self.books.values():
                if b.is_open and b.last_used < cutoff:
                    b.close()

    def load(self):
        """Open any ZIM files not loaded yet. Called at start and every 30 s, so
        newly downloaded books appear without restarting Ark."""
        if not HAVE_LIBZIM:
            self.errors["libzim"] = "Library support unavailable: " + LIBZIM_ERROR
            return
        if not self.zim_dir.exists():
            return
        meta_file = self.zim_dir / "books.json"
        meta = json.loads(meta_file.read_text()) if meta_file.exists() else {}
        for path in sorted(self.zim_dir.glob("*.zim")):
            if path.stem in self.books or path.name in self.errors:
                continue
            # downloads are named like wikihow_en_maxi_2025-01.zim; match on the prefix
            m = next((v for k, v in meta.items() if path.stem.startswith(k)), {})
            try:
                self.books[path.stem] = Book(path, m)
            except Exception as e:  # a corrupt/partial download must not take the server down
                self.errors[path.name] = str(e)

    def forget(self, stem):
        book = self.books.pop(stem, None)
        if book:
            book.close()

    def list(self):
        return sorted(
            (dict(name=b.name, title=b.title, description=b.description,
                  section=b.section, priority=b.priority, open=b.is_open,
                  url=f"/zim/{b.name}/")
             for b in self.books.values()),
            key=lambda d: (d["priority"], d["title"]),
        )

    def search(self, q, budget_s=None, limit=None):
        """Search every book in parallel; return whatever finished within budget."""
        budget_s = config.SEARCH_BUDGET_S if budget_s is None else budget_s
        limit = limit or config.RESULTS_PER_SOURCE
        start = time.monotonic()
        snippet_deadline = start + budget_s * 0.7
        futures = {self.pool.submit(b.search, q, limit, snippet_deadline): b
                   for b in self.books.values()}
        done, pending = wait(futures, timeout=budget_s)
        results, timed_out = [], [futures[f].name for f in pending]
        for f in done:
            try:
                results.extend(f.result())
            except Exception:
                pass
        results.sort(key=lambda r: r["priority"])
        return results, timed_out

    def text(self, source, path, limit=4000):
        book = self.books.get(source)
        try:
            return book.text(path)[:limit] if book else ""
        except Exception:
            return ""
