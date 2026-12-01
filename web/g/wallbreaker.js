// Wall Breaker: bounce the ball off your paddle and break all the bricks.
ArkGames.register("wallbreaker", { start: function (api) {
  var W = 480, H = 600;
  var g = api.canvas(W, H), ctx = g.ctx;
  var pad = { x: W / 2, w: 90 }, balls, bricks, score = 0, lives = 3, level = 1, keys = {}, launched = false, over = false, drops = [];
  var COLORS = ["#e74c3c", "#e67e22", "#f1c40f", "#2ecc71", "#3498db", "#9b59b6"];
  function build() {
    bricks = [];
    var rows = Math.min(8, 4 + level), cols = 10, bw = (W - 20) / cols;
    for (var r = 0; r < rows; r++) for (var c = 0; c < cols; c++) {
      if (level > 1 && (r + c * level) % 7 === 0) continue;
      bricks.push({ x: 10 + c * bw, y: 70 + r * 24, w: bw - 4, h: 18, hp: r < level - 1 ? 2 : 1, color: COLORS[r % COLORS.length] });
    }
    resetBall();
  }
  function resetBall() { balls = [{ x: pad.x, y: H - 60, vx: 0, vy: 0, r: 7 }]; launched = false; }
  function launch() { if (launched) return; launched = true; var sp = 320 + level * 25; balls[0].vx = sp * (Math.random() < 0.5 ? -0.5 : 0.5); balls[0].vy = -sp * 0.87; }
  api.keys(function (k) { keys[k] = true; if (k === "action" || k === "up") launch(); }, function (k) { keys[k] = false; });
  api.listen(g.canvas, "mousemove", function (e) { pad.x = g.pos(e).x; });
  api.listen(g.canvas, "touchmove", function (e) { pad.x = g.pos(e).x; }, { passive: true });
  api.listen(g.canvas, "click", launch);
  api.listen(g.canvas, "touchend", launch);
  api.status("Move with the mouse, a finger, or ← →. Click, tap or space to launch.");
  build();
  function update(dt) {
    if (keys.left) pad.x -= 480 * dt; if (keys.right) pad.x += 480 * dt;
    pad.x = Math.max(pad.w / 2, Math.min(W - pad.w / 2, pad.x));
    if (!launched) { balls[0].x = pad.x; balls[0].y = H - 52; return; }
    balls.forEach(function (b) {
      var steps = 3;
      for (var s = 0; s < steps; s++) {
        b.x += b.vx * dt / steps; b.y += b.vy * dt / steps;
        if (b.x < b.r) { b.x = b.r; b.vx = Math.abs(b.vx); }
        if (b.x > W - b.r) { b.x = W - b.r; b.vx = -Math.abs(b.vx); }
        if (b.y < 40 + b.r) { b.y = 40 + b.r; b.vy = Math.abs(b.vy); }
        if (b.vy > 0 && b.y > H - 50 - b.r && b.y < H - 36 && Math.abs(b.x - pad.x) < pad.w / 2 + b.r) {
          var off = (b.x - pad.x) / (pad.w / 2), sp = Math.hypot(b.vx, b.vy) * 1.01;
          var ang = off * 1.05;
          b.vx = sp * Math.sin(ang); b.vy = -sp * Math.cos(ang); api.beep(440, 25);
        }
        for (var i = 0; i < bricks.length; i++) {
          var k = bricks[i];
          if (b.x + b.r > k.x && b.x - b.r < k.x + k.w && b.y + b.r > k.y && b.y - b.r < k.y + k.h) {
            var ox = Math.min(b.x + b.r - k.x, k.x + k.w - (b.x - b.r)), oy = Math.min(b.y + b.r - k.y, k.y + k.h - (b.y - b.r));
            if (ox < oy) b.vx = -b.vx; else b.vy = -b.vy;
            k.hp--; api.beep(700 + (k.y % 200), 25);
            if (k.hp <= 0) { bricks.splice(i, 1); score += 10 * level; if (Math.random() < 0.08) drops.push({ x: k.x + k.w / 2, y: k.y, kind: Math.random() < 0.5 ? "wide" : "multi" }); }
            break;
          }
        }
      }
    });
    balls = balls.filter(function (b) { return b.y < H + 20; });
    drops.forEach(function (d) { d.y += 150 * dt; if (d.y > H - 50 && d.y < H - 30 && Math.abs(d.x - pad.x) < pad.w / 2) { d.got = true; api.beep(990, 80);
      if (d.kind === "wide") pad.w = Math.min(160, pad.w + 30);
      else { var b = balls[0]; if (b) { balls.push({ x: b.x, y: b.y, vx: -b.vx, vy: b.vy, r: 7 }); } } } });
    drops = drops.filter(function (d) { return !d.got && d.y < H; });
    if (!balls.length) { lives--; pad.w = 90; api.beep(150, 300); if (lives <= 0) over = true; else resetBall(); }
    if (!bricks.length) { level++; score += 100; api.beep(1200, 200); pad.w = 90; build(); }
  }
  function draw() {
    ctx.fillStyle = "#10141c"; ctx.fillRect(0, 0, W, H);
    bricks.forEach(function (k) { ctx.fillStyle = k.color; ctx.fillRect(k.x, k.y, k.w, k.h); if (k.hp > 1) { ctx.strokeStyle = "#fff"; ctx.lineWidth = 2; ctx.strokeRect(k.x + 2, k.y + 2, k.w - 4, k.h - 4); } });
    ctx.fillStyle = "#ecf0f1"; ctx.fillRect(pad.x - pad.w / 2, H - 50, pad.w, 12);
    balls.forEach(function (b) { ctx.beginPath(); ctx.arc(b.x, b.y, b.r, 0, 7); ctx.fillStyle = "#fff"; ctx.fill(); });
    drops.forEach(function (d) { ctx.fillStyle = d.kind === "wide" ? "#3498db" : "#e84393"; ctx.fillRect(d.x - 14, d.y, 28, 12); ctx.fillStyle = "#fff"; ctx.font = "bold 10px system-ui"; ctx.textAlign = "center"; ctx.fillText(d.kind === "wide" ? "WIDE" : "×2", d.x, d.y + 10); ctx.textAlign = "left"; });
    ctx.fillStyle = "#cfd8e3"; ctx.font = "bold 16px system-ui";
    ctx.fillText("Score " + score + "   Level " + level + "   " + "❤".repeat(lives), 10, 26);
    if (!launched) { ctx.textAlign = "center"; ctx.fillText("Tap or press space to launch", W / 2, H / 2); ctx.textAlign = "left"; }
  }
  api.loop(function (dt) {
    if (over) { draw(); api.over({ score: score, text: "Reached level " + level }); return false; }
    update(dt); draw();
  });
} });
