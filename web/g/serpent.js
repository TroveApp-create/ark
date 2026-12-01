// Serpent: classic snake, plus a 2–4 player battle over the local network.
ArkGames.register("serpent", { start: function (api) {
  var N = 24, CS = 20;
  var DIRS = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
  var COLORS = ["#2ecc71", "#3498db", "#e67e22", "#e84393"];
  var g = null, ctx = null;
  function opposite(a, b) { return DIRS[a][0] === -DIRS[b][0] && DIRS[a][1] === -DIRS[b][1]; }
  function setupCanvas() { g = api.canvas(N * CS, N * CS + 30); ctx = g.ctx; }
  function freeCell(snakes, food) {
    for (var tries = 0; tries < 500; tries++) {
      var p = [api.rnd(N), api.rnd(N)];
      var hit = snakes.some(function (s) { return s.body.some(function (b) { return b[0] === p[0] && b[1] === p[1]; }); }) ||
        food.some(function (f) { return f[0] === p[0] && f[1] === p[1]; });
      if (!hit) return p;
    }
    return [0, 0];
  }
  function draw(snakes, food, info) {
    ctx.fillStyle = "#10141c"; ctx.fillRect(0, 0, g.w, g.h);
    ctx.fillStyle = "#16202c";
    for (var y = 0; y < N; y++) for (var x = (y % 2); x < N; x += 2) ctx.fillRect(x * CS, 30 + y * CS, CS, CS);
    food.forEach(function (f) { ctx.fillStyle = "#e74c3c"; ctx.beginPath(); ctx.arc(f[0] * CS + CS / 2, 30 + f[1] * CS + CS / 2, CS / 2 - 3, 0, 7); ctx.fill(); });
    snakes.forEach(function (s, i) {
      ctx.globalAlpha = s.alive ? 1 : 0.3;
      s.body.forEach(function (b, k) {
        ctx.fillStyle = k === 0 ? "#fff" : COLORS[i % 4];
        ctx.fillRect(b[0] * CS + 1, 30 + b[1] * CS + 1, CS - 2, CS - 2);
        if (k === 0) { ctx.fillStyle = COLORS[i % 4]; ctx.fillRect(b[0] * CS + 4, 30 + b[1] * CS + 4, CS - 8, CS - 8); }
      });
      ctx.globalAlpha = 1;
    });
    ctx.fillStyle = "#cfd8e3"; ctx.font = "bold 15px system-ui";
    ctx.fillText(info, 8, 20);
  }
  function step(snakes, food, eatFn) {
    snakes.forEach(function (s) {
      if (!s.alive) return;
      if (s.queue.length) { var d = s.queue.shift(); if (!opposite(d, s.dir)) s.dir = d; }
      var h = s.body[0], v = DIRS[s.dir];
      s.next = [h[0] + v[0], h[1] + v[1]];
    });
    snakes.forEach(function (s) {
      if (!s.alive) return;
      var n = s.next;
      var fi = food.findIndex(function (f) { return f[0] === n[0] && f[1] === n[1]; });
      s.body.unshift(n);
      if (fi >= 0) { food.splice(fi, 1); s.score += 10; eatFn(s); } else s.body.pop();
    });
    snakes.forEach(function (s) {
      if (!s.alive) return;
      var h = s.body[0];
      var dead = h[0] < 0 || h[1] < 0 || h[0] >= N || h[1] >= N;
      snakes.forEach(function (o) {
        o.body.forEach(function (b, k) { if ((o !== s || k > 0) && b[0] === h[0] && b[1] === h[1] && (o.alive || o !== s)) dead = true; });
      });
      if (dead) s.alive = false;
    });
  }
  function control(fn) {
    api.keys(function (k) { if (DIRS[k]) fn(k); });
    api.swipe(g.canvas, function (k) { if (DIRS[k]) fn(k); });
    api.pad([["left", "◀"], ["up", "▲"], ["down", "▼"], ["right", "▶"]], fn);
  }

  api.chooseMode({ solo: "Play alone", cpu: false, local: false, players: 4, min: 2 }).then(function (mode) {
    setupCanvas();
    if (mode.mode === "solo") return solo();
    battle(mode.net);
  });

  function solo() {
    var s = { body: [[12, 12], [11, 12], [10, 12]], dir: "right", queue: [], alive: true, score: 0 };
    var food = [freeCell([s], [])], t = 0, speed = 0.13;
    control(function (d) { if (s.queue.length < 3) s.queue.push(d); });
    api.status("Eat the red apples. Don't hit the walls or yourself.");
    api.loop(function (dt) {
      t += dt;
      if (t >= speed) {
        t = 0;
        step([s], food, function () { food.push(freeCell([s], food)); speed = Math.max(0.055, speed * 0.97); api.beep(700, 40); });
        if (!s.alive) { draw([s], food, "Score " + s.score); api.beep(150, 300); api.over({ score: s.score, text: "Length " + s.body.length }); return false; }
      }
      draw([s], food, "Score " + s.score + "   Length " + s.body.length);
    });
  }

  function battle(net) {
    var host = net.seat === 0, players = net.players.slice(), state = null;
    var starts = [[[3, 3], [2, 3], [1, 3]], [[20, 20], [21, 20], [22, 20]], [[20, 3], [20, 2], [20, 1]], [[3, 20], [3, 21], [3, 22]]];
    var sdirs = ["right", "left", "down", "up"];
    control(function (d) { if (host) push(0, d); else net.send({ dir: d }); });
    function push(seat, d) { var s = state && state.snakes[seat]; if (s && s.queue.length < 3) s.queue.push(d); }
    net.on(function (m) {
      if (m.type !== "msg") return;
      if (host && m.data.dir && DIRS[m.data.dir]) push(m.from, m.data.dir);
      if (!host && m.data.s) state = m.data.s;
    });
    function newRound() {
      state = { snakes: players.map(function (p, i) { return { body: starts[i].map(function (c) { return c.slice(); }), dir: sdirs[i], queue: [], alive: true, score: 0, name: p.name }; }),
        food: [], over: null, round: (state ? state.round + 1 : 1), wait: 3 };
      for (var k = 0; k < 4; k++) state.food.push(freeCell(state.snakes, state.food));
    }
    if (host) newRound();
    api.status(host ? "You are 🟢 green. Last snake alive wins!" : "You are " + ["🟢 green", "🔵 blue", "🟠 orange", "🩷 pink"][net.seat] + ". Last snake alive wins!");
    var t = 0, waitT = 0;
    api.loop(function (dt) {
      if (host) {
        t += dt;
        if (state.over != null) {
          waitT += dt;
          if (waitT > 4) { waitT = 0; newRound(); }
        } else if (state.wait > 0) {
          state.wait -= dt;
          if (t >= 0.12) { t = 0; net.send({ s: { snakes: state.snakes.map(function (s) { return { body: s.body, alive: s.alive, score: s.score, name: s.name, dir: s.dir, queue: [] }; }), food: state.food, over: null, round: state.round, wait: state.wait } }); }
        } else if (t >= 0.12) {
          t = 0;
          step(state.snakes, state.food, function () { state.food.push(freeCell(state.snakes, state.food)); });
          var alive = state.snakes.filter(function (s) { return s.alive; });
          if (alive.length <= 1) state.over = alive.length ? state.snakes.indexOf(alive[0]) : -1;
          net.send({ s: { snakes: state.snakes.map(function (s) { return { body: s.body, alive: s.alive, score: s.score, name: s.name, dir: s.dir, queue: [] }; }),
            food: state.food, over: state.over, round: state.round, wait: 0 } });
        }
      }
      if (!state) { ctx.fillStyle = "#10141c"; ctx.fillRect(0, 0, g.w, g.h); return; }
      var info = "Round " + state.round + "  " + state.snakes.map(function (s) { return s.name + ":" + s.score; }).join("  ");
      draw(state.snakes, state.food, info);
      if (state.wait > 0 && state.over == null) {
        ctx.fillStyle = "#fff"; ctx.font = "bold 40px system-ui"; ctx.textAlign = "center";
        ctx.fillText("Get ready… " + Math.ceil(state.wait), g.w / 2, g.h / 2); ctx.textAlign = "left";
      }
      if (state.over != null) {
        ctx.fillStyle = "rgba(0,0,0,.6)"; ctx.fillRect(0, g.h / 2 - 40, g.w, 80);
        ctx.fillStyle = "#fff"; ctx.font = "bold 24px system-ui"; ctx.textAlign = "center";
        ctx.fillText(state.over >= 0 ? state.snakes[state.over].name + " wins the round!" : "Nobody survived!", g.w / 2, g.h / 2 + 8);
        ctx.font = "14px system-ui"; ctx.fillText("Next round starting…", g.w / 2, g.h / 2 + 30); ctx.textAlign = "left";
      }
    });
  }
} });
