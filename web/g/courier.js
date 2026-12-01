// Courier: drive a delivery van around town, pick up parcels and deliver them before time runs out.
ArkGames.register("courier", { start: function (api) {
  var T = 30, N = 17, W = T * N, H = T * N + 34, TOP = 34;
  var g = api.canvas(W, H), ctx = g.ctx;
  var map = [], roads = [];
  for (var y = 0; y < N; y++) {
    map.push([]);
    for (var x = 0; x < N; x++) {
      var road = x % 4 === 0 || y % 4 === 0;
      map[y].push(road ? 0 : 1);
      if (road) roads.push([x, y]);
    }
  }
  // a few parks and a pond so blocks look different
  var houseColors = ["#c0392b", "#8e44ad", "#d35400", "#2c3e50", "#7f8c8d", "#16a085", "#b9770e"];
  var blockColor = {};
  for (var by = 0; by < 4; by++) for (var bx = 0; bx < 4; bx++) blockColor[bx + "," + by] = Math.random() < 0.18 ? "park" : houseColors[api.rnd(houseColors.length)];
  var car = { x: 2 * T + T / 2, y: TOP + T / 2, a: 0, v: 0 }, keys = {};
  var job = null, carrying = false, score = 0, delivered = 0, time = 60, over = false, msg = "", msgT = 0;
  function solid(px, py) {
    var tx = Math.floor(px / T), ty = Math.floor((py - TOP) / T);
    if (tx < 0 || ty < 0 || tx >= N || ty >= N) return true;
    return map[ty][tx] === 1;
  }
  function center(c) { return { x: c[0] * T + T / 2, y: TOP + c[1] * T + T / 2 }; }
  function newJob() {
    var a = roads[api.rnd(roads.length)], b;
    do { b = roads[api.rnd(roads.length)]; } while (Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) < 8);
    job = { from: center(a), to: center(b), dist: Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) };
    carrying = false;
  }
  function set(k, v) { keys[k] = v; }
  api.keys(function (k) { set(k, true); }, function (k) { set(k, false); });
  api.pad([["left", "⟲"], ["down", "◼ brake"], ["up", "▲ gas"], ["right", "⟳"]], function (k) { set(k, true); }, function (k) { set(k, false); });
  api.status("Pick up the 📦 parcel, then drive it to the 🏠 house. Arrow keys or the buttons.");
  newJob();
  function flash(t) { msg = t; msgT = 1.6; }
  function update(dt) {
    var turn = (keys.left ? -1 : 0) + (keys.right ? 1 : 0);
    car.a += turn * dt * 3.2 * Math.min(1, Math.abs(car.v) / 60 + 0.25) * (car.v < 0 ? -1 : 1);
    if (keys.up) car.v += 260 * dt; else if (keys.down) car.v -= 300 * dt; else car.v *= Math.pow(0.35, dt);
    car.v = Math.max(-80, Math.min(190, car.v));
    var nx = car.x + Math.cos(car.a) * car.v * dt, ny = car.y + Math.sin(car.a) * car.v * dt;
    var r = 7;
    var hit = function (x, y) { return solid(x - r, y - r) || solid(x + r, y - r) || solid(x - r, y + r) || solid(x + r, y + r); };
    if (!hit(nx, ny)) { car.x = nx; car.y = ny; }
    else if (!hit(nx, car.y)) { car.x = nx; car.v *= 0.6; }
    else if (!hit(car.x, ny)) { car.y = ny; car.v *= 0.6; }
    else { if (Math.abs(car.v) > 90) api.beep(120, 60); car.v *= -0.3; }
    var target = carrying ? job.to : job.from;
    if (Math.hypot(car.x - target.x, car.y - target.y) < 18) {
      if (!carrying) { carrying = true; api.beep(660, 80); flash("Parcel picked up!"); }
      else {
        delivered++; var pts = 100 + Math.round(time) * 2; score += pts;
        time += 6 + job.dist * 0.9; api.beep(990, 120); flash("Delivered! +" + pts);
        newJob();
      }
    }
    time -= dt; msgT -= dt;
    if (time <= 0) { time = 0; over = true; }
  }
  function draw() {
    ctx.fillStyle = "#6a6f75"; ctx.fillRect(0, TOP, W, N * T);
    for (var y = 0; y < N; y++) for (var x = 0; x < N; x++) {
      if (map[y][x] !== 1) continue;
      var c = blockColor[Math.floor(x / 4) + "," + Math.floor(y / 4)];
      ctx.fillStyle = c === "park" ? "#2e8b57" : "#d9d2c3";
      ctx.fillRect(x * T, TOP + y * T, T, T);
      if (c !== "park") { ctx.fillStyle = c; ctx.fillRect(x * T + 4, TOP + y * T + 4, T - 8, T - 8); ctx.fillStyle = "#ffffff55"; ctx.fillRect(x * T + 8, TOP + y * T + 8, 6, 6); }
      else if ((x + y) % 2) { ctx.fillStyle = "#1e6b3f"; ctx.beginPath(); ctx.arc(x * T + 15, TOP + y * T + 15, 9, 0, 7); ctx.fill(); }
    }
    ctx.strokeStyle = "#f1f1f1"; ctx.setLineDash([8, 10]); ctx.lineWidth = 2;
    for (var i = 0; i < N; i += 4) {
      ctx.beginPath(); ctx.moveTo(i * T + T / 2, TOP); ctx.lineTo(i * T + T / 2, TOP + N * T); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, TOP + i * T + T / 2); ctx.lineTo(W, TOP + i * T + T / 2); ctx.stroke();
    }
    ctx.setLineDash([]);
    var target = carrying ? job.to : job.from;
    ctx.font = "22px system-ui"; ctx.textAlign = "center";
    ctx.fillText(carrying ? "🏠" : "📦", target.x, target.y + 8);
    ctx.save(); ctx.translate(car.x, car.y); ctx.rotate(car.a);
    ctx.fillStyle = "#f5f5f5"; ctx.fillRect(-12, -7, 24, 14);
    ctx.fillStyle = "#e67e22"; ctx.fillRect(-12, -7, 9, 14);
    ctx.fillStyle = "#2c3e50"; ctx.fillRect(5, -6, 5, 12);
    if (carrying) { ctx.fillStyle = "#b9770e"; ctx.fillRect(-9, -4, 7, 8); }
    ctx.restore();
    // arrow toward target
    var ang = Math.atan2(target.y - car.y, target.x - car.x);
    ctx.save(); ctx.translate(car.x + Math.cos(ang) * 26, car.y + Math.sin(ang) * 26); ctx.rotate(ang);
    ctx.fillStyle = carrying ? "#2ecc71" : "#f1c40f"; ctx.beginPath(); ctx.moveTo(8, 0); ctx.lineTo(-5, -6); ctx.lineTo(-5, 6); ctx.fill(); ctx.restore();
    ctx.fillStyle = "#10141c"; ctx.fillRect(0, 0, W, TOP);
    ctx.fillStyle = time < 10 ? "#e74c3c" : "#cfd8e3"; ctx.font = "bold 16px system-ui"; ctx.textAlign = "left";
    ctx.fillText("⏱ " + Math.ceil(time) + "s", 10, 23);
    ctx.fillStyle = "#cfd8e3"; ctx.fillText("Delivered " + delivered + "   Score " + score, 110, 23);
    ctx.textAlign = "right"; ctx.fillText(carrying ? "→ 🏠 deliver" : "→ 📦 pick up", W - 10, 23);
    if (msgT > 0) { ctx.textAlign = "center"; ctx.font = "bold 22px system-ui"; ctx.fillStyle = "#fff"; ctx.fillText(msg, W / 2, TOP + 40); }
    ctx.textAlign = "left";
  }
  api.loop(function (dt) {
    if (over) { draw(); api.over({ score: score, text: delivered + " parcels delivered" }); return false; }
    update(dt); draw();
  });
} });
