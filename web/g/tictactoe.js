// Noughts & Crosses: three in a row on a 3×3 grid.
ArkGames.register("tictactoe", { start: function (api) {
  var LINES = [[0, 1, 2], [3, 4, 5], [6, 7, 8], [0, 3, 6], [1, 4, 7], [2, 5, 8], [0, 4, 8], [2, 4, 6]];
  var def = {
    levels: ["Easy", "Normal", "Unbeatable"], colors: ["✕", "◯"],
    init: function () { return { b: [null, null, null, null, null, null, null, null, null], t: 0 }; },
    turn: function (s) { return s.t; },
    moves: function (s) { var m = []; s.b.forEach(function (v, i) { if (v == null) m.push(i); }); return m; },
    apply: function (s, m) { var b = s.b.slice(); b[m] = s.t; return { b: b, t: 1 - s.t }; },
    result: function (s) {
      for (var i = 0; i < 8; i++) { var l = LINES[i]; if (s.b[l[0]] != null && s.b[l[0]] === s.b[l[1]] && s.b[l[1]] === s.b[l[2]]) return s.b[l[0]]; }
      return s.b.every(function (v) { return v != null; }) ? "draw" : null;
    },
    ai: function (s, level) {
      if (level === 0 && Math.random() < 0.6) { var ms = def.moves(s); return ms[api.rnd(ms.length)]; }
      return ArkGames.util.search(def, s, level === 2 ? 9 : 2, function () { return 0; });
    },
    render: function (s, ui) {
      var winLine = LINES.filter(function (l) { return s.b[l[0]] != null && s.b[l[0]] === s.b[l[1]] && s.b[l[1]] === s.b[l[2]]; })[0] || [];
      ui.el.innerHTML = "";
      var box = api.el("div", { "class": "g-grid", style: "grid-template-columns:repeat(3,1fr);width:min(100%,360px);gap:8px;padding:8px;background:#2c3e50" });
      s.b.forEach(function (v, i) {
        var c = api.el("button", { type: "button", "class": "g-cell" + (i === ui.last ? " last" : ""), style: "font-size:clamp(40px,14vw,80px);color:" + (v === 0 ? "#c0392b" : "#2e86de") + (winLine.indexOf(i) >= 0 ? ";background:#f9e79f" : "") }, v == null ? "" : v === 0 ? "✕" : "◯");
        c.onclick = function () { if (ui.canMove && v == null) ui.move(i); };
        box.appendChild(c);
      });
      ui.el.appendChild(box);
    }
  };
  api.board(def);
} });
