// Paddle Duel: a table-tennis duel. First to 7 points.
ArkGames.register("paddle", { start: function (api) {
  var W = 640, H = 400, PH = 70, WIN = 7;
  api.chooseMode({ levels: ["Easy", "Normal", "Hard"] }).then(function (mode) {
    var g = api.canvas(W, H), ctx = g.ctx, net = mode.net;
    var host = mode.mode !== "lan" || net.seat === 0;
    var st = { p: [H / 2, H / 2], ball: null, score: [0, 0], over: -1, serve: 0, wait: 1 };
    var names = ["You", mode.mode === "cpu" ? "Computer" : "Player 2"];
    if (mode.mode === "local") names = ["Left", "Right"];
    if (net) net.players.forEach(function (p) { names[p.n] = p.name; });
    var keys = {}, mySide = mode.mode === "lan" ? net.seat : 0;
    function serve() { var dir = st.serve === 0 ? 1 : -1; st.ball = { x: W / 2, y: H / 2, vx: 300 * dir, vy: (Math.random() * 2 - 1) * 160 }; st.wait = 0.9; }
    serve();
    api.listen(window, "keydown", function (e) { keys[e.key] = true; if (e.key.indexOf("Arrow") === 0 || e.key === "w" || e.key === "s") e.preventDefault(); });
    api.listen(window, "keyup", function (e) { keys[e.key] = false; });
    function pointer(e) {
      var touches = e.touches ? Array.prototype.slice.call(e.touches) : [e];
      touches.forEach(function (t) {
        var p = g.pos({ clientX: t.clientX, clientY: t.clientY });
        var side = mode.mode === "local" ? (p.x < W / 2 ? 0 : 1) : mySide;
        setPaddle(side, p.y);
      });
    }
    function setPaddle(side, y) { y = Math.max(PH / 2, Math.min(H - PH / 2, y)); if (host) st.p[side] = y; else { st.p[side] = y; net.send({ y: y }); } }
    api.listen(g.canvas, "mousemove", pointer);
    api.listen(g.canvas, "touchmove", function (e) { e.preventDefault(); pointer(e); }, { passive: false });
    api.listen(g.canvas, "touchstart", function (e) { e.preventDefault(); pointer(e); }, { passive: false });
    if (net) net.on(function (m) {
      if (m.type !== "msg") return;
      if (host && m.data.y != null) st.p[1] = m.data.y;
      if (!host && m.data.st) { var mine = st.p[1]; st = m.data.st; st.p[1] = mine; }
    });
    api.status(mode.mode === "local" ? "Left player: W / S or drag left side. Right player: ↑ / ↓ or drag right side." :
      "Move with ↑ ↓, W S, the mouse, or drag. First to " + WIN + " wins.");
    var sendT = 0;
    function update(dt) {
      var sp = 420 * dt;
      if (mode.mode === "local") {
        if (keys.w || keys.W) st.p[0] -= sp; if (keys.s || keys.S) st.p[0] += sp;
        if (keys.ArrowUp) st.p[1] -= sp; if (keys.ArrowDown) st.p[1] += sp;
      } else {
        var d = ((keys.ArrowUp || keys.w || keys.W) ? -sp : 0) + ((keys.ArrowDown || keys.s || keys.S) ? sp : 0);
        if (d) setPaddle(mySide, st.p[mySide] + d);
      }
      st.p = st.p.map(function (y) { return Math.max(PH / 2, Math.min(H - PH / 2, y)); });
      if (!host) return;
      if (mode.mode === "cpu" && st.ball) {
        var lv = [0.55, 0.8, 1.05][mode.level], target = st.ball.vx > 0 ? st.ball.y : H / 2;
        var move = Math.max(-360 * lv * dt, Math.min(360 * lv * dt, target - st.p[1] + (mode.level === 0 ? 20 : 0)));
        st.p[1] += move;
      }
      if (st.over >= 0) return;
      if (st.wait > 0) { st.wait -= dt; return; }
      var b = st.ball;
      b.x += b.vx * dt; b.y += b.vy * dt;
      if (b.y < 8) { b.y = 8; b.vy = Math.abs(b.vy); api.beep(300, 20); }
      if (b.y > H - 8) { b.y = H - 8; b.vy = -Math.abs(b.vy); api.beep(300, 20); }
      [[0, 30], [1, W - 30]].forEach(function (pp) {
        var side = pp[0], px = pp[1];
        if ((side === 0 ? b.vx < 0 && b.x < px + 14 && b.x > px - 10 : b.vx > 0 && b.x > px - 14 && b.x < px + 10) && Math.abs(b.y - st.p[side]) < PH / 2 + 8) {
          var off = (b.y - st.p[side]) / (PH / 2), speed = Math.min(900, Math.hypot(b.vx, b.vy) * 1.06);
          b.vx = (side === 0 ? 1 : -1) * speed * Math.cos(off * 0.9); b.vy = speed * Math.sin(off * 0.9); api.beep(520, 30);
        }
      });
      if (b.x < -20 || b.x > W + 20) {
        var winner = b.x < 0 ? 1 : 0; st.score[winner]++; st.serve = winner === 0 ? 1 : 0; api.beep(200, 200);
        if (st.score[winner] >= WIN) st.over = winner; else serve();
      }
    }
    function draw() {
      ctx.fillStyle = "#0e3b2e"; ctx.fillRect(0, 0, W, H);
      ctx.strokeStyle = "#ffffff55"; ctx.setLineDash([10, 12]); ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(W / 2, 0); ctx.lineTo(W / 2, H); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = "#f5f5f5"; ctx.fillRect(22, st.p[0] - PH / 2, 12, PH); ctx.fillRect(W - 34, st.p[1] - PH / 2, 12, PH);
      if (st.ball && st.over < 0) { ctx.beginPath(); ctx.arc(st.ball.x, st.ball.y, 8, 0, 7); ctx.fillStyle = "#f1c40f"; ctx.fill(); }
      ctx.fillStyle = "#fff"; ctx.font = "bold 40px system-ui"; ctx.textAlign = "center";
      ctx.fillText(st.score[0], W / 2 - 60, 50); ctx.fillText(st.score[1], W / 2 + 60, 50);
      ctx.font = "14px system-ui"; ctx.fillText(names[0], W / 2 - 60, 72); ctx.fillText(names[1], W / 2 + 60, 72);
      if (st.over >= 0) {
        ctx.font = "bold 30px system-ui";
        var txt = mode.mode === "local" ? names[st.over] + " wins!" : st.over === mySide ? "🎉 You win!" : names[st.over] + " wins";
        ctx.fillText(txt, W / 2, H / 2);
      }
      ctx.textAlign = "left";
    }
    var shown = false;
    api.loop(function (dt) {
      update(dt);
      if (host && net) { sendT += dt; if (sendT > 0.05) { sendT = 0; net.send({ st: st }); } }
      draw();
      if (st.over >= 0 && !shown) {
        shown = true;
        api.status("<b>Game over.</b> <button type=button class=g-again2>Play again</button>");
        api.root.querySelector(".g-again2").onclick = api.restart;
      }
    });
  });
} });
