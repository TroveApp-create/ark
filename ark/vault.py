"""The Vault: books and software kept on the Pi, with checksums.

Layout (built by scripts/vault.py):
    data/vault/manifest.json
    data/vault/books/<id>/book.zip       Gutenberg HTML + pictures, read in place
    data/vault/books/<id>/book.epub      for e-readers and phones
    data/vault/software/<id>/<file>      installers, disk images, apps, maps
    data/vault/archive/<id>/<file>       anything pulled from archive.org

Books stay zipped on disk; a page is read straight out of the zip when
someone opens it, so nothing is ever extracted.
"""
import json
import mimetypes
import posixpath
import re
import threading
import zipfile
from pathlib import Path

from . import config

SHELVES = [
    ("early", "Picture books & early readers", "Ages 3–7"),
    ("kids", "Chapter books", "Ages 8–12"),
    ("teens", "Adventure & classics", "Ages 12+"),
    ("adults", "Great novels", "Adults"),
    ("nonfiction", "History, ideas & know-how", "Teens & adults"),
    ("manuals", "Field manuals & handbooks", "Everyone"),
]


class Vault:
    def __init__(self, root=None):
        self.root = Path(root or config.DATA_DIR / "vault")
        self._mtime = None
        self._items = []
        self._zips = {}
        self._lock = threading.Lock()

    @property
    def items(self):
        """Manifest entries; reloaded automatically when vault.py updates it."""
        path = self.root / "manifest.json"
        try:
            mtime = path.stat().st_mtime
        except OSError:
            return []
        if mtime != self._mtime:
            with self._lock:
                data = json.loads(path.read_text())
                self._items = data.get("items", [])
                self._mtime = mtime
                self._zips = {}
        return self._items

    def summary(self, catalog=None):
        out = []
        for it in self.items:
            files = [dict(name=f["name"], size=f["size"], sha256=f["sha256"],
                          status=f.get("status", "unchecked"),
                          url=f"/vault/file/{it['kind']}/{it['id']}/{f['name']}")
                     for f in it.get("files", [])]
            entry = {k: it.get(k) for k in ("id", "kind", "title", "author", "shelf", "category",
                                             "platform", "notes", "source", "checked_at")}
            entry["files"] = files
            if it["kind"] == "books" and any(f["name"] == "book.zip" for f in files):
                entry["read_url"] = f"/vault/read/{it['id']}/"
            out.append(entry)
        # list what can still be downloaded, so the pages are never empty
        if catalog:
            have = {(i["kind"], i["id"]) for i in self.items}
            for s in catalog.SOFTWARE:
                if ("software", s["id"]) not in have:
                    out.append(dict(id=s["id"], kind="software", title=s["title"], category=s["category"],
                                    platform=s["platform"], notes=s.get("notes", ""), files=[],
                                    missing=True, essential=bool(s.get("essential")), mb=s.get("mb", 0)))
            for b in catalog.BOOKS:
                if ("books", f"pg{b['pg']}") not in have:
                    out.append(dict(id=f"pg{b['pg']}", kind="books", title=b["title"], author=b["author"],
                                    shelf=b["shelf"], notes=b.get("notes", ""), files=[], missing=True))
        return {"items": out, "shelves": [dict(id=a, name=b, ages=c) for a, b, c in SHELVES]}

    def search(self, q, limit=6):
        words = [w for w in re.findall(r"\w+", q.lower()) if len(w) > 2]
        if not words:
            return []
        scored = []
        for it in self.items:
            hay = " ".join(str(it.get(k) or "") for k in ("title", "author", "category", "notes", "shelf")).lower()
            score = sum(2 if w in (it.get("title") or "").lower() else 1 for w in words if w in hay)
            if score:
                scored.append((score, it))
        scored.sort(key=lambda s: -s[0])
        results = []
        for _, it in scored[:limit]:
            url = (f"/vault/read/{it['id']}/" if it["kind"] == "books"
                   else "/software#" + it["id"])
            by = f" — {it['author']}" if it.get("author") else ""
            results.append(dict(source="vault", source_title="Books & Software Vault",
                                title=it["title"] + by, url=url,
                                snippet=it.get("notes") or it.get("category") or "", text=""))
        return results

    # ---- files -----------------------------------------------------------
    def file_path(self, kind, item_id, name):
        """Resolve a manifest file to disk, refusing anything not listed."""
        for it in self.items:
            if it["kind"] == kind and it["id"] == item_id:
                if any(f["name"] == name for f in it.get("files", [])):
                    p = (self.root / kind / item_id / name).resolve()
                    if str(p).startswith(str(self.root.resolve())) and p.is_file():
                        return p
        return None

    def _zip(self, book_id):
        z = self._zips.get(book_id)
        if z is None:
            p = self.file_path("books", book_id, "book.zip")
            if not p:
                return None
            z = self._zips[book_id] = zipfile.ZipFile(p)
        return z

    def read(self, book_id, inner):
        """Return ('redirect', path) or ('file', bytes, mimetype) from a book's zip."""
        z = self._zip(book_id)
        if z is None:
            return None
        names = z.namelist()
        if not inner:
            pages = sorted((n for n in names if n.lower().endswith((".html", ".htm"))),
                           key=lambda n: (n.count("/"), "images" not in n, len(n)))
            return ("redirect", pages[0]) if pages else None
        inner = posixpath.normpath(inner).lstrip("/")
        if inner not in names:
            return None
        ctype = mimetypes.guess_type(inner)[0] or "application/octet-stream"
        return ("file", z.read(inner), ctype)
