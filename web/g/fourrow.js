// Four in a Row: drop discs into a 7×6 frame; first to line up four (any direction) wins.
ArkGames.register("fourrow", { start: function (api) {
  var C = 7, R = 6;
  function lines(b, fn) { // call fn for every window of 4 cells
    for (var r = 0; r < R; r++) for (var c = 0; c < C; c++) [[0, 1], [1, 0], [1, 1], [1, -1]].forEach(function (d) {
      var cells = []; for (var k = 0; k < 4; k++) { var rr = r + d[0] * k, cc = c + d[1] * k; if (rr < 0 || rr >= R || cc < 0 || cc >= C) return; cells.push(rr * C + cc); }
      fn(cells);
    });
  }
  var def = {
    levels: ["Easy", "Normal", "Hard"], colors: ["🔴 red", "🟡 yellow"],
    init: function () { return { b: new Array(C * R).fill(null), t: 0, n: 0 }; },
    turn: function (s) { return s.t; },
    moves: function (s) { var m = []; for (var c = 0; c < C; c++) if (s.b[c] == null) m.push(c); return m; },
    apply: function (s, c) { var b = s.b.slice(); for (var r = R - 1; r >= 0; r--) if (b[r * C + c] == null) { b[r * C + c] = s.t; break; } return { b: b, t: 1 - s.t, n: s.n + 1 }; },
    result: function (s) {
      var w = null; lines(s.b, function (l) { if (w == null && s.b[l[0]] != null && l.every(function (i) { return s.b[i] === s.b[l[0]]; })) w = s.b[l[0]]; });
      return w != null ? w : s.n >= C * R ? "draw" : null;
    },
    ai: function (s, level) {
      return ArkGames.util.search(def, s, [1, 4, 6][level], function (st, me) {
        var score = 0;
        lines(st.b, function (l) {
          var mine = 0, theirs = 0; l.forEach(function (i) { if (st.b[i] === me) mine++; else if (st.b[i] != null) theirs++; });
          if (!theirs) score += [0, 1, 6, 40][mine] || 0; if (!mine) score -= [0, 1, 7, 50][theirs] || 0;
        });
        for (var r = 0; r < R; r++) { var v = st.b[r * C + 3]; if (v === me) score += 3; else if (v != null) score -= 3; }
        return score;
      }, function (st, ms) { return ms.sort(function (a, b) { return Math.abs(a - 3) - Math.abs(b - 3); }); });
    },
    render: function (s, ui) {
      ui.el.innerHTML = "";
      var box = api.el("div", { "class": "g-grid", style: "grid-template-columns:repeat(" + C + ",1fr);width:min(100%,490px);gap:6px;padding:10px;background:#1f4e9c;border-radius:14px" });
      var lastCell = -1;
      if (ui.last != null) for (var r = 0; r < R; r++) if (s.b[r * C + ui.last] != null) { lastCell = r * C + ui.last; break; }
      s.b.forEach(function (v, i) {
        var cell = api.el("button", { type: "button", "class": "g-cell", style: "border-radius:50%;background:" + (v === 0 ? "#e74c3c" : v === 1 ? "#f1c40f" : "#0d2a57") + (i === lastCell ? ";box-shadow:0 0 0 3px #fff inset" : "") });
        cell.onclick = function () { if (ui.canMove && s.b[i % C] == null) ui.move(i % C); };
        box.appendChild(cell);
      });
      ui.el.appendChild(box);
    }
  };
  api.board(def);
} });
