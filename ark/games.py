"""Shared leaderboards and local-network multiplayer rooms for Ark's games.

Everything runs on the Ark server itself, so every phone and laptop on the
same Wi-Fi shares one set of high scores and can play together with no
internet. Rooms are a tiny message relay: each player posts JSON messages and
receives everyone's messages over Server-Sent Events. Game logic lives in the
browser (web/g/*.js).
"""
import json
import re
import secrets
import threading
import time

from . import config

GAME_ID = re.compile(r"^[a-z0-9-]{1,32}$")
MAX_SCORES = 20
ROOM_IDLE_S = 30 * 60
MAX_ROOMS = 200
MAX_LOG = 500


def clean_name(name):
    name = re.sub(r"[^\w .'-]", "", str(name or ""), flags=re.UNICODE).strip()
    return name[:16] or "Player"


class Scores:
    def __init__(self, path=None):
        self.path = path or (config.DATA_DIR / "games" / "scores.json")
        self.lock = threading.Lock()
        try:
            self.data = json.loads(self.path.read_text())
        except (OSError, ValueError):
            self.data = {}

    def top(self, game):
        return self.data.get(game, {}).get("scores", [])

    def add(self, game, name, score, lower_is_better=False):
        """Record a score; return (rank or None, top list)."""
        if not GAME_ID.match(game or ""):
            raise ValueError("bad game")
        score = int(score)
        if not -10**9 < score < 10**9:
            raise ValueError("bad score")
        entry = {"name": clean_name(name), "score": score, "date": time.strftime("%Y-%m-%d")}
        with self.lock:
            g = self.data.setdefault(game, {"lower": bool(lower_is_better), "scores": []})
            lst = g["scores"] + [entry]
            lst.sort(key=lambda e: e["score"], reverse=not g["lower"])
            g["scores"] = lst[:MAX_SCORES]
            rank = next((i + 1 for i, e in enumerate(g["scores"]) if e is entry), None)
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.data))
            tmp.replace(self.path)
        return rank, g["scores"]


class Room:
    def __init__(self, game, max_players):
        self.id = secrets.token_hex(3)
        self.game = game
        self.max = max_players
        self.players = {}      # token -> {"n": seat, "name": str, "online": bool}
        self.log = []          # [(seq, message dict)]
        self.seq = 0
        self.touched = time.monotonic()
        self.started = False

    def info(self):
        return {"room": self.id, "game": self.game, "max": self.max, "started": self.started,
                "players": sorted(({"n": p["n"], "name": p["name"], "online": p["online"]}
                                   for p in self.players.values()), key=lambda p: p["n"])}


class Rooms:
    """Rooms for local multiplayer: create, join, send, and listen (SSE)."""

    def __init__(self):
        self.rooms = {}
        self.cond = threading.Condition()

    def _gc(self):
        now = time.monotonic()
        for rid in [r for r, room in self.rooms.items() if now - room.touched > ROOM_IDLE_S]:
            del self.rooms[rid]

    def _post(self, room, msg):
        room.seq += 1
        room.log.append((room.seq, msg))
        del room.log[:-MAX_LOG]
        room.touched = time.monotonic()
        self.cond.notify_all()

    def list(self, game):
        with self.cond:
            self._gc()
            return [r.info() for r in self.rooms.values()
                    if r.game == game and not r.started and len(r.players) < r.max]

    def create(self, game, name, max_players=2):
        if not GAME_ID.match(game or ""):
            raise ValueError("bad game")
        with self.cond:
            self._gc()
            if len(self.rooms) >= MAX_ROOMS:
                raise ValueError("too many rooms")
            room = Room(game, max(2, min(int(max_players), 8)))
            self.rooms[room.id] = room
            return self._add_player(room, name)

    def join(self, room_id, name):
        with self.cond:
            room = self.rooms.get(room_id)
            if not room:
                raise KeyError("no such room")
            if room.started or len(room.players) >= room.max:
                raise ValueError("room is full")
            return self._add_player(room, name)

    def _add_player(self, room, name):
        token = secrets.token_hex(8)
        seat = next(n for n in range(room.max) if n not in {p["n"] for p in room.players.values()})
        room.players[token] = {"n": seat, "name": clean_name(name), "online": True}
        if len(room.players) == room.max:
            room.started = True
        self._post(room, {"type": "players", **room.info()})
        return {"token": token, "seat": seat, **room.info()}

    def send(self, room_id, token, data):
        with self.cond:
            room = self.rooms.get(room_id)
            if not room or token not in room.players:
                raise KeyError("not in room")
            if room.players[token]["n"] == 0 and isinstance(data, dict) and data.get("type") == "start":
                room.started = True
            self._post(room, {"type": "msg", "from": room.players[token]["n"], "data": data})

    def leave(self, room_id, token):
        with self.cond:
            room = self.rooms.get(room_id)
            if room and token in room.players:
                room.players[token]["online"] = False
                self._post(room, {"type": "players", **room.info()})
                if not any(p["online"] for p in room.players.values()):
                    self.rooms.pop(room_id, None)

    def listen(self, room_id, token, since=0, timeout=15):
        """Block until there are messages after `since`; return (messages, last_seq) or None if gone."""
        deadline = time.monotonic() + timeout
        with self.cond:
            while True:
                room = self.rooms.get(room_id)
                if not room or token not in room.players:
                    return None
                room.players[token]["online"] = True
                new = [(s, m) for s, m in room.log if s > since]
                if new:
                    return [m for _, m in new], new[-1][0]
                left = deadline - time.monotonic()
                if left <= 0:
                    return [], since
                self.cond.wait(left)
