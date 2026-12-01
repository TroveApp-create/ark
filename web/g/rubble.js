// Rubble: falling pieces made of 3, 4 or 5 blocks. Fill a row to clear it.
ArkGames.register("rubble", { start: function (api) {
  var W = 10, H = 20, CS = 27, OX = 12, OY = 14;
  var SHAPES = [ // [cells], color
    [[[0, 0], [1, 0], [2, 0]], "#e67e22"], [[[0, 0], [0, 1], [1, 1]], "#f1c40f"],
    [[[0, 0], [1, 0], [2, 0], [3, 0]], "#1abc9c"], [[[0, 0], [1, 0], [0, 1], [1, 1]], "#f39c12"],
    [[[1, 0], [0, 1], [1, 1], [2, 1]], "#9b59b6"], [[[0, 0], [0, 1], [1, 1], [2, 1]], "#3498db"],
    [[[2, 0], [0, 1], [1, 1], [2, 1]], "#e74c3c"], [[[1, 0], [2, 0], [0, 1], [1, 1]], "#2ecc71"],
    [[[0, 0], [1, 0], [1, 1], [2, 1]], "#e84393"], [[[1, 0], [0, 1], [1, 1], [2, 1], [1, 2]], "#d35400"],
    [[[0, 0], [2, 0], [0, 1], [1, 1], [2, 1]], "#16a085"], [[[0, 0], [1, 0], [0, 1], [1, 1], [0, 2]], "#8e44ad"],
    [[[0, 0], [0, 1], [0, 2], [1, 2], [2, 2]], "#c0392b"]
  ];
  var g = api.canvas(420, 570), ctx = g.ctx;
  var board, piece, next, score, lines, level, dropT, over, flash;
  function bag() { var s = SHAPES[api.rnd(SHAPES.length)]; return { cells: s[0].map(function (c) { return c.slice(); }), color: s[1] }; }
  function reset() {
    board = []; for (var y = 0; y < H; y++) board.push(new Array(W).fill(null));
    score = 0; lines = 0; level = 1; dropT = 0; over = false; flash = 0;
    next = bag(); spawn();
  }
  function spawn() {
    piece = next; next = bag();
    var w = Math.max.apply(null, piece.cells.map(function (c) { return c[0]; })) + 1;
    piece.x = Math.floor((W - w) / 2); piece.y = 0;
    if (!fits(piece.cells, piece.x, piece.y)) { over = true; end(); }
  }
  function fits(cells, px, py) {
    return cells.every(function (c) { var x = c[0] + px, y = c[1] + py; return x >= 0 && x < W && y < H && (y < 0 || !board[y][x]); });
  }
  function rotate() {
    var maxY = Math.max.apply(null, piece.cells.map(function (c) { return c[1]; }));
    var r = piece.cells.map(function (c) { return [maxY - c[1], c[0]]; });
    for (var k of [0, -1, 1, -2, 2]) if (fits(r, piece.x + k, piece.y)) { piece.cells = r; piece.x += k; api.beep(660, 25); return; }
  }
  function move(dx) { if (fits(piece.cells, piece.x + dx, piece.y)) { piece.x += dx; } }
  function lock() {
    piece.cells.forEach(function (c) { if (c[1] + piece.y >= 0) board[c[1] + piece.y][c[0] + piece.x] = piece.color; });
    var cleared = 0;
    for (var y = H - 1; y >= 0; y--) {
      if (board[y].every(Boolean)) { board.splice(y, 1); board.unshift(new Array(W).fill(null)); cleared++; y++; }
    }
    if (cleared) {
      score += [0, 100, 300, 600, 1000, 1500][cleared] * level; lines += cleared; flash = 0.15;
      level = 1 + Math.floor(lines / 10); api.beep(880, 90);
    } else api.beep(220, 30);
    spawn();
  }
  function down() { if (fits(piece.cells, piece.x, piece.y + 1)) { piece.y++; return true; } lock(); return false; }
  function hard() { var n = 0; while (!over && down()) n++; score += n; }
  function act(k) {
    if (over) return;
    if (k === "left") move(-1); else if (k === "right") move(1); else if (k === "up" || k === "tap") rotate();
    else if (k === "down") { if (down()) score += 1; } else if (k === "action") hard();
  }
  api.keys(act);
  api.swipe(g.canvas, function (k) { act(k === "down" ? "action" : k); });
  api.pad([["left", "◀"], ["up", "⟳"], ["down", "▼"], ["right", "▶"], ["action", "⤓"]], act);
  function cell(x, y, color, alpha) {
    ctx.globalAlpha = alpha || 1;
    ctx.fillStyle = color; ctx.fillRect(OX + x * CS + 1, OY + y * CS + 1, CS - 2, CS - 2);
    ctx.fillStyle = "rgba(255,255,255,.25)"; ctx.fillRect(OX + x * CS + 1, OY + y * CS + 1, CS - 2, 5);
    ctx.globalAlpha = 1;
  }
  function draw() {
    ctx.fillStyle = "#10141c"; ctx.fillRect(0, 0, g.w, g.h);
    ctx.fillStyle = flash > 0 ? "#2a3550" : "#182030"; ctx.fillRect(OX, OY, W * CS, H * CS);
    for (var y = 0; y < H; y++) for (var x = 0; x < W; x++) if (board[y][x]) cell(x, y, board[y][x]);
    if (!over) {
      var gy = piece.y; while (fits(piece.cells, piece.x, gy + 1)) gy++;
      piece.cells.forEach(function (c) { cell(c[0] + piece.x, c[1] + gy, piece.color, 0.2); });
      piece.cells.forEach(function (c) { if (c[1] + piece.y >= 0) cell(c[0] + piece.x, c[1] + piece.y, piece.color); });
    }
    var px = OX + W * CS + 20;
    ctx.fillStyle = "#cfd8e3"; ctx.font = "bold 16px system-ui"; ctx.fillText("NEXT", px, 40);
    next.cells.forEach(function (c) { ctx.fillStyle = next.color; ctx.fillRect(px + c[0] * 20, 55 + c[1] * 20, 18, 18); });
    ctx.fillStyle = "#cfd8e3";
    [["SCORE", score], ["LINES", lines], ["LEVEL", level]].forEach(function (r, i) {
      ctx.font = "bold 14px system-ui"; ctx.fillText(r[0], px, 170 + i * 60);
      ctx.font = "bold 22px system-ui"; ctx.fillText(r[1], px, 195 + i * 60);
    });
    ctx.font = "12px system-ui"; ctx.fillStyle = "#8795a8";
    ["←→ move", "↑ rotate", "↓ soft drop", "space: drop"].forEach(function (t, i) { ctx.fillText(t, px, 400 + i * 18); });
  }
  function end() { draw(); api.over({ score: score, text: lines + " lines cleared, level " + level }); }
  reset();
  api.status("Clear rows. Pieces have 3, 4 or 5 blocks.");
  api.loop(function (dt) {
    if (over) return false;
    flash -= dt;
    dropT += dt;
    var speed = Math.max(0.07, 0.8 * Math.pow(0.85, level - 1));
    if (dropT > speed) { dropT = 0; down(); }
    draw();
  });
} });
