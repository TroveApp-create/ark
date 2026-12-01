// Lanterns: tapping a lantern flips it and the four next to it. Put them all out. 10 levels.
ArkGames.register("lanterns", { start: function (api) {
  var N = 5, level = 0, total = 0, grid, moves, par;
  var info = api.el("p", { style: "text-align:center;font-weight:700;font-size:18px" });
  var box = api.el("div", { "class": "g-grid", style: "grid-template-columns:repeat(" + N + ",1fr);width:min(100%,400px);margin:0 auto;gap:8px;padding:10px;background:#1b2433" });
  api.stage.appendChild(info); api.stage.appendChild(box);
  var reset = api.el("button", { type: "button", "class": "g-undo" }, "↺ Restart level");
  api.stage.appendChild(reset);
  var start;
  function flip(g, k) { var x = k % N, y = Math.floor(k / N); [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]].forEach(function (d) { var nx = x + d[0], ny = y + d[1]; if (nx >= 0 && ny >= 0 && nx < N && ny < N) g[ny * N + nx] ^= 1; }); }
  function newLevel() {
    level++; moves = 0; par = 2 + level;
    grid = new Array(N * N).fill(0);
    var picked = api.shuffle(Array.from({ length: N * N }, function (_, i) { return i; })).slice(0, par);
    picked.forEach(function (k) { flip(grid, k); });
    if (grid.every(function (v) { return !v; })) { level--; return newLevel(); }
    start = grid.slice(); draw();
  }
  reset.onclick = function () { grid = start.slice(); total += moves; moves = 0; draw(); };
  function tap(k) {
    flip(grid, k); moves++; api.beep(grid[k] ? 700 : 400, 25); draw();
    if (grid.every(function (v) { return !v; })) {
      total += moves; api.beep(990, 150);
      if (level >= 10) { api.over({ title: "All lanterns out!", score: Math.max(10, 1000 - total * 5), text: total + " taps for 10 levels" }); return; }
      api.after(500, newLevel);
    }
  }
  function draw() {
    box.innerHTML = "";
    grid.forEach(function (v, k) {
      var el = api.el("button", { type: "button", "class": "g-cell", style: "border-radius:50%;font-size:clamp(20px,7vw,36px);background:" + (v ? "radial-gradient(#ffe08a,#e67e22)" : "#2c3a52") + ";box-shadow:" + (v ? "0 0 18px #f5b041" : "none") }, v ? "🏮" : "");
      el.onclick = function () { tap(k); };
      box.appendChild(el);
    });
    info.textContent = "Level " + level + " of 10 · taps " + moves + " (can be done in " + par + " or fewer)";
  }
  api.status("Each tap flips a lantern and the ones above, below, left and right. Make them all dark.");
  newLevel();
} });
