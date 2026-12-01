// Block Fit: drag shapes onto a 9×9 board. Fill a row, column or 3×3 box to clear it.
ArkGames.register("blockfit", { start: function (api) {
  var N = 9, CS = 46, OX = 18, OY = 14, TRAY = OY + N * CS + 24;
  var W = OX * 2 + N * CS, H = TRAY + 150;
  var g = api.canvas(W, H), ctx = g.ctx;
  var SHAPES = [
    [[0, 0]], [[0, 0], [1, 0]], [[0, 0], [0, 1]], [[0, 0], [1, 0], [2, 0]], [[0, 0], [0, 1], [0, 2]],
    [[0, 0], [1, 0], [2, 0], [3, 0]], [[0, 0], [0, 1], [0, 2], [0, 3]], [[0, 0], [1, 0], [0, 1], [1, 1]],
    [[0, 0], [1, 0], [2, 0], [0, 1], [1, 1], [2, 1], [0, 2], [1, 2], [2, 2]], [[0, 0], [0, 1], [1, 1]], [[1, 0], [0, 1], [1, 1]],
    [[0, 0], [1, 0], [0, 1]], [[0, 0], [1, 0], [1, 1]], [[0, 0], [1, 0], [2, 0], [1, 1]], [[1, 0], [0, 1], [1, 1], [2, 1]],
    [[0, 0], [0, 1], [0, 2], [1, 2]], [[0, 0], [1, 0], [2, 0], [2, 1]], [[0, 0], [1, 1]], [[0, 0], [1, 0], [2, 0], [3, 0], [4, 0]],
    [[0, 0], [1, 1], [2, 2]], [[0, 0], [0, 1], [0, 2], [1, 0], [2, 0]]
  ];
  var COLORS = ["#e74c3c", "#3498db", "#2ecc71", "#f39c12", "#9b59b6", "#1abc9c", "#e84393"];
  var board = [], tray = [], score = 0, combo = 0, drag = null, over = false, flashCells = [], flashT = 0;
  for (var y = 0; y < N; y++) board.push(new Array(N).fill(null));
  function deal() { tray = [0, 1, 2].map(function () { return { cells: SHAPES[api.rnd(SHAPES.length)], color: COLORS[api.rnd(COLORS.length)] }; }); }
  function fits(cells, bx, by) { return cells.every(function (c) { var x = bx + c[0], y = by + c[1]; return x >= 0 && y >= 0 && x < N && y < N && !board[y][x]; }); }
  function canPlace(p) { for (var y = 0; y < N; y++) for (var x = 0; x < N; x++) if (fits(p.cells, x, y)) return true; return false; }
  function size(p) { var w = 0, h = 0; p.cells.forEach(function (c) { w = Math.max(w, c[0] + 1); h = Math.max(h, c[1] + 1); }); return [w, h]; }
  function slotX(i) { return OX + i * (N * CS / 3) + (N * CS / 6); }
  function place(p, bx, by) {
    p.cells.forEach(function (c) { board[by + c[1]][bx + c[0]] = p.color; });
    score += p.cells.length;
    var clear = [];
    for (var y = 0; y < N; y++) if (board[y].every(Boolean)) for (var x = 0; x < N; x++) clear.push([x, y]);
    for (x = 0; x < N; x++) if (board.every(function (r) { return r[x]; })) for (y = 0; y < N; y++) clear.push([x, y]);
    for (var b = 0; b < 9; b++) {
      var cx = (b % 3) * 3, cy = Math.floor(b / 3) * 3, full = true;
      for (var k = 0; k < 9; k++) if (!board[cy + Math.floor(k / 3)][cx + k % 3]) full = false;
      if (full) for (k = 0; k < 9; k++) clear.push([cx + k % 3, cy + Math.floor(k / 3)]);
    }
    var groups = 0, seen = {};
    clear.forEach(function (c) { if (!seen[c]) { seen[c] = 1; groups++; } });
    if (clear.length) {
      combo++; var lines = Math.round(clear.length / 9) || 1;
      score += 10 * lines * lines * combo; flashCells = clear.slice(); flashT = 0.25;
      clear.forEach(function (c) { board[c[1]][c[0]] = null; });
      api.beep(700 + combo * 60, 90);
    } else { combo = 0; api.beep(330, 25); }
  }
  function boardCell(px, py) { return [Math.round((px - OX) / CS), Math.round((py - OY) / CS)]; }
  function down(e) {
    if (over) return;
    var p = g.pos(e);
    if (p.y < TRAY - 10) return;
    var i = Math.floor((p.x - OX) / (N * CS / 3));
    if (i < 0 || i > 2 || !tray[i]) return;
    drag = { i: i, x: p.x, y: p.y };
  }
  function move(e) { if (!drag) return; var p = g.pos(e); drag.x = p.x; drag.y = p.y; }
  function up() {
    if (!drag) return;
    var p = tray[drag.i], s = size(p), at = target(p, s);
    if (at && fits(p.cells, at[0], at[1])) {
      place(p, at[0], at[1]); tray[drag.i] = null;
      if (tray.every(function (t) { return !t; })) deal();
      if (!tray.some(function (t) { return t && canPlace(t); })) { over = true; draw(); api.beep(150, 300); api.over({ score: score }); }
    }
    drag = null;
  }
  function target(p, s) { // piece is drawn above the finger so it isn't hidden
    var px = drag.x - s[0] * CS / 2, py = drag.y - s[1] * CS - 40;
    var c = boardCell(px, py);
    return c;
  }
  api.listen(g.canvas, "pointerdown", function (e) { g.canvas.setPointerCapture(e.pointerId); down(e); });
  api.listen(g.canvas, "pointermove", move);
  api.listen(g.canvas, "pointerup", up);
  api.status("Drag the shapes onto the board. Full rows, columns and 3×3 boxes clear.");
  deal();
  function block(x, y, s, color, alpha) {
    ctx.globalAlpha = alpha || 1; ctx.fillStyle = color; ctx.fillRect(x + 1, y + 1, s - 2, s - 2);
    ctx.fillStyle = "rgba(255,255,255,.22)"; ctx.fillRect(x + 1, y + 1, s - 2, s / 6); ctx.globalAlpha = 1;
  }
  function draw() {
    ctx.fillStyle = "#10141c"; ctx.fillRect(0, 0, W, H);
    for (var y = 0; y < N; y++) for (var x = 0; x < N; x++) {
      var shade = ((Math.floor(x / 3) + Math.floor(y / 3)) % 2) ? "#1b2433" : "#212c3e";
      ctx.fillStyle = shade; ctx.fillRect(OX + x * CS, OY + y * CS, CS - 1, CS - 1);
      if (board[y][x]) block(OX + x * CS, OY + y * CS, CS, board[y][x]);
    }
    if (flashT > 0) flashCells.forEach(function (c) { ctx.fillStyle = "rgba(255,255,255," + flashT * 3 + ")"; ctx.fillRect(OX + c[0] * CS, OY + c[1] * CS, CS - 1, CS - 1); });
    if (drag) {
      var p = tray[drag.i], s = size(p), at = target(p, s);
      if (at && fits(p.cells, at[0], at[1])) p.cells.forEach(function (c) { block(OX + (at[0] + c[0]) * CS, OY + (at[1] + c[1]) * CS, CS, p.color, 0.35); });
    }
    tray.forEach(function (p, i) {
      if (!p || (drag && drag.i === i)) return;
      var s = size(p), cs = 24, ok = canPlace(p);
      var x0 = slotX(i) - s[0] * cs / 2, y0 = TRAY + 70 - s[1] * cs / 2;
      p.cells.forEach(function (c) { block(x0 + c[0] * cs, y0 + c[1] * cs, cs, p.color, ok ? 1 : 0.3); });
    });
    if (drag) { var q = tray[drag.i], z = size(q); q.cells.forEach(function (c) { block(drag.x - z[0] * CS / 2 + c[0] * CS, drag.y - z[1] * CS - 40 + c[1] * CS, CS, q.color, 0.9); }); }
    ctx.fillStyle = "#cfd8e3"; ctx.font = "bold 18px system-ui"; ctx.fillText("Score " + score + (combo > 1 ? "   Combo ×" + combo : ""), OX, TRAY + 6);
  }
  api.loop(function (dt) { flashT -= dt; draw(); return !over; });
} });
