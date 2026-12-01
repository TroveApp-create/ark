// Rock Field: steer a small ship, shoot drifting rocks, which split as they break.
ArkGames.register("rockfield", { start: function (api) {
  var W = 560, H = 480;
  var g = api.canvas(W, H), ctx = g.ctx;
  var ship, rocks = [], shots = [], parts = [], keys = {}, score = 0, lives = 3, wave = 0, over = false, cool = 0, inv = 0;
  var stars = []; for (var i = 0; i < 60; i++) stars.push([Math.random() * W, Math.random() * H, Math.random()]);
  function newShip() { ship = { x: W / 2, y: H / 2, a: -Math.PI / 2, vx: 0, vy: 0 }; inv = 2; }
  function rock(x, y, size) {
    var pts = [], n = 9 + api.rnd(4);
    for (var k = 0; k < n; k++) pts.push(0.7 + Math.random() * 0.35);
    var a = Math.random() * 7, sp = (60 + Math.random() * 50) * (3.5 - size) / 2 + wave * 6;
    return { x: x, y: y, r: [0, 14, 26, 44][size], size: size, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, rot: 0, spin: Math.random() - 0.5, pts: pts };
  }
  function nextWave() {
    wave++;
    for (var k = 0; k < 2 + wave; k++) {
      var x, y; do { x = Math.random() * W; y = Math.random() * H; } while (Math.hypot(x - ship.x, y - ship.y) < 150);
      rocks.push(rock(x, y, 3));
    }
  }
  function boom(x, y, n, col) { for (var k = 0; k < n; k++) { var a = Math.random() * 7, s = 40 + Math.random() * 120; parts.push({ x: x, y: y, vx: Math.cos(a) * s, vy: Math.sin(a) * s, t: 0.6, c: col }); } }
  function wrap(o) { o.x = (o.x + W) % W; o.y = (o.y + H) % H; }
  api.keys(function (k) { keys[k] = true; }, function (k) { keys[k] = false; });
  api.pad([["left", "⟲"], ["up", "▲"], ["action", "✸"], ["right", "⟳"]], function (k) { keys[k] = true; }, function (k) { keys[k] = false; });
  api.status("← → turn, ↑ thrust, space fire. Rocks split when hit.");
  newShip(); nextWave();
  function update(dt) {
    if (keys.left) ship.a -= 4 * dt; if (keys.right) ship.a += 4 * dt;
    if (keys.up) { ship.vx += Math.cos(ship.a) * 260 * dt; ship.vy += Math.sin(ship.a) * 260 * dt; if (Math.random() < 0.5) parts.push({ x: ship.x - Math.cos(ship.a) * 12, y: ship.y - Math.sin(ship.a) * 12, vx: -Math.cos(ship.a) * 80, vy: -Math.sin(ship.a) * 80, t: 0.25, c: "#f39c12" }); }
    ship.vx *= Math.pow(0.6, dt); ship.vy *= Math.pow(0.6, dt);
    ship.x += ship.vx * dt; ship.y += ship.vy * dt; wrap(ship);
    cool -= dt; inv -= dt;
    if (keys.action && cool <= 0) { cool = 0.22; shots.push({ x: ship.x + Math.cos(ship.a) * 14, y: ship.y + Math.sin(ship.a) * 14, vx: Math.cos(ship.a) * 480 + ship.vx, vy: Math.sin(ship.a) * 480 + ship.vy, t: 1 }); api.beep(880, 20, 0.02); }
    shots.forEach(function (s) { s.x += s.vx * dt; s.y += s.vy * dt; s.t -= dt; wrap(s); });
    rocks.forEach(function (r) { r.x += r.vx * dt; r.y += r.vy * dt; r.rot += r.spin * dt; wrap(r); });
    parts.forEach(function (p) { p.x += p.vx * dt; p.y += p.vy * dt; p.t -= dt; });
    for (var i = rocks.length - 1; i >= 0; i--) {
      var r = rocks[i];
      for (var j = 0; j < shots.length; j++) {
        if (shots[j].t > 0 && Math.hypot(shots[j].x - r.x, shots[j].y - r.y) < r.r) {
          shots[j].t = 0; rocks.splice(i, 1); score += [0, 100, 50, 20][r.size]; boom(r.x, r.y, 10, "#bbb"); api.beep(160 + r.size * 40, 60);
          if (r.size > 1) { rocks.push(rock(r.x, r.y, r.size - 1)); rocks.push(rock(r.x, r.y, r.size - 1)); }
          break;
        }
      }
    }
    if (inv <= 0) rocks.forEach(function (r) {
      if (Math.hypot(ship.x - r.x, ship.y - r.y) < r.r + 9) {
        boom(ship.x, ship.y, 30, "#e67e22"); api.beep(90, 400); lives--;
        if (lives <= 0) over = true; else newShip();
      }
    });
    shots = shots.filter(function (s) { return s.t > 0; });
    parts = parts.filter(function (p) { return p.t > 0; });
    if (!rocks.length) nextWave();
  }
  function draw() {
    ctx.fillStyle = "#05070d"; ctx.fillRect(0, 0, W, H);
    stars.forEach(function (s) { ctx.fillStyle = "rgba(255,255,255," + (0.3 + s[2] * 0.6) + ")"; ctx.fillRect(s[0], s[1], 1.5, 1.5); });
    ctx.strokeStyle = "#c8c8c8"; ctx.lineWidth = 2;
    rocks.forEach(function (r) {
      ctx.beginPath();
      r.pts.forEach(function (m, k) { var a = r.rot + k / r.pts.length * Math.PI * 2; var x = r.x + Math.cos(a) * r.r * m, y = r.y + Math.sin(a) * r.r * m; k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); });
      ctx.closePath(); ctx.fillStyle = "#3a3f47"; ctx.fill(); ctx.stroke();
    });
    shots.forEach(function (s) { ctx.fillStyle = "#7efcff"; ctx.fillRect(s.x - 2, s.y - 2, 4, 4); });
    parts.forEach(function (p) { ctx.globalAlpha = Math.max(0, p.t * 2); ctx.fillStyle = p.c; ctx.fillRect(p.x, p.y, 2.5, 2.5); }); ctx.globalAlpha = 1;
    if (!over && (inv <= 0 || Math.floor(inv * 10) % 2)) {
      ctx.save(); ctx.translate(ship.x, ship.y); ctx.rotate(ship.a);
      ctx.beginPath(); ctx.moveTo(14, 0); ctx.lineTo(-10, -9); ctx.lineTo(-6, 0); ctx.lineTo(-10, 9); ctx.closePath();
      ctx.fillStyle = "#ecf0f1"; ctx.fill(); ctx.restore();
    }
    ctx.fillStyle = "#cfd8e3"; ctx.font = "bold 16px system-ui"; ctx.fillText("Score " + score + "   Wave " + wave + "   " + "▲".repeat(Math.max(0, lives)), 10, 24);
  }
  api.loop(function (dt) {
    if (over) { draw(); api.over({ score: score, text: "Reached wave " + wave }); return false; }
    update(dt); draw();
  });
} });
