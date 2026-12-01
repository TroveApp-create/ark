"""Offline multilingual dictionary (built by scripts/dictionary.py from English Wiktionary).

lookup() tries, in order: the exact word, its base form ("geese" → goose), the word
typed in any of Ark's 10 languages (reverse translations: "perro" → dog), and
finally a meaning search ("fear of heights") plus spelling suggestions.
"""
import json
import re
import sqlite3
import sys
import threading
from pathlib import Path

from . import config

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from dictionary import fold  # noqa: E402  (shared with the builder so both sides agree)

LANG_NAMES = {"en": "English", "es": "Spanish", "fr": "French", "pt": "Portuguese", "de": "German", "zh": "Chinese",
              "ar": "Arabic", "hi": "Hindi", "ru": "Russian", "vi": "Vietnamese"}


def strip_stress(w):
    """Drop only the stress/vowel marks dictionaries add as reading aids (Russian ´, Arabic harakat)."""
    import unicodedata
    w = unicodedata.normalize("NFD", w)
    w = "".join(ch for ch in w if ch != "\u0301" and not ("\u064b" <= ch <= "\u065f"))
    return unicodedata.normalize("NFC", w)


def edit_distance(a, b, limit=3):
    if abs(len(a) - len(b)) > limit:
        return limit + 1
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        if min(cur) > limit:
            return limit + 1
        prev = cur
    return prev[-1]


class Dictionary:
    def __init__(self, path=None):
        self.path = Path(path or config.DATA_DIR / "dictionary.sqlite")
        self.local = threading.local()

    @property
    def available(self):
        return self.path.exists()

    def db(self):
        stamp = self.path.stat().st_mtime if self.path.exists() else 0
        if getattr(self.local, "stamp", None) != stamp:  # reopen after a rebuild
            self.local.db = sqlite3.connect(f"file:{self.path}?mode=ro", uri=True)
            self.local.stamp = stamp
        return self.local.db

    def info(self):
        if not self.available:
            return {"available": False}
        return {"available": True, **dict(self.db().execute("SELECT k, v FROM meta"))}

    def _entries(self, where, args, limit=8, exact=""):
        rows = self.db().execute(f"SELECT id, word, pos, ipa, etym, senses, syn, tr FROM entries WHERE {where} "
                                 f"ORDER BY (word = ?) DESC, rank DESC LIMIT {int(limit)}", (*args, exact)).fetchall()
        return [dict(id=r[0], word=r[1], pos=r[2], ipa=r[3], etym=r[4], senses=json.loads(r[5]),
                     syn=json.loads(r[6]), tr=json.loads(r[7])) for r in rows]

    def _by_ids(self, ids, limit=8):
        if not ids:
            return []
        ids = list(dict.fromkeys(ids))[:200]
        return self._entries(f"id IN ({','.join('?' * len(ids))})", ids, limit)

    def lookup(self, q, lang="en"):
        q = re.sub(r"\s+", " ", (q or "").strip())[:80]
        out = {"query": q, "lang": lang, "entries": [], "via": None, "base": None, "from_lang": None,
               "meanings": [], "suggestions": []}
        if not q or not self.available:
            return out
        k = fold(q)
        db = self.db()
        # 1. the word itself
        out["entries"] = self._entries("word_lc = ?", (k,), exact=q)
        if out["entries"]:
            out["via"] = "word"
        # 2. a form of another word ("ran" → run)
        if not out["entries"]:
            lemmas = [r[0] for r in db.execute("SELECT DISTINCT lemma_lc FROM forms WHERE form_lc = ? LIMIT 5", (k,))]
            if lemmas:
                out["entries"] = self._entries(f"word_lc IN ({','.join('?' * len(lemmas))})", lemmas)
                out["via"], out["base"] = "form", lemmas[0]
        # 3. a word in another language → its English entries. For someone reading in Spanish,
        #    "perro" means dog first; an English word spelled the same is shown after it.
        if not out["entries"] or lang != "en":
            rows = db.execute("SELECT lang, entry FROM trans WHERE key = ? LIMIT 400", (k,)).fetchall()
            mine = [e for l, e in rows if l == lang]
            if mine or (rows and not out["entries"]):
                ids = mine or [e for l, e in rows]
                langs = [lang] if mine else [l for l, e in rows]
                found = self._by_ids(ids, limit=40)
                ql = q.lower()

                def exact(e):  # the spelling typed, accents and all, beats a folded look-alike ("chó" vs "cho")
                    return any(fold(t["w"]) == k and (t["w"].lower() == ql or strip_stress(t["w"]).lower() == ql)
                               for l2 in ([lang] if mine else e["tr"]) for t in e["tr"].get(l2, []))
                found = sorted(found, key=lambda e: not exact(e))[:6]
                english = out["entries"]
                from_lang = max(set(langs), key=langs.count)
                if found and english and any(e["tr"] for e in english):
                    # a real English word ("water") stays first; its meaning in the other language follows
                    seen = {e["id"] for e in english}
                    out["also_lang"] = [e for e in found if e["id"] not in seen]
                    out["from_lang"] = from_lang
                elif found:
                    seen = {e["id"] for e in found}
                    out["entries"], out["via"], out["from_lang"] = found, "translation", from_lang
                    out["also_english"] = [e for e in english if e["id"] not in seen][:4]
        # 4. meaning search for phrases or when nothing matched
        if not out["entries"] or " " in q:
            terms = [t for t in re.findall(r"\w+", q.lower()) if len(t) > 1]
            if terms:
                try:
                    rows = db.execute("SELECT entry FROM meaning WHERE meaning MATCH ? ORDER BY bm25(meaning, 0, 4.0, 1.0) LIMIT 30",
                                      (" AND ".join(f'"{t}"' for t in terms),)).fetchall()
                except sqlite3.OperationalError:
                    rows = []
                ms = self._by_ids([r[0] for r in rows], limit=12)
                out["meanings"] = [{"word": e["word"], "pos": e["pos"], "gloss": e["senses"][0]["g"] if e["senses"] else ""} for e in ms]
        # 5. spelling suggestions
        if not out["entries"] and " " not in q and len(k) >= 3:
            cands = db.execute("SELECT DISTINCT word_lc FROM entries WHERE word_lc >= ? AND word_lc < ? AND length(word_lc) BETWEEN ? AND ? LIMIT 20000",
                               (k[0], k[0] + "￿", len(k) - 2, len(k) + 2)).fetchall()
            scored = sorted((edit_distance(k, c[0], 2), c[0]) for c in cands)
            out["suggestions"] = [w for d, w in scored if d <= 2][:8]
        return out

    def as_results(self, q, lang="en", limit=2):
        """Dictionary hits for the unified search box: only for one- or two-word queries that name a word."""
        if not self.available or len(q.split()) > 2:
            return []
        r = self.lookup(q, lang)
        if r["via"] not in ("word", "form", "translation"):
            return []
        out = []
        for e in r["entries"][:limit]:
            gloss = e["senses"][0]["g"] if e["senses"] else ""
            tr = ", ".join(t["w"] for t in e["tr"].get(lang, [])[:3]) if lang != "en" else ""
            text = f"{e['word']} ({e['pos']}): " + " ".join(f"{i + 1}. {s['g']}" for i, s in enumerate(e["senses"][:5]))
            out.append(dict(source="dictionary", source_title="Dictionary (Wiktionary)",
                            title=f"{e['word']} · {e['pos']}" + (f" — {LANG_NAMES[lang]}: {tr}" if tr else ""),
                            url="/dictionary?w=" + e["word"], snippet=gloss[:220], text=text))
        return out
