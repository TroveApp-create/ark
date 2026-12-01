// Slide Puzzle: slide tiles into the empty space until they are in order.
ArkGames.register("slide", { start: function (api) {
  var row = api.el("div", { "class": "g-row" });
  api.stage.appendChild(row);
  [3, 4, 5].forEach(function (n) { var b = api.el("button", { type: "button" }, n + " × " + n); b.onclick = function () { row.remove(); play(n); }; row.appendChild(b); });
  api.status("Choose a size. 4 × 4 is the classic.");
  function play(N) {
    var tiles = [], blank, moves = 0, t0 = Date.now(), done = false;
    for (var i = 0; i < N * N; i++) tiles.push((i + 1) % (N * N));
    blank = N * N - 1;
    function nbrs(k) { var x = k % N, y = Math.floor(k / N), o = []; if (x > 0) o.push(k - 1); if (x < N - 1) o.push(k + 1); if (y > 0) o.push(k - N); if (y < N - 1) o.push(k + N); return o; }
    var prev = -1;
    for (i = 0; i < N * N * 40; i++) { var opts = nbrs(blank).filter(function (k) { return k !== prev; }); var k = opts[api.rnd(opts.length)]; tiles[blank] = tiles[k]; tiles[k] = 0; prev = blank; blank = k; }
    var box = api.el("div", { "class": "g-grid", style: "grid-template-columns:repeat(" + N + ",1fr);width:min(100%,420px);margin:0 auto;gap:6px;padding:6px;background:#5d4630" });
    api.stage.appendChild(box);
    function tap(k) {
      if (done) return;
      var x = k % N, y = Math.floor(k / N), bx = blank % N, by = Math.floor(blank / N);
      if (x !== bx && y !== by) return;
      var step = x === bx ? (y < by ? -N : N) : (x < bx ? -1 : 1);
      while (blank !== k) { tiles[blank] = tiles[blank + step]; tiles[blank + step] = 0; blank += step; moves++; }
      api.beep(500, 15); draw();
      if (tiles.every(function (v, i) { return v === (i + 1) % (N * N); })) {
        done = true; var secs = Math.round((Date.now() - t0) / 1000);
        api.over({ title: "Solved!", score: Math.max(10, N * N * 100 - moves * 2 - secs), text: moves + " moves in " + secs + " seconds (" + N + "×" + N + ")" });
      }
    }
    function draw() {
      box.innerHTML = "";
      tiles.forEach(function (v, k) {
        var right = v === (k + 1) % (N * N);
        var el = api.el("button", { type: "button", "class": "g-cell", style: v ? "background:" + (right ? "#f5cba7" : "#e3c08d") + ";font-size:clamp(18px,6vw," + (N > 4 ? 26 : 34) + "px);border-radius:8px" : "background:transparent;cursor:default" }, v || "");
        el.onclick = function () { tap(k); };
        box.appendChild(el);
      });
      api.status("Moves: " + moves + " — tap a tile in line with the gap");
    }
    api.keys(function (d) { // arrow moves the tile next to the gap into it
      var bx = blank % N, by = Math.floor(blank / N);
      var k = d === "left" && bx < N - 1 ? blank + 1 : d === "right" && bx > 0 ? blank - 1 : d === "up" && by < N - 1 ? blank + N : d === "down" && by > 0 ? blank - N : -1;
      if (k >= 0) tap(k);
    });
    draw();
  }
} });
