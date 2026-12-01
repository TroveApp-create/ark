// Updraft: tap to catch a gust of wind and glide through the gaps between cliffs.
ArkGames.register("updraft", { start: function (api) {
  var W = 400, H = 600;
  var g = api.canvas(W, H), ctx = g.ctx;
  var kite = { y: H / 2, v: 0 }, cols = [], score = 0, t = 0, started = false, over = false, clouds = [];
  for (var i = 0; i < 6; i++) clouds.push([Math.random() * W, Math.random() * H * 0.6, 30 + Math.random() * 40]);
  function lift() { if (over) return; started = true; kite.v = -330; api.beep(600, 30, 0.02); }
  api.keys(function (k) { if (k === "action" || k === "up") lift(); });
  api.listen(g.canvas, "mousedown", lift);
  api.listen(g.canvas, "touchstart", function (e) { e.preventDefault(); lift(); }, { passive: false });
  api.status("Tap, click or press space to rise. Don't touch the cliffs.");
  function addCol(x) {
    var gap = Math.max(130, 190 - score * 2.5), top = 60 + Math.random() * (H - 160 - gap);
    cols.push({ x: x, top: top, gap: gap, passed: false });
  }
  addCol(W + 60); addCol(W + 280);
  function update(dt) {
    clouds.forEach(function (c) { c[0] -= 15 * dt; if (c[0] < -80) c[0] = W + 60; });
    if (!started) { kite.y = H / 2 + Math.sin(t * 3) * 10; return; }
    kite.v += 900 * dt; kite.y += kite.v * dt;
    var speed = 140 + Math.min(120, score * 3);
    cols.forEach(function (c) { c.x -= speed * dt; });
    if (cols[0].x < -70) { cols.shift(); addCol(cols[cols.length - 1].x + 220); }
    cols.forEach(function (c) {
      if (!c.passed && c.x + 30 < 90) { c.passed = true; score++; api.beep(880, 40); }
      if (90 + 14 > c.x - 30 && 90 - 14 < c.x + 30 && (kite.y - 12 < c.top || kite.y + 12 > c.top + c.gap)) over = true;
    });
    if (kite.y > H - 30 || kite.y < 0) over = true;
    if (over) api.beep(140, 300);
  }
  function draw() {
    var grd = ctx.createLinearGradient(0, 0, 0, H); grd.addColorStop(0, "#5dade2"); grd.addColorStop(1, "#d6eaf8");
    ctx.fillStyle = grd; ctx.fillRect(0, 0, W, H);
    clouds.forEach(function (c) { ctx.fillStyle = "rgba(255,255,255,.8)"; ctx.beginPath(); ctx.ellipse(c[0], c[1], c[2], c[2] * 0.45, 0, 0, 7); ctx.fill(); });
    cols.forEach(function (c) {
      ctx.fillStyle = "#7d6044"; ctx.fillRect(c.x - 30, 0, 60, c.top); ctx.fillRect(c.x - 30, c.top + c.gap, 60, H - c.top - c.gap);
      ctx.fillStyle = "#58d68d"; ctx.fillRect(c.x - 34, c.top + c.gap, 68, 10);
      ctx.fillStyle = "#5d4630"; ctx.fillRect(c.x - 34, c.top - 10, 68, 10);
    });
    ctx.fillStyle = "#27ae60"; ctx.fillRect(0, H - 30, W, 30);
    ctx.save(); ctx.translate(90, kite.y); ctx.rotate(Math.max(-0.5, Math.min(0.8, kite.v / 600)));
    ctx.beginPath(); ctx.moveTo(16, 0); ctx.lineTo(0, -12); ctx.lineTo(-14, 0); ctx.lineTo(0, 12); ctx.closePath();
    ctx.fillStyle = "#e74c3c"; ctx.fill(); ctx.strokeStyle = "#fff"; ctx.lineWidth = 2; ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-14, 0); ctx.quadraticCurveTo(-30, 10, -42, 0); ctx.strokeStyle = "#f1c40f"; ctx.stroke();
    ctx.restore();
    ctx.fillStyle = "#fff"; ctx.font = "bold 44px system-ui"; ctx.textAlign = "center"; ctx.fillText(score, W / 2, 70);
    if (!started) { ctx.font = "bold 20px system-ui"; ctx.fillText("Tap to start", W / 2, H / 2 + 60); }
    ctx.textAlign = "left";
  }
  api.loop(function (dt) {
    t += dt;
    if (over) { draw(); api.over({ score: score, text: "Gaps passed: " + score }); return false; }
    update(dt); draw();
  });
} });
