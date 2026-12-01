// Sudoku: every row, column and 3×3 box must contain 1–9 once. Puzzles are generated with one solution.
ArkGames.register("sudoku", { start: function (api) {
  var LEVELS = [["Easy", 40, 1000], ["Medium", 32, 2000], ["Hard", 27, 3000]];
  var row = api.el("div", { "class": "g-row" });
  api.stage.appendChild(row);
  LEVELS.forEach(function (l, i) { var b = api.el("button", { type: "button" }, l[0]); b.onclick = function () { row.remove(); api.status("Making a puzzle…"); setTimeout(function () { play(i); }, 30); }; row.appendChild(b); });
  api.status("Choose a difficulty.");

  function ok(g, i, v) {
    var r = Math.floor(i / 9), c = i % 9, br = r - r % 3, bc = c - c % 3;
    for (var k = 0; k < 9; k++) {
      if (g[r * 9 + k] === v || g[k * 9 + c] === v) return false;
      if (g[(br + Math.floor(k / 3)) * 9 + bc + k % 3] === v) return false;
    }
    return true;
  }
  function fill(g) {
    var i = g.indexOf(0);
    if (i < 0) return true;
    var nums = api.shuffle([1, 2, 3, 4, 5, 6, 7, 8, 9]);
    for (var k = 0; k < 9; k++) if (ok(g, i, nums[k])) { g[i] = nums[k]; if (fill(g)) return true; g[i] = 0; }
    return false;
  }
  function count(g, limit) { // number of solutions, stopping at limit
    var i = g.indexOf(0);
    if (i < 0) return 1;
    var total = 0;
    for (var v = 1; v <= 9 && total < limit; v++) if (ok(g, i, v)) { g[i] = v; total += count(g, limit - total); g[i] = 0; }
    return total;
  }
  function generate(clues) {
    var full = new Array(81).fill(0); fill(full);
    var puzzle = full.slice(), order = api.shuffle(Array.from({ length: 81 }, function (_, i) { return i; })), filled = 81;
    for (var k = 0; k < order.length && filled > clues; k++) {
      var i = order[k], keep = puzzle[i];
      puzzle[i] = 0;
      if (count(puzzle.slice(), 2) !== 1) puzzle[i] = keep; else filled--;
    }
    return { puzzle: puzzle, solution: full };
  }

  function play(li) {
    var gen = generate(LEVELS[li][1]), given = gen.puzzle.map(Boolean), cur = gen.puzzle.slice(), notes = cur.map(function () { return {}; });
    var sel = -1, noteMode = false, t0 = Date.now(), mistakes = 0, done = false;
    var box = api.el("div", { "class": "g-grid", style: "grid-template-columns:repeat(9,1fr);width:min(100%,470px);margin:0 auto;gap:1px;background:var(--ink)" });
    api.stage.appendChild(box);
    var cells = [];
    for (var i = 0; i < 81; i++) {
      var r = Math.floor(i / 9), c = i % 9;
      var el = api.el("button", { type: "button", "class": "g-cell", style: "border-radius:0;" + (c % 3 === 2 && c < 8 ? "border-right:3px solid #1d1d1b;" : "") + (r % 3 === 2 && r < 8 ? "border-bottom:3px solid #1d1d1b;" : "") });
      (function (k) { el.onclick = function () { sel = k; draw(); }; })(i);
      cells.push(el); box.appendChild(el);
    }
    var keys = api.el("div", { "class": "g-keys" });
    for (var n = 1; n <= 9; n++) (function (v) { var b = api.el("button", { type: "button" }, v); b.onclick = function () { put(v); }; keys.appendChild(b); })(n);
    var er = api.el("button", { type: "button", "class": "secondary" }, "⌫"); er.onclick = function () { put(0); }; keys.appendChild(er);
    var nb = api.el("button", { type: "button", "class": "secondary" }, "✏️ Notes off"); nb.onclick = function () { noteMode = !noteMode; nb.textContent = noteMode ? "✏️ Notes on" : "✏️ Notes off"; }; keys.appendChild(nb);
    var hb = api.el("button", { type: "button", "class": "secondary" }, "💡 Hint"); hb.onclick = hint; keys.appendChild(hb);
    api.stage.appendChild(keys);
    api.listen(window, "keydown", function (e) {
      if (e.target.tagName === "INPUT") return;
      if (e.key >= "1" && e.key <= "9") put(+e.key);
      else if (e.key === "Backspace" || e.key === "Delete" || e.key === "0") put(0);
      else if (e.key.indexOf("Arrow") === 0 && sel >= 0) {
        e.preventDefault();
        var d = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -9, ArrowDown: 9 }[e.key];
        sel = (sel + d + 81) % 81; draw();
      }
    });
    function put(v) {
      if (done || sel < 0 || given[sel]) return;
      if (noteMode && v) { notes[sel][v] = !notes[sel][v]; cur[sel] = 0; }
      else {
        cur[sel] = v; notes[sel] = {};
        if (v && v !== gen.solution[sel]) { mistakes++; api.beep(180, 120); } else if (v) api.beep(620, 25);
      }
      draw(); check();
    }
    function hint() {
      if (done) return;
      var empties = []; cur.forEach(function (v, i) { if (v !== gen.solution[i]) empties.push(i); });
      if (!empties.length) return;
      var i = sel >= 0 && cur[sel] !== gen.solution[sel] ? sel : empties[api.rnd(empties.length)];
      cur[i] = gen.solution[i]; given[i] = true; mistakes += 2; sel = i; draw(); check();
    }
    function check() {
      if (cur.every(function (v, i) { return v === gen.solution[i]; })) {
        done = true;
        var secs = Math.round((Date.now() - t0) / 1000);
        api.beep(990, 300);
        api.over({ title: "Solved!", score: Math.max(50, LEVELS[li][2] - secs - mistakes * 30), text: LEVELS[li][0] + " in " + Math.floor(secs / 60) + " min " + secs % 60 + " s, " + mistakes + " mistakes" });
      }
    }
    function draw() {
      var sv = sel >= 0 ? cur[sel] : 0;
      cells.forEach(function (el, i) {
        var r = Math.floor(i / 9), c = i % 9, sr = Math.floor(sel / 9), sc = sel % 9;
        var related = sel >= 0 && (r === sr || c === sc || (Math.floor(r / 3) === Math.floor(sr / 3) && Math.floor(c / 3) === Math.floor(sc / 3)));
        var wrong = cur[i] && cur[i] !== gen.solution[i];
        el.style.background = i === sel ? "#f9e79f" : (sv && cur[i] === sv) ? "#d6eaf8" : related ? "#eef2f7" : "#fff";
        el.style.color = wrong ? "#c0392b" : given[i] ? "#1d1d1b" : "#2e86de";
        if (cur[i]) { el.textContent = cur[i]; el.style.fontSize = ""; }
        else {
          var ns = Object.keys(notes[i]).filter(function (k) { return notes[i][k]; });
          el.textContent = ns.join(""); el.style.fontSize = "10px"; el.style.color = "#7f8c8d";
        }
      });
      api.status(LEVELS[li][0] + " · mistakes: " + mistakes + " · tap a square, then a number");
    }
    draw();
  }
} });
