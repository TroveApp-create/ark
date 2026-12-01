// Merge: slide all tiles; two equal tiles that meet merge and double. A 5×5 board.
ArkGames.register("merge", { start: function (api) {
  var N = 5, grid, score = 0, best = 0, over = false, moves = 0;
  var COLORS = { 2: "#eee4da", 4: "#ede0c8", 8: "#f2b179", 16: "#f59563", 32: "#f67c5f", 64: "#f65e3b", 128: "#edcf72", 256: "#edcc61",
    512: "#edc850", 1024: "#edc53f", 2048: "#edc22e", 4096: "#3c3a32", 8192: "#2c3e50" };
  var box = api.el("div", { "class": "g-grid", style: "grid-template-columns:repeat(" + N + ",1fr);width:min(100%,460px);margin:0 auto;padding:8px;gap:8px;background:#bbada0" });
  api.stage.appendChild(box);
  var info = api.el("p", { style: "text-align:center;font-size:20px;font-weight:700" });
  api.stage.insertBefore(info, box);
  function empty() { var e = []; grid.forEach(function (r, y) { r.forEach(function (v, x) { if (!v) e.push([x, y]); }); }); return e; }
  function add() { var e = empty(); if (!e.length) return; var c = e[api.rnd(e.length)]; grid[c[1]][c[0]] = Math.random() < 0.9 ? 2 : 4; }
  function reset() { grid = []; for (var y = 0; y < N; y++) grid.push(new Array(N).fill(0)); add(); add(); add(); }
  function slideRow(row) {
    var vals = row.filter(Boolean), out = [], gained = 0;
    for (var i = 0; i < vals.length; i++) {
      if (vals[i] === vals[i + 1]) { out.push(vals[i] * 2); gained += vals[i] * 2; i++; } else out.push(vals[i]);
    }
    while (out.length < N) out.push(0);
    return { row: out, gained: gained };
  }
  function move(dir) {
    if (over) return;
    var changed = false;
    for (var i = 0; i < N; i++) {
      var line = [];
      for (var j = 0; j < N; j++) {
        var x = dir === "left" ? j : dir === "right" ? N - 1 - j : i, y = dir === "up" ? j : dir === "down" ? N - 1 - j : i;
        line.push(grid[y][x]);
      }
      var r = slideRow(line); score += r.gained;
      for (j = 0; j < N; j++) {
        x = dir === "left" ? j : dir === "right" ? N - 1 - j : i; y = dir === "up" ? j : dir === "down" ? N - 1 - j : i;
        if (grid[y][x] !== r.row[j]) changed = true;
        grid[y][x] = r.row[j];
      }
    }
    if (!changed) return;
    moves++; add(); api.beep(400, 20);
    if (!canMove()) { over = true; draw(); api.over({ score: score, text: "Biggest tile: " + best }); return; }
    draw();
  }
  function canMove() {
    if (empty().length) return true;
    for (var y = 0; y < N; y++) for (var x = 0; x < N; x++) if ((x + 1 < N && grid[y][x] === grid[y][x + 1]) || (y + 1 < N && grid[y][x] === grid[y + 1][x])) return true;
    return false;
  }
  function draw() {
    best = 0; box.innerHTML = "";
    grid.forEach(function (r) { r.forEach(function (v) {
      best = Math.max(best, v);
      var c = api.el("div", { "class": "g-cell", style: "background:" + (v ? COLORS[v] || "#1d1d1b" : "#cdc1b4") + ";color:" + (v > 4 ? "#fff" : "#776e65") + ";font-size:" + (v >= 1024 ? "clamp(14px,4vw,22px)" : "clamp(18px,5vw,30px)") + ";cursor:default;border-radius:8px" }, v || "");
      box.appendChild(c);
    }); });
    info.textContent = "Score " + score + "  ·  Biggest " + best;
  }
  api.keys(function (k) { if (k !== "action") move(k); });
  api.swipe(box, function (k) { if (k !== "tap") move(k); });
  api.status("Swipe or use the arrow keys. Equal tiles merge into one. Reach 2048 — then keep going!");
  reset(); draw();
} });
