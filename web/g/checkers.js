// Checkers (draughts, 8×8): move diagonally forward; jumps are compulsory and can chain; reach the far row to crown a king.
ArkGames.register("checkers", { start: function (api) {
  var N = 8;
  // board cells: null | {p: 0|1, k: bool}. Player 0 (red) starts at the bottom and moves up.
  function init() {
    var b = new Array(64).fill(null);
    for (var y = 0; y < 8; y++) for (var x = 0; x < 8; x++) if ((x + y) % 2 === 1) {
      if (y < 3) b[y * 8 + x] = { p: 1, k: false }; else if (y > 4) b[y * 8 + x] = { p: 0, k: false };
    }
    return { b: b, t: 0, quiet: 0 };
  }
  function dirs(piece) { return piece.k ? [[1, 1], [-1, 1], [1, -1], [-1, -1]] : piece.p === 0 ? [[1, -1], [-1, -1]] : [[1, 1], [-1, 1]]; }
  function jumps(b, from, piece, path, out) {
    var x = from % 8, y = Math.floor(from / 8), found = false;
    dirs(piece).forEach(function (d) {
      var mx = x + d[0], my = y + d[1], tx = x + 2 * d[0], ty = y + 2 * d[1];
      if (tx < 0 || ty < 0 || tx > 7 || ty > 7) return;
      var mid = b[my * 8 + mx], to = ty * 8 + tx;
      if (mid && mid.p !== piece.p && !b[to]) {
        found = true;
        var nb = b.slice(); nb[from] = null; nb[my * 8 + mx] = null;
        var crowned = !piece.k && (ty === 0 || ty === 7);
        var np = { p: piece.p, k: piece.k || crowned }; nb[to] = np;
        if (crowned) out.push(path.concat([to])); else jumps(nb, to, np, path.concat([to]), out);
      }
    });
    if (!found && path.length > 1) out.push(path);
  }
  function moves(s) {
    var caps = [], steps = [];
    s.b.forEach(function (pc, i) {
      if (!pc || pc.p !== s.t) return;
      jumps(s.b, i, pc, [i], caps);
      var x = i % 8, y = Math.floor(i / 8);
      dirs(pc).forEach(function (d) { var nx = x + d[0], ny = y + d[1]; if (nx >= 0 && ny >= 0 && nx < 8 && ny < 8 && !s.b[ny * 8 + nx]) steps.push([i, ny * 8 + nx]); });
    });
    return caps.length ? caps : steps;
  }
  function apply(s, m) {
    var b = s.b.slice(), pc = b[m[0]], captured = false;
    b[m[0]] = null;
    for (var i = 1; i < m.length; i++) {
      var a = m[i - 1], c = m[i];
      if (Math.abs((c % 8) - (a % 8)) === 2) { b[(a + c) / 2] = null; captured = true; }
    }
    var end = m[m.length - 1], ey = Math.floor(end / 8);
    b[end] = { p: pc.p, k: pc.k || ey === 0 || ey === 7 };
    return { b: b, t: 1 - s.t, quiet: captured ? 0 : s.quiet + 1 };
  }
  var def = {
    levels: ["Easy", "Normal", "Hard"], colors: ["🔴 red", "⚪ white"],
    init: init, turn: function (s) { return s.t; }, moves: moves, apply: apply,
    result: function (s) {
      if (s.quiet >= 80) return "draw";
      return moves(s).length ? null : 1 - s.t;
    },
    ai: function (s, level) {
      return ArkGames.util.search(def, s, [1, 4, 6][level], function (st, me) {
        var sc = 0;
        st.b.forEach(function (pc, i) {
          if (!pc) return; var y = Math.floor(i / 8), v = pc.k ? 30 : 10 + (pc.p === 0 ? 7 - y : y) * 0.5;
          var x = i % 8; if (x > 1 && x < 6 && y > 1 && y < 6) v += 1;
          sc += pc.p === me ? v : -v;
        });
        return sc;
      });
    },
    render: function (s, ui) {
      var sel = ui.el._sel, mv = ui.canMove ? moves(s) : [];
      if (sel != null && !mv.some(function (m) { return m[0] === sel; })) sel = ui.el._sel = null;
      ui.el.innerHTML = "";
      var box = api.el("div", { "class": "g-grid", style: "grid-template-columns:repeat(8,1fr);width:min(100%,480px);gap:0;padding:4px;background:#5d4037" });
      var targets = {};
      mv.forEach(function (m) { if (m[0] === sel) targets[m[m.length - 1]] = m; });
      var movable = {}; mv.forEach(function (m) { movable[m[0]] = 1; });
      var lastSet = ui.last ? ui.last : [];
      for (var r = 0; r < 8; r++) for (var c = 0; c < 8; c++) {
        var i = ui.flip ? (7 - r) * 8 + (7 - c) : r * 8 + c, dark = (i % 8 + Math.floor(i / 8)) % 2 === 1, pc = s.b[i];
        var cell = api.el("button", { type: "button", "class": "g-cell" + (targets[i] ? " hint" : "") + (i === sel ? " sel" : "") + (lastSet.indexOf(i) >= 0 ? " last" : ""),
          style: "border-radius:0;background:" + (dark ? "#8d6e63" : "#f3e5ab") + (movable[i] && ui.canMove && i !== sel ? ";box-shadow:inset 0 0 0 2px #f1c40f88" : "") });
        if (pc) cell.innerHTML = '<span style="display:flex;align-items:center;justify-content:center;width:80%;height:80%;border-radius:50%;background:' + (pc.p === 0 ? "#c0392b" : "#f8f9f9") +
          ";color:" + (pc.p === 0 ? "#fff" : "#7f8c8d") + ';box-shadow:0 3px 0 #0005;font-size:clamp(12px,4vw,22px)">' + (pc.k ? "♛" : "") + "</span>";
        (function (i) {
          cell.onclick = function () {
            if (!ui.canMove) return;
            if (targets[i]) { ui.el._sel = null; ui.move(targets[i]); return; }
            if (movable[i]) { ui.el._sel = i; def.render(s, ui); }
          };
        })(i);
        box.appendChild(cell);
      }
      ui.el.appendChild(box);
      ui.el.appendChild(api.el("p", { "class": "meta", style: "margin:0" }, "Tap a piece, then a green dot. Jumping is compulsory — a multi-jump goes straight to its last square."));
    }
  };
  api.board(def);
} });
