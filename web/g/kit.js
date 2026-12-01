// Ark games kit: catalog, controls, game loop, leaderboards, local-network rooms,
// and a framework for turn-based board games. Each game lives in /g/<id>.js and
// calls ArkGames.register(id, { start: function (api) { ... } }).
(function () {
  "use strict";
  var CATALOG = [
    // Arcade
    { id: "rubble", icon: "🧱", name: "Rubble", cat: "Arcade", desc: "Falling pieces of 3 to 5 blocks: fill rows to clear them" },
    { id: "serpent", icon: "🐍", name: "Serpent", cat: "Arcade", desc: "Grow the snake; battle friends on the local network", mp: true },
    { id: "courier", icon: "🚚", name: "Courier", cat: "Arcade", desc: "Drive around town, pick up parcels, deliver before time runs out" },
    { id: "wallbreaker", icon: "🧨", name: "Wall Breaker", cat: "Arcade", desc: "Bounce the ball and break every brick" },
    { id: "paddle", icon: "🏓", name: "Paddle Duel", cat: "Arcade", desc: "Table-tennis duel vs computer, a friend, or over the network", mp: true },
    { id: "rockfield", icon: "☄️", name: "Rock Field", cat: "Arcade", desc: "Pilot a ship and blast drifting rocks" },
    { id: "updraft", icon: "🪁", name: "Updraft", cat: "Arcade", desc: "Tap to rise; glide through the gaps" },
    { id: "typefast", icon: "⌨️", name: "Type Fast", cat: "Arcade", desc: "Type the falling words before they land" },
    // Puzzle
    { id: "blockfit", icon: "🟦", name: "Block Fit", cat: "Puzzle", desc: "Place shapes on a 9×9 board; fill rows, columns or boxes" },
    { id: "merge", icon: "🔢", name: "Merge", cat: "Puzzle", desc: "Slide matching tiles together to double them" },
    { id: "mines", icon: "💣", name: "Mines", cat: "Puzzle", desc: "Clear the field using the number clues" },
    { id: "sudoku", icon: "9️⃣", name: "Sudoku", cat: "Puzzle", desc: "Fill the grid so every row, column and box has 1–9" },
    { id: "slide", icon: "🧩", name: "Slide Puzzle", cat: "Puzzle", desc: "Slide the tiles back into order" },
    { id: "lanterns", icon: "🏮", name: "Lanterns", cat: "Puzzle", desc: "Each tap flips a lantern and its neighbors: put them all out" },
    { id: "memory", icon: "🃏", name: "Memory Match", cat: "Puzzle", desc: "Turn over cards and find the pairs" },
    { id: "echo", icon: "🎵", name: "Echo", cat: "Puzzle", desc: "Repeat the growing sequence of lights and tones" },
    { id: "picture", icon: "🖼️", name: "Picture Logic", cat: "Puzzle", desc: "Use row and column numbers to reveal a hidden picture" },
    { id: "codebreak", icon: "🔐", name: "Code Breaker", cat: "Puzzle", desc: "Crack the secret color code from the clues" },
    { id: "mathrace", icon: "➗", name: "Math Race", cat: "Puzzle", desc: "Quick-fire sums: race the clock or friends on the network", mp: true },
    // Cards
    { id: "solitaire", icon: "🂡", name: "Solitaire", cat: "Cards", desc: "Classic patience: build the foundations from Ace to King" },
    // Board
    { id: "checkers", icon: "⛀", name: "Checkers", cat: "Board", desc: "Jump and capture; vs computer, a friend, or the network", mp: true },
    { id: "chess", icon: "♞", name: "Chess", cat: "Board", desc: "The classic; vs computer, a friend, or the network", mp: true },
    { id: "fourrow", icon: "🔴", name: "Four in a Row", cat: "Board", desc: "Drop discs; first to line up four wins", mp: true },
    { id: "tictactoe", icon: "❌", name: "Noughts & Crosses", cat: "Board", desc: "Three in a row on a 3×3 grid", mp: true },
    { id: "reversi", icon: "⚫", name: "Reversi", cat: "Board", desc: "Outflank and flip your opponent's discs", mp: true },
    { id: "dots", icon: "▪️", name: "Dots & Boxes", cat: "Board", desc: "Draw lines; close a box to claim it", mp: true },
    { id: "mancala", icon: "🥜", name: "Mancala", cat: "Board", desc: "Sow seeds around the board and capture the most", mp: true },
    { id: "seabattle", icon: "🚢", name: "Sea Battle", cat: "Board", desc: "Hide your fleet and hunt the enemy's", mp: true }
  ];
  var games = {}, cleanups = [], current = null;

  function el(tag, attrs, html) {
    var e = document.createElement(tag);
    for (var k in attrs || {}) {
      if (k === "style") e.style.cssText = attrs[k];
      else if (k.slice(0, 2) === "on") e.addEventListener(k.slice(2), attrs[k]);
      else e.setAttribute(k, attrs[k]);
    }
    if (html != null) e.innerHTML = html;
    return e;
  }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return "&#" + c.charCodeAt(0) + ";"; }); }
  function rnd(n) { return Math.floor(Math.random() * n); }
  function shuffle(a) { for (var i = a.length - 1; i > 0; i--) { var j = rnd(i + 1), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function post(url, body) {
    return fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error || "error"); return j; }); });
  }
  function playerName() { return localStorage.getItem("ark-player") || ""; }
  function setPlayerName(n) { localStorage.setItem("ark-player", n); }

  function stop() {
    while (cleanups.length) { try { cleanups.pop()(); } catch (e) { /* ignore */ } }
    current = null;
  }
  function onCleanup(fn) { cleanups.push(fn); }
  function listen(target, type, fn, opts) {
    target.addEventListener(type, fn, opts);
    onCleanup(function () { target.removeEventListener(type, fn, opts); });
  }
  function after(ms, fn) { var t = setTimeout(fn, ms); onCleanup(function () { clearTimeout(t); }); return t; }
  function every(ms, fn) { var t = setInterval(fn, ms); onCleanup(function () { clearInterval(t); }); return t; }

  // ---------- sound (tiny beeps, can be muted) ----------
  var audio = null;
  function beep(freq, ms, vol) {
    if (localStorage.getItem("ark-mute") === "1") return;
    try {
      audio = audio || new (window.AudioContext || window.webkitAudioContext)();
      var o = audio.createOscillator(), g = audio.createGain();
      o.frequency.value = freq; o.type = "square";
      g.gain.value = vol || 0.04;
      o.connect(g); g.connect(audio.destination);
      o.start(); o.stop(audio.currentTime + (ms || 80) / 1000);
    } catch (e) { /* no audio */ }
  }

  // ---------- the API handed to each game ----------
  function makeApi(meta, root) {
    var api = {
      meta: meta, root: root, el: el, esc: esc, rnd: rnd, shuffle: shuffle, beep: beep,
      listen: listen, after: after, every: every, onCleanup: onCleanup, post: post,
      // status line above the game
      status: function (html) { statusEl.innerHTML = html; },
      // a crisp canvas that fits the screen width
      canvas: function (w, h) {
        var c = el("canvas", { "class": "g-canvas" });
        var dpr = window.devicePixelRatio || 1;
        c.width = w * dpr; c.height = h * dpr;
        c.style.aspectRatio = w + " / " + h;
        c.style.width = "min(100%, calc(var(--g-vh, 76vh) * " + (w / h).toFixed(4) + "))";
        stage.appendChild(c);
        var ctx = c.getContext("2d");
        ctx.scale(dpr, dpr);
        c.w = w; c.h = h;
        return { canvas: c, ctx: ctx, w: w, h: h,
          // map a pointer event to canvas coordinates
          pos: function (e) { var r = c.getBoundingClientRect(); var p = e.touches ? e.touches[0] : e;
            return { x: (p.clientX - r.left) * w / r.width, y: (p.clientY - r.top) * h / r.height }; } };
      },
      // arrow keys / WASD / space → "up","down","left","right","action"
      keys: function (fn, upFn) {
        var map = { ArrowUp: "up", ArrowDown: "down", ArrowLeft: "left", ArrowRight: "right", w: "up", s: "down", a: "left", d: "right",
          W: "up", S: "down", A: "left", D: "right", " ": "action", Enter: "action" };
        listen(window, "keydown", function (e) {
          if (e.target.tagName === "INPUT") return;
          var k = map[e.key]; if (k) { e.preventDefault(); fn(k, e); }
        });
        if (upFn) listen(window, "keyup", function (e) { var k = map[e.key]; if (k) upFn(k, e); });
      },
      // swipe or tap on an element → direction or "tap"
      swipe: function (target, fn) {
        var sx = 0, sy = 0, t0 = 0;
        listen(target, "touchstart", function (e) { sx = e.touches[0].clientX; sy = e.touches[0].clientY; t0 = Date.now(); }, { passive: true });
        listen(target, "touchend", function (e) {
          var dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy;
          if (Math.max(Math.abs(dx), Math.abs(dy)) < 20) return fn("tap", e);
          fn(Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? "right" : "left") : (dy > 0 ? "down" : "up"), e);
        }, { passive: true });
        listen(target, "touchmove", function (e) { if (e.cancelable) e.preventDefault(); }, { passive: false });
      },
      // on-screen buttons for phones: [["left","◀"],["action","⟳"],...]
      pad: function (buttons, fn, upFn) {
        var bar = el("div", { "class": "g-pad" });
        buttons.forEach(function (b) {
          var btn = el("button", { type: "button" }, b[1]);
          var down = function (e) { e.preventDefault(); fn(b[0]); };
          btn.addEventListener("touchstart", down, { passive: false });
          btn.addEventListener("mousedown", down);
          if (upFn) { btn.addEventListener("touchend", function () { upFn(b[0]); }); btn.addEventListener("mouseup", function () { upFn(b[0]); }); }
          bar.appendChild(btn);
        });
        root.appendChild(bar);
        return bar;
      },
      // requestAnimationFrame loop: fn(dtSeconds); return false to stop
      loop: function (fn) {
        var last = performance.now(), id, alive = true;
        function frame(t) {
          if (!alive) return;
          var dt = Math.min(0.05, (t - last) / 1000); last = t;
          if (paused) { id = requestAnimationFrame(frame); return; }
          if (fn(dt) === false) return;
          id = requestAnimationFrame(frame);
        }
        id = requestAnimationFrame(frame);
        onCleanup(function () { alive = false; cancelAnimationFrame(id); });
      },
      clear: function () { stage.innerHTML = ""; root.querySelectorAll(".g-pad,.g-over").forEach(function (n) { n.remove(); }); },
      stage: null,
      // game over: show score, save to the shared leaderboard, offer play again
      over: function (o) { showOver(meta, o); },
      restart: function () { open(meta.id, root.parentNode); },
      scores: function () { return fetch("/api/games/scores?game=" + meta.id).then(function (r) { return r.json(); }); },
      name: playerName,
      // choose how to play a 2+ player game; resolves {mode, seat, net}
      chooseMode: function (opts) { return chooseMode(meta, opts || {}); },
      board: function (def) { return boardGame(api, def); }
    };
    var paused = false;
    var top = el("div", { "class": "g-top" });
    var statusEl = el("div", { "class": "g-status" });
    var mute = el("button", { type: "button", "class": "g-mute", title: "Sound on/off" }, localStorage.getItem("ark-mute") === "1" ? "🔇" : "🔊");
    mute.onclick = function () { var m = localStorage.getItem("ark-mute") === "1"; localStorage.setItem("ark-mute", m ? "0" : "1"); mute.textContent = m ? "🔊" : "🔇"; };
    top.appendChild(statusEl); top.appendChild(mute);
    var stage = el("div", { "class": "g-stage" });
    root.appendChild(top); root.appendChild(stage);
    api.stage = stage;
    listen(document, "visibilitychange", function () { paused = document.hidden; });
    return api;
  }

  function showOver(meta, o) {
    var root = document.querySelector(".g-root");
    if (!root) return;
    var box = el("div", { "class": "g-over" });
    var name = playerName();
    box.innerHTML = "<h2>" + esc(o.title || "Game over") + "</h2>" +
      (o.score != null ? '<p class="g-big">' + esc(o.label || "Score") + ": <b>" + esc(o.display || o.score) + "</b></p>" : "") +
      (o.text ? "<p>" + o.text + "</p>" : "") +
      (o.score != null && o.save !== false ? '<form class="g-save"><input maxlength="16" placeholder="Your name" value="' + esc(name) + '"> <button>Save score</button></form>' : "") +
      '<div class="g-board"></div><p><button type="button" class="g-again">▶ Play again</button> <a href="/games">All games</a></p>';
    root.appendChild(box);
    var boardEl = box.querySelector(".g-board");
    function showTop(list, mine) {
      if (!list.length) { boardEl.innerHTML = '<p class="meta">No scores yet.</p>'; return; }
      boardEl.innerHTML = "<h3>🏆 Top scores on this Ark</h3><ol>" + list.slice(0, 10).map(function (e, i) {
        return "<li" + (i + 1 === mine ? ' class="g-me"' : "") + "><b>" + esc(e.name) + "</b> — " + esc(o.format ? o.format(e.score) : e.score) + ' <small>' + esc(e.date) + "</small></li>";
      }).join("") + "</ol>";
    }
    fetch("/api/games/scores?game=" + meta.id).then(function (r) { return r.json(); }).then(function (l) { showTop(l); }).catch(function () {});
    var form = box.querySelector(".g-save");
    if (form) form.onsubmit = function (e) {
      e.preventDefault();
      var n = form.querySelector("input").value.trim() || "Player";
      setPlayerName(n);
      post("/api/games/score", { game: meta.id, name: n, score: o.score, lower: !!o.lower })
        .then(function (j) { form.innerHTML = j.rank ? "Saved — you're #" + j.rank + "!" : "Saved."; showTop(j.scores, j.rank); })
        .catch(function () { form.innerHTML = "Couldn't save (is Ark still running?)"; });
    };
    box.querySelector(".g-again").onclick = function () { open(meta.id, root.parentNode); };
    if (o.score != null && form) form.querySelector("input").focus({ preventScroll: true });
  }

  // ---------- local-network rooms ----------
  function Net(meta, info) {
    var self = this, handlers = [], es;
    this.seat = info.seat; this.room = info.room; this.players = info.players; this.token = info.token;
    this.on = function (fn) { handlers.push(fn); };
    this.send = function (data) { return post("/api/games/send", { room: info.room, token: info.token, data: data }).catch(function () {}); };
    this.close = function () { if (es) es.close(); post("/api/games/leave", { room: info.room, token: info.token }).catch(function () {}); };
    es = new EventSource("/api/games/events?room=" + info.room + "&token=" + info.token);
    es.onmessage = function (e) {
      var m = JSON.parse(e.data);
      if (m.type === "players") self.players = m.players;
      handlers.forEach(function (h) { h(m); });
    };
    es.addEventListener("gone", function () { es.close(); handlers.forEach(function (h) { h({ type: "gone" }); }); });
    onCleanup(this.close);
  }

  function chooseMode(meta, opts) {
    return new Promise(function (resolve) {
      var root = document.querySelector(".g-stage");
      var box = el("div", { "class": "g-modes" });
      var players = opts.players || 2;
      box.innerHTML = "<h2>How do you want to play?</h2>" +
        (opts.solo ? '<button data-m="solo">🙂 ' + esc(opts.solo) + "</button>" : "") +
        (opts.cpu !== false ? '<button data-m="cpu">🤖 Against the computer</button>' : "") +
        (opts.local !== false ? '<button data-m="local">👥 ' + players + " players on this device</button>" : "") +
        '<button data-m="lan">📶 With others on this Wi-Fi</button>' +
        (opts.cpu !== false && opts.levels ? '<p class="g-levels">Computer: <select>' + opts.levels.map(function (l, i) { return "<option value=" + i + (i === 1 ? " selected" : "") + ">" + l + "</option>"; }).join("") + "</select></p>" : "");
      root.appendChild(box);
      box.querySelectorAll("button").forEach(function (b) {
        b.onclick = function () {
          var m = b.getAttribute("data-m"), lvlSel = box.querySelector("select");
          var level = lvlSel ? +lvlSel.value : 1;
          if (m !== "lan") { box.remove(); return resolve({ mode: m, seat: 0, level: level }); }
          lobby(meta, box, players, function (r) { box.remove(); resolve(r); }, opts.min || players);
        };
      });
    });
  }

  function lobby(meta, box, players, done, min) {
    var name = playerName();
    box.innerHTML = '<h2>📶 Play on this Wi-Fi</h2><p>Your name: <input class="g-name" maxlength="16" value="' + esc(name) + '" placeholder="Your name"></p>' +
      '<p><button class="g-create">➕ Start a new game</button></p><h3>Or join a game:</h3><div class="g-rooms"><p class="meta">Looking for games…</p></div>' +
      '<p class="meta">Everyone must be connected to the same Ark (the same Wi-Fi). Ask your friends to open Games → ' + esc(meta.name) + ' → With others on this Wi-Fi.</p>';
    var nameIn = box.querySelector(".g-name"), roomsEl = box.querySelector(".g-rooms");
    function nm() { var n = nameIn.value.trim() || "Player"; setPlayerName(n); return n; }
    function refresh() {
      fetch("/api/games/rooms?game=" + meta.id).then(function (r) { return r.json(); }).then(function (rooms) {
        roomsEl.innerHTML = rooms.length ? "" : '<p class="meta">No open games yet — start one, or wait for a friend to.</p>';
        rooms.forEach(function (r) {
          var b = el("button", { type: "button" }, "Join " + esc(r.players.map(function (p) { return p.name; }).join(", ")) + " (" + r.players.length + "/" + r.max + ")");
          b.onclick = function () { post("/api/games/join", { room: r.room, name: nm() }).then(function (info) { waitFull(new Net(meta, info)); }).catch(function (e) { alert(e.message); }); };
          roomsEl.appendChild(b);
        });
      }).catch(function () {});
    }
    refresh();
    var poll = setInterval(refresh, 2000);
    onCleanup(function () { clearInterval(poll); });
    box.querySelector(".g-create").onclick = function () {
      post("/api/games/create", { game: meta.id, name: nm(), max: players }).then(function (info) { waitFull(new Net(meta, info)); });
    };
    function waitFull(net) {
      clearInterval(poll);
      function finish() { if (!box._done) { box._done = true; done({ mode: "lan", seat: net.seat, net: net }); } }
      function show() {
        box.innerHTML = "<h2>Waiting for players…</h2><p>" + net.players.map(function (p) { return (p.online ? "🟢 " : "⚪ ") + esc(p.name); }).join("<br>") +
          "</p><p class=\"meta\">" + net.players.length + " of " + players + " joined.</p>" +
          (net.seat === 0 && net.players.length >= min && min < players ? '<button type="button" class="g-go">▶ Start now</button>' : "");
        var go = box.querySelector(".g-go");
        if (go) go.onclick = function () { net.send({ type: "start" }); finish(); };
      }
      show();
      if (net.players.length >= players) return finish();
      net.on(function (m) {
        if (m.type === "msg" && m.data && m.data.type === "start") return finish();
        if (m.type !== "players") return;
        if (!box._done) show();
        if (m.players.length >= players) finish();
      });
    }
  }

  // ---------- turn-based board game framework ----------
  // def: { players, init(), turn(s), moves(s), apply(s, m) (pure), result(s) -> null | seat | "draw",
  //        render(s, ui), ai(s, level), levels, names }
  function boardGame(api, def) {
    var players = def.players || 2;
    api.chooseMode({ players: players, levels: def.levels, cpu: !!def.ai }).then(function (mode) {
      var state = def.init(), history = [], seat = mode.seat, net = mode.net, done = false;
      var names = (def.names || ["Player 1", "Player 2", "Player 3", "Player 4"]).slice();
      if (net) net.players.forEach(function (p) { names[p.n] = p.name; });
      if (mode.mode === "cpu") names[1] = "Computer";
      var view = el("div", { "class": "g-boardgame" });
      api.stage.appendChild(view);
      function mine(s) {
        var t = def.turn(s);
        if (mode.mode === "local") return true;
        if (mode.mode === "cpu") return t === 0;
        return t === seat;
      }
      function same(a, b) { return JSON.stringify(a) === JSON.stringify(b); }
      function play(m, fromNet) {
        if (done) return;
        var legal = def.moves(state).some(function (x) { return same(x, m); });
        if (!legal) return;
        if (net && !fromNet) net.send({ move: m });
        history.push(state);
        state = def.apply(state, m);
        api.beep(520, 40);
        draw(m);
        next();
      }
      function next() {
        var r = def.result(state);
        if (r != null) {
          done = true;
          var msg = r === "draw" ? "It's a draw!" : (mode.mode === "local" ? names[r] + " wins!" : (r === seat ? "🎉 You win!" : names[r] + " wins."));
          api.status("<b>" + msg + "</b> <button type=button class=g-again2>Play again</button>");
          api.root.querySelector(".g-again2").onclick = api.restart;
          if (mode.mode === "cpu" && r === 0) api.beep(880, 200);
          return;
        }
        var t = def.turn(state);
        if (mode.mode === "cpu" && t === 1) {
          api.status("🤖 Computer is thinking…");
          api.after(350, function () { play(def.ai(state, mode.level)); });
        } else if (mode.mode === "lan" && t !== seat) {
          api.status("Waiting for <b>" + esc(names[t]) + "</b>…");
        } else {
          api.status(mode.mode === "local" ? "<b>" + esc(names[t]) + "</b>'s turn" : "<b>Your turn</b>" + (def.colors ? " (" + def.colors[t] + ")" : ""));
        }
      }
      function draw(last) {
        def.render(state, { el: view, canMove: !done && mine(state), move: function (m) { if (mine(state)) play(m); }, seat: mode.mode === "local" ? def.turn(state) : seat,
          flip: mode.mode === "lan" && seat === 1, last: last, mode: mode.mode });
      }
      if (net) net.on(function (m) {
        if (m.type === "msg" && m.from !== seat && m.data && m.data.move != null) play(m.data.move, true);
        if (m.type === "players" && m.players.some(function (p) { return !p.online; }) && !done) api.status("⚠️ The other player left.");
        if (m.type === "gone") api.status("⚠️ The game room closed.");
      });
      if (mode.mode !== "lan" && def.undo !== false) {
        var undo = el("button", { type: "button", "class": "g-undo" }, "↶ Undo");
        undo.onclick = function () {
          if (!history.length || done) return;
          state = history.pop();
          if (mode.mode === "cpu" && def.turn(state) === 1 && history.length) state = history.pop();
          draw(); next();
        };
        api.root.appendChild(undo);
      }
      draw(); next();
    });
  }

  // ---------- loading and opening games ----------
  function load(id) {
    if (games[id]) return Promise.resolve(games[id]);
    return new Promise(function (resolve, reject) {
      var s = document.createElement("script");
      s.src = "/g/" + id + ".js";
      s.onload = function () { games[id] ? resolve(games[id]) : reject(new Error("game failed to load")); };
      s.onerror = function () { reject(new Error("game not found")); };
      document.head.appendChild(s);
    });
  }
  function open(id, container) {
    stop();
    var meta = CATALOG.filter(function (g) { return g.id === id; })[0];
    if (!meta) { container.innerHTML = "<p>Game not found. <a href=\"/games\">All games</a></p>"; return; }
    document.title = meta.name + " — Ark";
    container.innerHTML = '<p><a href="/games">← All games</a></p><h1>' + meta.icon + " " + esc(meta.name) + '</h1><div class="g-root"></div>';
    var root = container.querySelector(".g-root");
    load(id).then(function (g) {
      current = id;
      g.start(makeApi(meta, root));
      if (window.matchMedia && matchMedia("(pointer:coarse)").matches) root.scrollIntoView({ block: "start" });
    }).catch(function (e) { root.innerHTML = "<p>" + esc(e.message) + "</p>"; });
  }
  function hub(container) {
    stop();
    document.title = "Games — Ark";
    var cats = ["Arcade", "Puzzle", "Cards", "Board"];
    container.innerHTML = "<h1>🎮 Games</h1><p class=\"meta\">All games work offline. Scores are shared by everyone using this Ark, and games marked 📶 can be played together over the Wi-Fi — no internet needed.</p>" +
      cats.map(function (c) {
        return "<h2>" + c + '</h2><div class="grid">' + CATALOG.filter(function (g) { return g.cat === c; }).map(function (g) {
          return '<a class="tile" href="/games/' + g.id + '"><span class="icon">' + g.icon + "</span><b>" + esc(g.name) + (g.mp ? " 📶" : "") + "</b><small>" + esc(g.desc) + "</small></a>";
        }).join("") + "</div>";
      }).join("");
  }

  // Minimax with alpha-beta for 2-player board games (works when turns don't strictly alternate).
  // evaluate(s, me) scores a position from `me`'s point of view; terminal results score ±1e6.
  function search(def, s, depth, evaluate, order) {
    var me = def.turn(s);
    function val(st, d, alpha, beta) {
      var r = def.result(st);
      if (r != null) return r === "draw" ? 0 : (r === me ? 1e6 + d : -1e6 - d);
      if (d === 0) return evaluate(st, me);
      var ms = def.moves(st); if (order) ms = order(st, ms);
      if (!ms.length) return evaluate(st, me);
      var maxing = def.turn(st) === me, best = maxing ? -Infinity : Infinity;
      for (var i = 0; i < ms.length; i++) {
        var v = val(def.apply(st, ms[i]), d - 1, alpha, beta);
        if (maxing) { if (v > best) best = v; if (best > alpha) alpha = best; }
        else { if (v < best) best = v; if (best < beta) beta = best; }
        if (beta <= alpha) break;
      }
      return best;
    }
    var moves = shuffle(def.moves(s).slice()); if (order) moves = order(s, moves);
    var bestM = moves[0], bestV = -Infinity;
    moves.forEach(function (m) { var v = val(def.apply(s, m), depth - 1, -Infinity, Infinity); if (v > bestV) { bestV = v; bestM = m; } });
    return bestM;
  }

  window.ArkGames = {
    catalog: CATALOG, register: function (id, g) { games[id] = g; }, open: open, hub: hub, stop: stop,
    util: { el: el, esc: esc, rnd: rnd, shuffle: shuffle, search: search }
  };
})();
