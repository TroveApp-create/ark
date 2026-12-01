// Picture Logic: the numbers give the lengths of filled runs in each row and column. Fill squares to match.
ArkGames.register("picture", { start: function (api) {
  var row = api.el("div", { "class": "g-row" });
  api.stage.appendChild(row);
  [[5, "5 × 5"], [8, "8 × 8"], [10, "10 × 10"]].forEach(function (s) { var b = api.el("button", { type: "button" }, s[1]); b.onclick = function () { row.remove(); play(s[0]); }; row.appendChild(b); });
  api.status("Choose a size.");
  function runs(a) { var out = [], n = 0; a.forEach(function (v) { if (v) n++; else if (n) { out.push(n); n = 0; } }); if (n) out.push(n); return out.length ? out : [0]; }
  function play(N) {
    // a random picture with some structure (mirror half the time)
    var sol = [], mirror = Math.random() < 0.5;
    for (var y = 0; y < N; y++) { sol.push([]); for (var x = 0; x < N; x++) sol[y].push(mirror && x >= N / 2 ? sol[y][N - 1 - x] : Math.random() < 0.58 ? 1 : 0); }
    var rowClues = sol.map(runs), colClues = [];
    for (x = 0; x < N; x++) colClues.push(runs(sol.map(function (r) { return r[x]; })));
    var cur = sol.map(function (r) { return r.map(function () { return 0; }); }); // 0 empty, 1 filled, 2 crossed
    var mode = 1, t0 = Date.now(), done = false, painting = null;
    var maxR = Math.max.apply(null, rowClues.map(function (c) { return c.length; })), maxC = Math.max.apply(null, colClues.map(function (c) { return c.length; }));
    var bar = api.el("div", { "class": "g-row" });
    var mb = api.el("button", { type: "button" }, "■ Fill");
    mb.onclick = function () { mode = mode === 1 ? 2 : 1; mb.textContent = mode === 1 ? "■ Fill" : "✕ Mark empty"; };
    bar.appendChild(mb); api.stage.appendChild(bar);
    var cols = maxR + N, box = api.el("div", { "class": "g-grid", style: "grid-template-columns:repeat(" + cols + ",1fr);width:min(100%," + cols * 40 + "px);margin:0 auto;gap:1px;touch-action:none" });
    api.stage.appendChild(box);
    var cellEls = [];
    for (var r = 0; r < maxC + N; r++) for (var c = 0; c < cols; c++) {
      var el;
      if (r < maxC && c < maxR) el = api.el("div", { style: "background:transparent" });
      else if (r < maxC) { var cc = colClues[c - maxR], v = cc[cc.length - maxC + r]; el = api.el("div", { "class": "g-cell", style: "background:#eef2f7;font-size:clamp(9px,2.6vw,15px);cursor:default" }, v != null ? v : ""); }
      else if (c < maxR) { var rc = rowClues[r - maxC], w = rc[rc.length - maxR + c]; el = api.el("div", { "class": "g-cell", style: "background:#eef2f7;font-size:clamp(9px,2.6vw,15px);cursor:default" }, w != null ? w : ""); }
      else {
        el = api.el("div", { "class": "g-cell", "data-x": c - maxR, "data-y": r - maxC, style: "background:#fff;border-radius:0;" + ((c - maxR) % 5 === 4 ? "border-right:2px solid #555;" : "") + ((r - maxC) % 5 === 4 ? "border-bottom:2px solid #555;" : "") });
        cellEls.push(el);
      }
      box.appendChild(el);
    }
    function at(e) { var p = e.touches ? e.touches[0] : e; var t = document.elementFromPoint(p.clientX, p.clientY); return t && t.dataset && t.dataset.x != null ? t : null; }
    function paint(t, value) { var x = +t.dataset.x, y = +t.dataset.y; if (cur[y][x] !== value) { cur[y][x] = value; draw(); check(); } }
    function begin(e) {
      var t = at(e); if (!t || done) return; e.preventDefault();
      var x = +t.dataset.x, y = +t.dataset.y, m = e.button === 2 ? 2 : mode;
      painting = cur[y][x] === m ? 0 : m; paint(t, painting); api.beep(450, 15);
    }
    api.listen(box, "mousedown", begin); api.listen(box, "touchstart", begin, { passive: false });
    api.listen(box, "mousemove", function (e) { if (painting != null) { var t = at(e); if (t) paint(t, painting); } });
    api.listen(box, "touchmove", function (e) { e.preventDefault(); if (painting != null) { var t = at(e); if (t) paint(t, painting); } }, { passive: false });
    api.listen(window, "mouseup", function () { painting = null; }); api.listen(window, "touchend", function () { painting = null; });
    api.listen(box, "contextmenu", function (e) { e.preventDefault(); });
    function draw() {
      cellEls.forEach(function (el) { var v = cur[+el.dataset.y][+el.dataset.x]; el.style.background = v === 1 ? "#2c3e50" : "#fff"; el.textContent = v === 2 ? "✕" : ""; el.style.color = "#c0392b"; });
    }
    function check() {
      var filled = cur.map(function (r) { return r.map(function (v) { return v === 1 ? 1 : 0; }); });
      var good = filled.every(function (r, y) { return runs(r).join() === rowClues[y].join(); });
      for (var x = 0; x < N && good; x++) if (runs(filled.map(function (r) { return r[x]; })).join() !== colClues[x].join()) good = false;
      if (good && !done) {
        done = true; var secs = Math.round((Date.now() - t0) / 1000);
        cellEls.forEach(function (el) { if (cur[+el.dataset.y][+el.dataset.x] === 1) el.style.background = "#27ae60"; });
        api.beep(990, 300);
        api.over({ title: "Picture complete!", score: Math.max(10, N * N * 12 - secs), text: N + "×" + N + " in " + secs + " seconds" });
      }
    }
    api.status("Fill squares to match every row and column. Drag to paint; right-click or ✕ mode marks empty.");
    draw();
  }
} });
