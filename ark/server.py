"""Ark HTTP server. Python standard library only (plus optional libzim)."""
import json
import mimetypes
import os
import re
import sys
import threading
import time
from collections import OrderedDict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlparse

from . import ai, ai_setup, config, games
from .dictionary import Dictionary
from .drugs import DrugDB
from .handbook import Handbook, build_index
from .jobs import Jobs, catalog
from .updater import Updater
from . import system
from .library import Library
from .maps import Maps
from .vault import Vault

# Paths phones/laptops probe to detect a "captive portal". Answering them with a
# redirect makes the device pop up Ark automatically when it joins the hotspot.
CAPTIVE_PROBES = {
    "/generate_204", "/gen_204", "/hotspot-detect.html", "/library/test/success.html",
    "/ncsi.txt", "/connecttest.txt", "/redirect", "/success.txt", "/canonical.html",
}
LOCAL_HOSTS = {"ark", "ark.local", "localhost", "127.0.0.1"}
mimetypes.add_type("application/manifest+json", ".webmanifest")


class LRU(OrderedDict):
    def __init__(self, size=256):
        super().__init__()
        self.size = size

    def get_or(self, key, fn):
        if key in self:
            self.move_to_end(key)
            return self[key]
        val = self[key] = fn()
        if len(self) > self.size:
            self.popitem(last=False)
        return val


class App:
    def __init__(self):
        if index_is_stale():
            build_index()
        self.handbook = Handbook()
        self.library = Library()
        self.vault = Vault()
        self.drugs = DrugDB()
        self.dictionary = Dictionary()
        self.maps = Maps()
        self.jobs = Jobs(self.vault.root)
        self.updater = Updater(self)
        self.cache = LRU()
        self.model = ai.ModelManager()
        self.scores = games.Scores()
        self.rooms = games.Rooms()

    def search(self, q, lang="en"):
        def run():
            t0 = time.monotonic()
            hb = (self.dictionary.as_results(q, lang) + self.handbook.search(q, limit=8, lang=lang)
                  + self.drugs.as_results(q) + self.vault.search(q))
            lib, timed_out = self.library.search(q)
            return dict(query=q, handbook=hb, library=lib, timed_out=timed_out,
                        ms=round((time.monotonic() - t0) * 1000))
        return self.cache.get_or((q.strip().lower(), lang), run)

    def passages_for(self, res, n):
        """Interleave the best Handbook and library hits for the AI's context."""
        hb, lib, out = list(res["handbook"]), list(res["library"]), []
        while len(out) < n and (hb or lib):
            if hb:
                out.append(hb.pop(0))
            if lib and len(out) < n:
                out.append(lib.pop(0))
        passages = []
        for p in out:
            if p["source"] == "vault":
                continue  # book/software listings are not answer material
            if p["source"] != "handbook":  # read article text only for passages the AI will use
                p = {**p, "text": self.library.text(p["source"], p["path"])}
            if p.get("text"):
                passages.append(p)
        return passages


def strip_text(results):
    return [{k: v for k, v in r.items() if k not in ("text", "path")} for r in results]


LANGS = {"en", "es", "fr", "pt", "de", "zh", "ar", "hi", "ru", "vi"}


def index_is_stale():
    """Rebuild the Handbook index when guides or translations were added or changed."""
    if not config.INDEX_PATH.exists():
        return True
    built = config.INDEX_PATH.stat().st_mtime
    trans = config.DATA_DIR / "translations"
    files = list(config.CONTENT_DIR.rglob("*.md")) + (list(trans.rglob("*.md")) if trans.exists() else [])
    return any(p.stat().st_mtime > built for p in files)


class Handler(BaseHTTPRequestHandler):
    app: App = None
    server_version = "Ark/0.1"

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.address_string(), fmt % args))

    # ---- helpers -------------------------------------------------------
    def send_bytes(self, body, ctype, status=200, cache="no-cache"):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", cache)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def send_json(self, obj, status=200):
        self.send_bytes(json.dumps(obj).encode(), "application/json", status)

    def redirect(self, location):
        self.send_response(302)
        self.send_header("Location", location)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def own_origin(self):
        ip = self.connection.getsockname()[0]
        port = self.server.server_address[1]
        return f"http://{ip}" + ("" if port == 80 else f":{port}")

    def is_local(self):
        """True only for the browser on the Pi's own screen, never for Wi-Fi clients."""
        return self.client_address[0] in ("127.0.0.1", "::1")

    def is_foreign_host(self):
        host = (self.headers.get("Host") or "").split(":")[0].lower()
        own_ip = self.connection.getsockname()[0]
        return bool(host) and host not in LOCAL_HOSTS and host != own_ip and not host[0].isdigit()

    # ---- routing -------------------------------------------------------
    def do_POST(self):
        url = urlparse(self.path)
        if url.path == "/api/system/quit":
            if not (config.DESKTOP and self.is_local()):
                return self.send_json({"error": "only in the desktop app"}, 403)
            self.send_json({"ok": True})
            threading.Timer(0.5, lambda: os._exit(0)).start()
            return
        if url.path in ("/api/system/power", "/api/system/hotspot"):
            if not (config.OS_MODE and self.is_local()):
                return self.send_json({"error": "only from the Ark OS screen"}, 403)
            try:
                body = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 2000)) or b"{}")
            except ValueError:
                return self.send_json({"error": "bad request"}, 400)
            if url.path.endswith("power"):
                return self.send_json({"ok": system.power(body.get("action"))})
            err = system.set_hotspot(str(body.get("ssid", "")).strip(), str(body.get("password", "")))
            return self.send_json({"ok": not err, "error": err}, 200 if not err else 400)
        if url.path == "/api/updates/run":
            self.app.updater.run_now()
            return self.send_json({"ok": True, "enabled": self.app.updater.state["enabled"]})
        if url.path == "/api/chat":
            return self.chat()
        if url.path.startswith("/api/games/"):
            return self.games_post(url.path[11:])
        if url.path != "/api/vault/download":
            return self.send_json({"error": "not found"}, 404)
        try:
            body = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 10000)) or b"{}")
        except ValueError:
            return self.send_json({"error": "bad request"}, 400)
        kind = body.get("kind")
        if kind not in ("software", "books", "preset"):
            return self.send_json({"error": "bad kind"}, 400)
        ids = [str(i)[:80] for i in body.get("ids") or []][:50]
        size_set = body.get("set") if body.get("set") in ("essential", "all") else None
        if kind == "software" and size_set == "all":
            ids, size_set = [s["id"] for s in catalog().SOFTWARE], None
        started = self.app.jobs.start(kind, ids=ids or None, size_set=size_set)
        return self.send_json({"started": started, "job": self.app.jobs.status()}, 200 if started else 409)

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        url = urlparse(self.path)
        path = unquote(url.path)
        qs = parse_qs(url.query)
        try:
            if path in CAPTIVE_PROBES or self.is_foreign_host():
                return self.redirect(self.own_origin() + "/")
            if path.startswith("/api/"):
                return self.api(path[5:], qs)
            if path.startswith("/zim/"):
                return self.zim(path[5:])
            if path.startswith("/vault/"):
                return self.vault(path[7:])
            if path.startswith("/mapdata/"):
                p = self.app.maps.path(path[9:])
                return self.send_file(p, inline=True) if p else self.send_bytes(b"Not found", "text/plain", 404)
            if path.startswith("/img/"):
                return self.files_under(config.CONTENT_DIR / "img", path[5:], cache="max-age=86400")
            if path.startswith("/media/"):
                return self.files_under(config.DATA_DIR / "media", path[7:], cache="max-age=86400")
            return self.static(path)
        except BrokenPipeError:
            pass

    def api(self, route, qs):
        q = (qs.get("q") or [""])[0].strip()[:300]
        lang = (qs.get("lang") or ["en"])[0]
        lang = lang if lang in LANGS else "en"
        app = self.app
        if route == "search":
            if not q:
                return self.send_json({"error": "missing q"}, 400)
            res = app.search(q, lang)
            return self.send_json({**res, "handbook": strip_text(res["handbook"]),
                                   "library": strip_text(res["library"])})
        if route == "ask":
            return self.ask(q, lang)
        if route == "guides":
            return self.send_json(app.handbook.list_guides(lang))
        if route.startswith("guide/"):
            g = app.handbook.get_guide(route[6:], "en" if qs.get("orig") else lang)
            return self.send_json(g) if g else self.send_json({"error": "not found"}, 404)
        if route.startswith("drugs"):
            return self.drugs_api(route[5:], qs, q)
        if route == "vault":
            return self.send_json({**app.vault.summary(catalog()), "job": app.jobs.status()})
        if route == "system":
            return self.send_json({**system.status(), "local": self.is_local(), "desktop": config.DESKTOP,
                                   "addresses": system.addresses(config.PORT_IN_USE or config.PORT,
                                                                 self.connection.getsockname()[0])})
        if route == "maps":
            return self.send_json(app.maps.list())
        if route == "updates":
            return self.send_json({**app.updater.status(), "job": app.jobs.status()})
        if route == "vault/job":
            return self.send_json(app.jobs.status())
        if route == "library":
            return self.send_json({"books": app.library.list(), "errors": app.library.errors})
        if route == "dict":
            return self.send_json(app.dictionary.lookup((qs.get("q") or qs.get("w") or [""])[0][:80], lang))
        if route == "dict/info":
            return self.send_json(app.dictionary.info())
        if route.startswith("games/"):
            return self.games_get(route[6:], qs)
        if route == "status":
            return self.send_json({"ai": app.model.enabled, "ai_loaded": ai.available(), "books": len(app.library.books),
                                   "guides": len(app.handbook.list_guides()),
                                   "vault": len(app.vault.items),
                                   "drugs": app.drugs.available, "dictionary": app.dictionary.available})
        return self.send_json({"error": "unknown endpoint"}, 404)

    def drugs_api(self, rest, qs, q):
        db = self.app.drugs
        if not db.available:
            return self.send_json({"error": "Drug Reference not installed. Run scripts/drugs.py update"}, 404)
        if rest == "/search":
            return self.send_json(db.search(q, limit=30))
        if rest == "/interactions":
            try:
                res = db.interactions(int(qs["a"][0]), int(qs["b"][0]))
            except (KeyError, ValueError):
                res = None
            return self.send_json(res) if res else self.send_json({"error": "pick two drugs"}, 400)
        if rest[1:].isdigit():
            d = db.get(int(rest[1:]))
            return self.send_json(d) if d else self.send_json({"error": "not found"}, 404)
        return self.send_json({"error": "unknown endpoint"}, 404)

    def ask(self, q, lang="en"):
        """Server-Sent Events: sources first, then streamed answer tokens."""
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()

        def event(name, data):
            self.wfile.write(f"event: {name}\ndata: {json.dumps(data)}\n\n".encode())
            self.wfile.flush()

        if not q:
            return event("error", "Type a question first.")
        res = self.app.search(q, lang)
        passages = self.app.passages_for(res, config.LLM_CONTEXT_PASSAGES)
        event("sources", [{"title": p["title"], "url": p["url"],
                           "source_title": p["source_title"]} for p in passages])
        if not passages:
            return event("error", "Nothing in the library matched. Try different words.")
        try:
            for kind, chunk in self.app.model.answer(q, passages, lang):
                event(kind, chunk)
            event("done", "")
        except (OSError, RuntimeError):
            event("error", "Noah (the AI helper) is off. The search results above still work.")

    def chat(self):
        """Ask Noah: a multi-turn chat. Each message is searched in the library; Server-Sent Events back."""
        try:
            body = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 60000)) or b"{}")
            msgs = [m for m in body.get("messages") or [] if isinstance(m, dict) and m.get("role") in ("user", "assistant")
                    and isinstance(m.get("content"), str)]
        except (ValueError, AttributeError):
            return self.send_json({"error": "bad request"}, 400)
        lang = body.get("lang") if body.get("lang") in LANGS else "en"
        if not msgs or msgs[-1]["role"] != "user" or not msgs[-1]["content"].strip():
            return self.send_json({"error": "send a question"}, 400)
        question = msgs[-1]["content"].strip()[:1000]
        # short follow-ups ("and for children?") are searched together with the previous question
        earlier = [m["content"] for m in msgs[:-1] if m["role"] == "user"]
        query = question if len(question.split()) >= 5 or not earlier else f"{earlier[-1][:200]} {question}"
        history, used = [], 0
        for m in reversed(msgs[:-1]):
            text = m["content"].strip()[:600]
            if used + len(text) > config.LLM_CHAT_HISTORY_CHARS:
                break
            history.insert(0, {"role": m["role"], "content": text})
            used += len(text)
        while history and history[0]["role"] != "user":  # chat templates expect user/assistant pairs
            history.pop(0)
        merged = []
        for m in history:  # merge accidental repeats of the same role
            if merged and merged[-1]["role"] == m["role"]:
                merged[-1]["content"] += "\n" + m["content"]
            else:
                merged.append(m)
        if merged and merged[-1]["role"] == "user":
            merged.pop()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()

        def event(name, data):
            self.wfile.write(f"event: {name}\ndata: {json.dumps(data)}\n\n".encode())
            self.wfile.flush()

        try:
            res = self.app.search(query[:300], lang)
            passages = self.app.passages_for(res, config.LLM_CONTEXT_PASSAGES)
            event("sources", [{"title": p["title"], "url": p["url"], "source_title": p["source_title"]} for p in passages])
            messages = ai.build_chat_messages(merged, question, passages, lang)
            for kind, chunk in self.app.model.run(messages, config.LLM_CHAT_MAX_TOKENS):
                event(kind, chunk)
            event("done", "")
        except (BrokenPipeError, ConnectionResetError):
            return
        except (OSError, RuntimeError):
            event("error", "Noah isn't running on this Ark right now. The library search below still works.")

    # ---- games: shared leaderboards and local multiplayer rooms -----------
    def games_post(self, action):
        try:
            body = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 20000)) or b"{}")
            if not isinstance(body, dict):
                raise ValueError
        except ValueError:
            return self.send_json({"error": "bad request"}, 400)
        app = self.app
        try:
            if action == "score":
                rank, top = app.scores.add(str(body.get("game")), body.get("name"), body.get("score"),
                                           bool(body.get("lower")))
                return self.send_json({"rank": rank, "scores": top})
            if action == "create":
                return self.send_json(app.rooms.create(str(body.get("game")), body.get("name"), body.get("max") or 2))
            if action == "join":
                return self.send_json(app.rooms.join(str(body.get("room")), body.get("name")))
            if action == "send":
                app.rooms.send(str(body.get("room")), str(body.get("token")), body.get("data"))
                return self.send_json({"ok": True})
            if action == "leave":
                app.rooms.leave(str(body.get("room")), str(body.get("token")))
                return self.send_json({"ok": True})
        except KeyError as e:
            return self.send_json({"error": str(e).strip("'")}, 404)
        except (ValueError, TypeError) as e:
            return self.send_json({"error": str(e) or "bad request"}, 400)
        return self.send_json({"error": "unknown endpoint"}, 404)

    def games_get(self, action, qs):
        arg = lambda k: (qs.get(k) or [""])[0]
        if action == "scores":
            return self.send_json(self.app.scores.top(arg("game")))
        if action == "rooms":
            return self.send_json(self.app.rooms.list(arg("game")))
        if action != "events":
            return self.send_json({"error": "unknown endpoint"}, 404)
        room, token = arg("room"), arg("token")
        try:
            since = int(self.headers.get("Last-Event-ID") or arg("since") or 0)
        except ValueError:
            since = 0
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        try:
            while True:
                got = self.app.rooms.listen(room, token, since)
                if got is None:
                    self.wfile.write(b"event: gone\ndata: {}\n\n")
                    self.wfile.flush()
                    return
                msgs, since = got
                if msgs:
                    out = "".join(f"id: {since}\ndata: {json.dumps(m)}\n\n" for m in msgs[-50:])
                else:
                    out = ": ping\n\n"
                self.wfile.write(out.encode())
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, OSError):
            self.app.rooms.leave(room, token)

    def zim(self, rest):
        name, _, inner = rest.partition("/")
        book = self.app.library.books.get(name)
        if not book:
            return self.send_bytes(b"Book not found", "text/plain", 404)
        got = book.get(inner)
        if got is None:
            return self.send_bytes(b"Page not found", "text/plain", 404)
        if got[0] == "redirect":
            return self.redirect(f"/zim/{quote(name)}/{quote(got[1])}")
        _, body, mime = got
        return self.send_bytes(body, mime, cache="max-age=86400")

    def vault(self, rest):
        kind, _, rest = rest.partition("/")
        if kind == "read":
            book_id, _, inner = rest.partition("/")
            got = self.app.vault.read(book_id, inner)
            if got is None:
                return self.send_bytes(b"Not found", "text/plain", 404)
            if got[0] == "redirect":
                return self.redirect(f"/vault/read/{quote(book_id)}/{quote(got[1])}")
            return self.send_bytes(got[1], got[2], cache="max-age=86400")
        if kind == "file":
            parts = rest.split("/", 2)
            p = self.app.vault.file_path(*parts) if len(parts) == 3 else None
            if not p:
                return self.send_bytes(b"Not found", "text/plain", 404)
            return self.send_file(p)
        return self.send_bytes(b"Not found", "text/plain", 404)

    def send_file(self, p, inline=False):
        """Stream a (possibly multi-GB) file, with Range support so downloads can resume."""
        size = p.stat().st_size
        start, end, status = 0, size - 1, 200
        m = re.match(r"bytes=(\d*)-(\d*)$", self.headers.get("Range", ""))
        if m and (m.group(1) or m.group(2)):
            if m.group(1):
                start = int(m.group(1))
                end = int(m.group(2)) if m.group(2) else size - 1
            else:
                start = max(0, size - int(m.group(2)))
            end = min(end, size - 1)
            if start > end:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                return
            status = 206
        self.send_response(status)
        self.send_header("Content-Type", mimetypes.guess_type(p.name)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Accept-Ranges", "bytes")
        if not inline:
            self.send_header("Content-Disposition", f'attachment; filename="{p.name}"')
        if status == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        if self.command == "HEAD":
            return
        with open(p, "rb") as f:
            f.seek(start)
            left = end - start + 1
            while left > 0:
                chunk = f.read(min(1 << 20, left))
                if not chunk:
                    break
                self.wfile.write(chunk)
                left -= len(chunk)

    def files_under(self, base, rel, cache="no-cache"):
        target = (base / rel).resolve()
        if not target.is_relative_to(base.resolve()) or not target.is_file():
            return self.send_bytes(b"Not found", "text/plain", 404)
        ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        return self.send_bytes(target.read_bytes(), ctype, cache=cache)

    def static(self, path):
        if path == "/" or path.startswith(("/guide/", "/school", "/section/", "/library", "/books", "/software", "/drugs", "/updates", "/emergency", "/maps", "/dictionary", "/noah", "/connect")) \
                or path == "/games" or path.startswith("/games/"):
            path = "/index.html"  # single-page app routes
        target = (config.WEB_DIR / path.lstrip("/")).resolve()
        if not str(target).startswith(str(config.WEB_DIR.resolve())) or not target.is_file():
            return self.send_bytes(b"Not found", "text/plain", 404)
        ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype.endswith("javascript"):
            ctype += "; charset=utf-8"
        return self.send_bytes(target.read_bytes(), ctype)


def main():
    import argparse
    p = argparse.ArgumentParser(description="Run the Ark offline knowledge server")
    p.add_argument("--host", default=config.HOST)
    p.add_argument("--port", type=int, default=config.PORT)
    p.add_argument("--reindex", action="store_true", help="rebuild the Handbook index first")
    p.add_argument("--open", action="store_true", help="open Ark in the web browser once it is running")
    a = p.parse_args()
    if a.reindex:
        print("Indexed %d guides, %d sections" % build_index())
    Handler.app = App()
    print(f"Ark: {len(Handler.app.handbook.list_guides())} guides, "
          f"{len(Handler.app.library.books)} ZIM books, Noah (AI) "
          f"{'running' if ai.available() else ('always on' if config.LLM_ALWAYS_ON else 'on demand') if ai_setup.argv() else 'not installed yet (installs itself when online)'}")
    for name, err in Handler.app.library.errors.items():
        print(f"  ! skipped {name}: {err}")
    if Handler.app.updater.state["enabled"]:
        Handler.app.updater.start()   # code, vault, library and drug updates whenever online
    else:
        Handler.app.jobs.auto_start()
    srv = ThreadingHTTPServer((a.host, a.port), Handler)
    config.PORT_IN_USE = a.port
    srv.daemon_threads = True
    url = f"http://{'localhost' if a.host in ('0.0.0.0', '127.0.0.1') else a.host}:{a.port}"
    print(f"Ark is running: open {url}  (close this window or press Ctrl+C to stop)")
    if a.open:
        import webbrowser
        threading.Timer(0.5, webbrowser.open, [url]).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
