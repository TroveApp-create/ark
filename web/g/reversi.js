// Reversi: place a disc so it traps a line of your opponent's discs; they flip to your color.
ArkGames.register("reversi", { start: function (api) {
  var N = 8, DIRS = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]];
  var WEIGHT = [100, -20, 10, 5, 5, 10, -20, 100, -20, -50, -2, -2, -2, -2, -50, -20, 10, -2, 1, 1, 1, 1, -2, 10, 5, -2, 1, 0, 0, 1, -2, 5,
    5, -2, 1, 0, 0, 1, -2, 5, 10, -2, 1, 1, 1, 1, -2, 10, -20, -50, -2, -2, -2, -2, -50, -20, 100, -20, 10, 5, 5, 10, -20, 100];
  function flips(b, i, p) {
    if (b[i] != null) return [];
    var x = i % N, y = Math.floor(i / N), out = [];
    DIRS.forEach(function (d) {
      var line = [], nx = x + d[0], ny = y + d[1];
      while (nx >= 0 && ny >= 0 && nx < N && ny < N && b[ny * N + nx] === 1 - p) { line.push(ny * N + nx); nx += d[0]; ny += d[1]; }
      if (line.length && nx >= 0 && ny >= 0 && nx < N && ny < N && b[ny * N + nx] === p) out = out.concat(line);
    });
    return out;
  }
  function legal(b, p) { var m = []; for (var i = 0; i < N * N; i++) if (flips(b, i, p).length) m.push(i); return m; }
  function count(b, p) { return b.filter(function (v) { return v === p; }).length; }
  var def = {
    levels: ["Easy", "Normal", "Hard"], colors: ["⚫ black", "⚪ white"],
    init: function () { var b = new Array(N * N).fill(null); b[27] = 1; b[36] = 1; b[28] = 0; b[35] = 0; return { b: b, t: 0 }; },
    turn: function (s) { return s.t; },
    moves: function (s) { var m = legal(s.b, s.t); return m.length ? m : (legal(s.b, 1 - s.t).length ? ["pass"] : []); },
    apply: function (s, m) {
      if (m === "pass") return { b: s.b, t: 1 - s.t };
      var b = s.b.slice(); flips(b, m, s.t).forEach(function (i) { b[i] = s.t; }); b[m] = s.t; return { b: b, t: 1 - s.t };
    },
    result: function (s) {
      if (legal(s.b, 0).length || legal(s.b, 1).length) return null;
      var a = count(s.b, 0), w = count(s.b, 1); return a > w ? 0 : w > a ? 1 : "draw";
    },
    ai: function (s, level) {
      var ms = def.moves(s);
      if (level === 0) return ms[api.rnd(ms.length)];
      return ArkGames.util.search(def, s, level === 1 ? 2 : 4, function (st, me) {
        var sc = 0; st.b.forEach(function (v, i) { if (v === me) sc += WEIGHT[i]; else if (v != null) sc -= WEIGHT[i]; });
        return sc + 3 * (legal(st.b, me).length - legal(st.b, 1 - me).length);
      });
    },
    render: function (s, ui) {
      ui.el.innerHTML = "";
      var hints = ui.canMove ? legal(s.b, s.t) : [];
      if (ui.canMove && !hints.length && def.moves(s)[0] === "pass") {
        var pb = api.el("button", { type: "button" }, "No moves — pass"); pb.onclick = function () { ui.move("pass"); }; ui.el.appendChild(pb);
      }
      ui.el.appendChild(api.el("p", { style: "font-weight:700;margin:0" }, "⚫ " + count(s.b, 0) + "  ·  ⚪ " + count(s.b, 1)));
      var box = api.el("div", { "class": "g-grid", style: "grid-template-columns:repeat(8,1fr);width:min(100%,480px);gap:2px;padding:4px;background:#145a32" });
      s.b.forEach(function (v, i) {
        var c = api.el("button", { type: "button", "class": "g-cell" + (hints.indexOf(i) >= 0 ? " hint" : "") + (i === ui.last ? " last" : ""), style: "background:#1e8449;border-radius:2px" });
        if (v != null) c.innerHTML = '<span style="display:block;width:82%;height:82%;border-radius:50%;background:' + (v === 0 ? "#1d1d1b" : "#f8f9f9") + ';box-shadow:0 2px 3px #0006"></span>';
        c.onclick = function () { if (ui.canMove) ui.move(i); };
        box.appendChild(c);
      });
      ui.el.appendChild(box);
    }
  };
  api.board(def);
} });
