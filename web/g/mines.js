// Mines: open every safe square. Numbers tell how many mines touch that square.
ArkGames.register("mines", { start: function (api) {
  var LEVELS = [["Easy", 9, 9, 10], ["Medium", 12, 12, 24], ["Hard", 16, 16, 40]];
  var row = api.el("div", { "class": "g-row" });
  api.stage.appendChild(row);
  LEVELS.forEach(function (l, i) { var b = api.el("button", { type: "button" }, l[0] + " (" + l[3] + " mines)"); b.onclick = function () { row.remove(); play(i); }; row.appendChild(b); });
  api.status("Choose a size.");
  function play(li) {
    var L = LEVELS[li], W = L[1], H = L[2], M = L[3];
    var cells = [], first = true, over = false, flagMode = false, opened = 0, t0 = 0, timer;
    var bar = api.el("div", { "class": "g-row" });
    var flagBtn = api.el("button", { type: "button", "class": "secondary" }, "⛏ Dig mode");
    flagBtn.onclick = function () { flagMode = !flagMode; flagBtn.textContent = flagMode ? "🚩 Flag mode" : "⛏ Dig mode"; };
    var info = api.el("span", { style: "font-weight:700" });
    bar.appendChild(flagBtn); bar.appendChild(info);
    api.stage.appendChild(bar);
    var box = api.el("div", { "class": "g-grid", style: "grid-template-columns:repeat(" + W + ",1fr);width:min(100%," + (W * 36) + "px);margin:0 auto" });
    api.stage.appendChild(box);
    for (var i = 0; i < W * H; i++) {
      var c = { mine: false, open: false, flag: false, n: 0, el: api.el("button", { type: "button", "class": "g-cell", style: "background:#8fa3bf;font-size:clamp(11px,3vw,18px)" }) };
      (function (k) {
        c.el.onclick = function () { flagMode ? flag(k) : dig(k); };
        c.el.oncontextmenu = function (e) { e.preventDefault(); flag(k); };
        var press;
        c.el.addEventListener("touchstart", function () { press = setTimeout(function () { press = null; flag(k); }, 450); }, { passive: true });
        c.el.addEventListener("touchend", function (e) { if (press) clearTimeout(press); else e.preventDefault(); });
      })(i);
      cells.push(c); box.appendChild(c.el);
    }
    function nb(k) { var x = k % W, y = Math.floor(k / W), out = []; for (var dy = -1; dy <= 1; dy++) for (var dx = -1; dx <= 1; dx++) { var nx = x + dx, ny = y + dy; if ((dx || dy) && nx >= 0 && ny >= 0 && nx < W && ny < H) out.push(ny * W + nx); } return out; }
    function lay(safe) {
      var banned = nb(safe).concat([safe]), spots = [];
      for (var k = 0; k < W * H; k++) if (banned.indexOf(k) < 0) spots.push(k);
      api.shuffle(spots).slice(0, M).forEach(function (k) { cells[k].mine = true; });
      cells.forEach(function (c, k) { c.n = nb(k).filter(function (j) { return cells[j].mine; }).length; });
      t0 = Date.now(); timer = api.every(500, upd);
    }
    function upd() { var flags = cells.filter(function (c) { return c.flag; }).length; info.textContent = "💣 " + (M - flags) + "   ⏱ " + (t0 ? Math.floor((Date.now() - t0) / 1000) : 0) + "s"; }
    function flag(k) { var c = cells[k]; if (over || c.open) return; c.flag = !c.flag; c.el.textContent = c.flag ? "🚩" : ""; api.beep(500, 20); upd(); }
    function dig(k) {
      var c = cells[k];
      if (over || c.flag) return;
      if (first) { first = false; lay(k); }
      if (c.open) { // chord: open neighbours if flags match
        var f = nb(k).filter(function (j) { return cells[j].flag; }).length;
        if (f === c.n) nb(k).forEach(function (j) { if (!cells[j].open && !cells[j].flag) dig(j); });
        return;
      }
      if (c.mine) { lose(k); return; }
      var stack = [k];
      while (stack.length) {
        var j = stack.pop(), d = cells[j];
        if (d.open || d.flag) continue;
        d.open = true; opened++;
        d.el.style.background = "var(--card)"; d.el.style.cursor = "default";
        d.el.textContent = d.n || "";
        d.el.style.color = ["", "#2e86de", "#27ae60", "#c0392b", "#8e44ad", "#b9770e", "#16a085", "#2c3e50", "#7f8c8d"][d.n];
        if (!d.n) nb(j).forEach(function (q) { if (!cells[q].open) stack.push(q); });
      }
      api.beep(600, 15);
      if (opened === W * H - M) win();
    }
    function lose(k) {
      over = true; clearInterval(timer);
      cells.forEach(function (c) { if (c.mine) { c.el.textContent = "💣"; c.el.style.background = "#f5b7b1"; } else if (c.flag) c.el.textContent = "❌"; });
      cells[k].el.style.background = "#e74c3c"; api.beep(120, 400);
      api.status("💥 Boom! <button type=button class=g-again2>Try again</button>");
      api.root.querySelector(".g-again2").onclick = api.restart;
    }
    function win() {
      over = true; clearInterval(timer);
      var secs = Math.max(1, Math.round((Date.now() - t0) / 1000));
      cells.forEach(function (c) { if (c.mine) c.el.textContent = "🚩"; });
      api.beep(990, 300);
      api.over({ title: "Field cleared!", score: Math.max(1, (li + 1) * 1000 - secs * (3 - li)), text: L[0] + " in " + secs + " seconds" });
    }
    upd();
    api.status("Tap to dig; long-press, right-click or use 🚩 mode to flag. Tap a number to open around it.");
  }
} });
