// Type Fast: words fall from the sky; type them before they land.
ArkGames.register("typefast", { start: function (api) {
  var WORDS = ("water fire shelter rope knife river stone bread salt seed plant tree wood axe saw nail board roof door wall " +
    "bridge garden carrot potato apple honey candle lamp radio map compass north south east west summer winter spring autumn " +
    "rain snow cloud wind storm sun moon star night morning friend family neighbor village market school teacher lesson book " +
    "paper pencil number letter sentence story music song dance game ball chess puzzle bicycle wagon horse sheep goat chicken " +
    "egg milk cheese butter flour sugar kettle bucket shovel hammer bottle basket blanket jacket boots gloves helmet bandage " +
    "medicine doctor healthy clean soap towel mountain valley forest meadow island ocean beach harbor boat sail anchor engine " +
    "battery solar copper wire switch signal message courage patience kindness together tomorrow remember discover").split(" ");
  var W = 560, H = 480;
  var g = api.canvas(W, H), ctx = g.ctx;
  var falling = [], typed = "", score = 0, lives = 5, t = 0, spawnT = 0, over = false, words = 0, keystrokes = 0, start = performance.now();
  var input = api.el("input", { type: "text", autocomplete: "off", autocapitalize: "off", spellcheck: "false", placeholder: "Type here…",
    style: "font-size:22px;padding:8px 12px;border-radius:10px;border:2px solid var(--line);width:min(100%,360px);display:block;margin:10px auto;background:var(--card);color:var(--ink)" });
  api.stage.appendChild(input);
  input.focus();
  api.listen(input, "input", function () {
    typed = input.value.trim().toLowerCase(); keystrokes++;
    var hit = falling.findIndex(function (f) { return f.w === typed; });
    if (hit >= 0) {
      var f = falling[hit]; falling.splice(hit, 1);
      score += f.w.length * 10 + Math.round((H - f.y) / 20); words++; input.value = ""; typed = ""; api.beep(880, 40);
    }
  });
  api.listen(g.canvas, "click", function () { input.focus(); });
  api.status("Type each falling word and it disappears. Don't let 5 words land.");
  function spawn() {
    var w = WORDS[api.rnd(WORDS.length)];
    ctx.font = "bold 20px system-ui";
    var width = ctx.measureText(w).width;
    falling.push({ w: w, x: 10 + Math.random() * (W - width - 20), y: 0, v: 28 + Math.min(70, t * 1.3) + Math.random() * 12 });
  }
  api.loop(function (dt) {
    if (over) return false;
    t += dt; spawnT -= dt;
    if (spawnT <= 0) { spawn(); spawnT = Math.max(0.9, 2.6 - t / 40); }
    falling.forEach(function (f) { f.y += f.v * dt; });
    for (var i = falling.length - 1; i >= 0; i--) if (falling[i].y > H - 30) { falling.splice(i, 1); lives--; api.beep(150, 150); }
    ctx.fillStyle = "#10141c"; ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = "#c0392b"; ctx.fillRect(0, H - 30, W, 30);
    ctx.font = "bold 20px system-ui";
    falling.forEach(function (f) {
      var match = typed && f.w.indexOf(typed) === 0 ? typed.length : 0;
      ctx.fillStyle = "#2ecc71"; ctx.fillText(f.w.slice(0, match), f.x, f.y);
      ctx.fillStyle = "#ecf0f1"; ctx.fillText(f.w.slice(match), f.x + ctx.measureText(f.w.slice(0, match)).width, f.y);
    });
    var mins = (performance.now() - start) / 60000;
    ctx.fillStyle = "#cfd8e3"; ctx.font = "bold 16px system-ui";
    ctx.fillText("Score " + score + "   Words " + words + "   " + Math.round(words / Math.max(mins, 0.1)) + " wpm   " + "❤".repeat(Math.max(0, lives)), 10, 22);
    if (lives <= 0) { over = true; input.disabled = true; api.over({ score: score, text: words + " words, about " + Math.round(words / Math.max(mins, 0.1)) + " words per minute" }); }
  });
} });
