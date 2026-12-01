// Sea Battle: hide your fleet on a 10×10 sea, then take turns firing to sink the other fleet.
ArkGames.register("seabattle", { start: function (api) {
  var N = 10, SHIPS = [5, 4, 3, 3, 2];
  function place() {
    var grid = new Array(N * N).fill(-1), ships = [];
    SHIPS.forEach(function (len, id) {
      for (var tries = 0; tries < 1000; tries++) {
        var h = Math.random() < 0.5, x = api.rnd(h ? N - len + 1 : N), y = api.rnd(h ? N : N - len + 1), cells = [];
        for (var k = 0; k < len; k++) cells.push((y + (h ? 0 : k)) * N + x + (h ? k : 0));
        // keep ships from touching, so the fleet is easier to read
        var ok = cells.every(function (c) { var cx = c % N, cy = Math.floor(c / N);
          for (var dy = -1; dy <= 1; dy++) for (var dx = -1; dx <= 1; dx++) { var nx = cx + dx, ny = cy + dy; if (nx >= 0 && ny >= 0 && nx < N && ny < N && grid[ny * N + nx] >= 0) return false; } return true; });
        if (ok) { cells.forEach(function (c) { grid[c] = id; }); ships.push({ len: len, cells: cells, hits: 0 }); break; }
      }
    });
    return { grid: grid, ships: ships };
  }
  api.chooseMode({ local: false }).then(function (mode) {
    var net = mode.net, mine = place(), shotsAtMe = {}, shotsAtThem = {}, enemy = null, myTurn = false, over = false, ready = false, theyReady = false;
    var enemyName = net ? (net.players.filter(function (p) { return p.n !== net.seat; })[0] || {}).name || "Opponent" : "Computer";
    if (mode.mode === "cpu") enemy = place();
    var wrap = api.el("div", { style: "display:flex;flex-wrap:wrap;gap:16px;justify-content:center" });
    api.stage.appendChild(wrap);
    var tools = api.el("div", { "class": "g-row" });
    var shuffleB = api.el("button", { type: "button", "class": "secondary" }, "🔀 Move my ships"), readyB = api.el("button", { type: "button" }, "⚓ Ready — start!");
    tools.appendChild(shuffleB); tools.appendChild(readyB); api.stage.insertBefore(tools, wrap);
    shuffleB.onclick = function () { mine = place(); draw(); };
    readyB.onclick = function () {
      tools.remove(); ready = true;
      if (net) { net.send({ ready: true }); if (theyReady) begin(); else api.status("Waiting for " + api.esc(enemyName) + " to place their ships…"); }
      else begin();
    };
    function begin() { myTurn = !net || net.seat === 0; status(); draw(); }
    function status() {
      if (over) return;
      api.status(myTurn ? "<b>Your turn</b> — fire at the enemy waters." : (net ? "Waiting for " + api.esc(enemyName) + " to fire…" : "🤖 Computer is aiming…"));
    }
    function sunkCount(fleet) { return fleet.ships.filter(function (s) { return s.hits >= s.len; }).length; }
    function receive(i) { // the other side fires at my square i → result
      shotsAtMe[i] = true;
      var id = mine.grid[i], res = { res: i, hit: id >= 0, sunk: 0, lost: false };
      if (id >= 0) { var sh = mine.ships[id]; sh.hits++; if (sh.hits === sh.len) { res.sunk = sh.len; res.cells = sh.cells; } }
      res.lost = sunkCount(mine) === SHIPS.length;
      api.beep(res.hit ? 180 : 600, res.hit ? 200 : 50);
      return res;
    }
    function result(r) { // outcome of my shot
      shotsAtThem[r.res] = r.hit ? (r.sunk ? "sunk" : "hit") : "miss";
      if (r.sunk && r.cells) r.cells.forEach(function (c) { shotsAtThem[c] = "sunk"; });
      api.beep(r.hit ? 880 : 300, r.hit ? 160 : 40);
      if (r.lost) finish(true);
    }
    function finish(won) {
      over = true; draw();
      api.status("<b>" + (won ? "🎉 You sank the whole fleet!" : "💥 Your fleet was sunk.") + "</b> <button type=button class=g-again2>Play again</button>");
      api.root.querySelector(".g-again2").onclick = api.restart;
      if (won && !net) {
        var shots = Object.keys(shotsAtThem).length;
        api.over({ title: "Victory!", score: Math.max(10, 1000 - shots * 10), text: "Sank the fleet in " + shots + " shots" });
      }
    }
    function fire(i) {
      if (!ready || !myTurn || over || shotsAtThem[i]) return;
      myTurn = false;
      if (net) { shotsAtThem[i] = "…"; net.send({ shot: i }); draw(); status(); return; }
      // against the computer: resolve on its fleet
      var id = enemy.grid[i], r = { res: i, hit: id >= 0, sunk: 0 };
      if (id >= 0) { var sh = enemy.ships[id]; sh.hits++; if (sh.hits === sh.len) { r.sunk = sh.len; r.cells = sh.cells; } }
      r.lost = sunkCount(enemy) === SHIPS.length;
      result(r); draw();
      if (over) return;
      status();
      api.after(700, cpuTurn);
    }
    // computer: hunt on a checkerboard, then target around hits
    var targets = [];
    function cpuTurn() {
      var i;
      while (targets.length && shotsAtMe[targets[0]]) targets.shift();
      if (targets.length) i = targets.shift();
      else {
        var open = []; for (var k = 0; k < N * N; k++) if (!shotsAtMe[k] && ((k % N) + Math.floor(k / N)) % 2 === 0) open.push(k);
        if (!open.length) for (k = 0; k < N * N; k++) if (!shotsAtMe[k]) open.push(k);
        i = open[api.rnd(open.length)];
      }
      var r = receive(i);
      if (r.hit && !r.sunk) {
        var x = i % N, y = Math.floor(i / N);
        [[1, 0], [-1, 0], [0, 1], [0, -1]].forEach(function (d) { var nx = x + d[0], ny = y + d[1]; if (nx >= 0 && ny >= 0 && nx < N && ny < N && !shotsAtMe[ny * N + nx]) targets.unshift(ny * N + nx); });
      }
      if (r.sunk) targets = [];
      draw();
      if (r.lost) return finish(false);
      myTurn = true; status();
    }
    if (net) net.on(function (m) {
      if (m.type === "players" && m.players.some(function (p) { return !p.online; }) && !over) api.status("⚠️ " + api.esc(enemyName) + " left the game.");
      if (m.type !== "msg" || m.from === net.seat) return;
      var d = m.data;
      if (d.ready) { theyReady = true; if (ready) begin(); }
      if (d.shot != null) { var r = receive(d.shot); net.send(r); draw(); if (r.lost) finish(false); else { myTurn = true; status(); } }
      if (d.res != null) { result(d); draw(); }
    });
    function board(title, isEnemy) {
      var box = api.el("div", { style: "flex:1 1 280px;max-width:420px" });
      box.appendChild(api.el("h3", { style: "margin:4px 0;text-align:center" }, title));
      var g = api.el("div", { "class": "g-grid", style: "grid-template-columns:repeat(" + N + ",1fr);gap:1px;background:#1a5276" });
      for (var i = 0; i < N * N; i++) {
        var c = api.el("button", { type: "button", "class": "g-cell", style: "border-radius:0;font-size:clamp(10px,3vw,18px)" });
        if (isEnemy) {
          var st = shotsAtThem[i];
          c.style.background = st === "sunk" ? "#922b21" : st === "hit" ? "#e74c3c" : st === "miss" ? "#aed6f1" : "#2e86c1";
          c.textContent = st === "miss" ? "•" : st === "hit" || st === "sunk" ? "✸" : st === "…" ? "…" : "";
          (function (i) { c.onclick = function () { fire(i); }; })(i);
          if (!myTurn || over || !ready) c.style.cursor = "default";
        } else {
          var ship = mine.grid[i] >= 0, shot = shotsAtMe[i];
          c.style.background = ship ? (shot ? "#e74c3c" : "#7f8c8d") : shot ? "#aed6f1" : "#2e86c1";
          c.textContent = shot ? (ship ? "✸" : "•") : ""; c.style.cursor = "default";
        }
        g.appendChild(c);
      }
      box.appendChild(g);
      if (isEnemy) box.appendChild(api.el("p", { "class": "meta", style: "text-align:center;margin:4px" }, "Ships sunk: " + Object.keys(shotsAtThem).filter(function (k) { return shotsAtThem[k] === "sunk"; }).length + " squares of " + SHIPS.reduce(function (a, b) { return a + b; }, 0)));
      return box;
    }
    function draw() {
      wrap.innerHTML = "";
      wrap.appendChild(board("🎯 Enemy waters", true));
      wrap.appendChild(board("⚓ Your fleet", false));
    }
    api.status("Place your fleet (🔀 to move the ships), then press Ready. Ships: 5, 4, 3, 3 and 2 squares.");
    draw();
  });
} });
