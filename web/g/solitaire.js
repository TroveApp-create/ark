// Solitaire (Klondike patience): build four piles from Ace to King, one per suit.
ArkGames.register("solitaire", { start: function (api) {
  var SUITS = ["♠", "♥", "♦", "♣"], RANKS = ["", "A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"];
  var row = api.el("div", { "class": "g-row" });
  api.stage.appendChild(row);
  [[1, "Turn 1 card (easier)"], [3, "Turn 3 cards (classic)"]].forEach(function (o) { var b = api.el("button", { type: "button" }, o[1]); b.onclick = function () { row.remove(); play(o[0]); }; row.appendChild(b); });
  api.status("Choose how many cards to turn from the stock.");
  function red(c) { return c.s === 1 || c.s === 2; }
  function play(DRAW) {
    var deck = [];
    for (var s = 0; s < 4; s++) for (var r = 1; r <= 13; r++) deck.push({ s: s, r: r, up: false });
    api.shuffle(deck);
    var tab = [], found = [[], [], [], []], waste = [], stock, sel = null, score = 0, moves = 0, t0 = Date.now(), history = [], done = false;
    for (var i = 0; i < 7; i++) { tab.push(deck.splice(0, i + 1)); tab[i][i].up = true; }
    stock = deck;
    var wrap = api.el("div", { style: "position:relative" });
    api.stage.appendChild(wrap);
    var tools = api.el("div", { "class": "g-row" });
    var undoB = api.el("button", { type: "button", "class": "secondary" }, "↶ Undo"), autoB = api.el("button", { type: "button", "class": "secondary" }, "⇧ Auto-finish");
    tools.appendChild(undoB); tools.appendChild(autoB); api.stage.appendChild(tools);
    function snap() { history.push(JSON.stringify([tab, found, waste, stock, score])); if (history.length > 200) history.shift(); }
    undoB.onclick = function () { if (!history.length || done) return; var h = JSON.parse(history.pop()); tab = h[0]; found = h[1]; waste = h[2]; stock = h[3]; score = h[4]; sel = null; draw(); };
    autoB.onclick = function () { var guard = 0; while (autoStep() && guard++ < 60) { } draw(); checkWin(); };
    function canTab(card, col) {
      var pile = tab[col];
      if (!pile.length) return card.r === 13;
      var top = pile[pile.length - 1];
      return top.up && top.r === card.r + 1 && red(top) !== red(card);
    }
    function canFound(card, f) {
      var pile = found[f];
      return pile.length ? pile[pile.length - 1].s === card.s && pile[pile.length - 1].r === card.r - 1 : card.r === 1 && f === card.s; // each suit has its own pile
    }
    function cardsAt(src) { // list of cards that would move
      if (src.t === "w") return waste.length ? [waste[waste.length - 1]] : [];
      if (src.t === "f") return found[src.i].length ? [found[src.i][found[src.i].length - 1]] : [];
      return tab[src.i].slice(src.k);
    }
    function remove(src, n) {
      if (src.t === "w") waste.pop(); else if (src.t === "f") found[src.i].pop();
      else { tab[src.i].splice(tab[src.i].length - n, n); var p = tab[src.i]; if (p.length && !p[p.length - 1].up) { p[p.length - 1].up = true; score += 5; } }
    }
    function tryMove(src, dst) {
      var cards = cardsAt(src); if (!cards.length) return false;
      if (dst.t === "f") {
        if (cards.length !== 1 || !canFound(cards[0], dst.i)) return false;
        snap(); remove(src, 1); found[dst.i].push(cards[0]); score += src.t === "f" ? 0 : 10;
      } else {
        if (src.t === "t" && src.i === dst.i) return false;
        if (!canTab(cards[0], dst.i)) return false;
        snap(); remove(src, cards.length); tab[dst.i] = tab[dst.i].concat(cards);
        score += src.t === "w" ? 5 : src.t === "f" ? -15 : 0;
      }
      moves++; api.beep(520, 25); return true;
    }
    function toFoundation(src) {
      var cards = cardsAt(src); if (cards.length !== 1) return false;
      for (var f = 0; f < 4; f++) if (canFound(cards[0], f) && tryMove(src, { t: "f", i: f })) return true;
      return false;
    }
    function autoStep() {
      if (toFoundation({ t: "w" })) return true;
      for (var i = 0; i < 7; i++) if (tab[i].length && toFoundation({ t: "t", i: i, k: tab[i].length - 1 })) return true;
      return false;
    }
    function drawStock() {
      snap();
      if (!stock.length) { stock = waste.reverse().map(function (c) { c.up = false; return c; }); waste = []; score = Math.max(0, score - (DRAW === 1 ? 100 : 20)); }
      else for (var k = 0; k < DRAW && stock.length; k++) { var c = stock.pop(); c.up = true; waste.push(c); }
      sel = null; api.beep(300, 20); draw();
    }
    function click(target) {
      if (done) return;
      if (target.t === "s") return drawStock();
      if (sel) {
        var same = sel.t === target.t && sel.i === target.i && (target.t !== "t" || sel.k === target.k);
        if (same) { toFoundation(sel); sel = null; draw(); checkWin(); return; }
        var dst = target.t === "f" ? { t: "f", i: target.i } : target.t === "t" ? { t: "t", i: target.i } : null;
        if (dst && tryMove(sel, dst)) { sel = null; draw(); checkWin(); return; }
        sel = null;
      }
      if (target.t === "t") { var p = tab[target.i]; if (target.k != null && p[target.k] && p[target.k].up) sel = target; }
      else if (target.t === "w" && waste.length) sel = target;
      else if (target.t === "f" && found[target.i].length) sel = target;
      draw();
    }
    function checkWin() {
      if (found.every(function (f) { return f.length === 13; }) && !done) {
        done = true; var secs = Math.round((Date.now() - t0) / 1000);
        api.beep(990, 400);
        api.over({ title: "You won!", score: score + Math.max(0, 700 - secs), text: moves + " moves, " + Math.floor(secs / 60) + " min " + secs % 60 + " s" });
      }
    }
    function cardHtml(c, extra) { // extra may hold data attributes and one style="..."
      extra = extra || "";
      var m = extra.match(/style="([^"]*)"/), style = m ? m[1] : "", rest = extra.replace(/style="[^"]*"/, "");
      if (!c.up) return '<div class="sol-card back" style="' + style + '" ' + rest + "></div>";
      return '<div class="sol-card" style="color:' + (red(c) ? "#c0392b" : "#1d1d1b") + ";" + style + '" ' + rest + "><b>" + RANKS[c.r] + "</b>" + SUITS[c.s] + '<span class="big">' + SUITS[c.s] + "</span></div>";
    }
    function isSel(t, i, k) { return sel && sel.t === t && sel.i === i && (t !== "t" || k >= sel.k); }
    function draw() {
      var h = '<div class="sol-top">';
      h += '<div class="sol-slot" data-t="s">' + (stock.length ? '<div class="sol-card back"></div><small>' + stock.length + "</small>" : "↺") + "</div>";
      h += '<div class="sol-slot sol-waste" data-t="w">';
      waste.slice(-DRAW).forEach(function (c, k, arr) { h += cardHtml(c, 'style="left:' + k * 18 + "%;" + (k === arr.length - 1 && isSel("w") ? "outline:3px solid #f1c40f;" : "") + '"'); });
      h += '</div><div class="sol-slot" style="visibility:hidden"></div>';
      found.forEach(function (f, i) { h += '<div class="sol-slot" data-t="f" data-i="' + i + '">' + (f.length ? cardHtml(f[f.length - 1], isSel("f", i) ? 'style="outline:3px solid #f1c40f"' : "") : '<span class="ghost">' + SUITS[i] + "</span>") + "</div>"; });
      h += '</div><div class="sol-tab">';
      tab.forEach(function (p, i) {
        h += '<div class="sol-col" data-t="t" data-i="' + i + '">';
        var y = 0;
        p.forEach(function (c, k) { h += cardHtml(c, 'data-t="t" data-i="' + i + '" data-k="' + k + '" style="top:' + y + "px;" + (isSel("t", i, k) ? "outline:3px solid #f1c40f;" : "") + '"'); y += c.up ? 26 : 10; });
        h += "</div>";
      });
      h += "</div>";
      wrap.innerHTML = h;
      api.status("Score " + score + " · moves " + moves + " · tap a card, then where it should go (tap twice to send it up)");
    }
    api.listen(wrap, "click", function (e) {
      var t = e.target.closest("[data-t]"); if (!t) return;
      click({ t: t.dataset.t, i: t.dataset.i != null ? +t.dataset.i : null, k: t.dataset.k != null ? +t.dataset.k : null });
    });
    draw();
  }
  if (!document.getElementById("sol-css")) {
    var css = document.createElement("style"); css.id = "sol-css";
    css.textContent = ".sol-top,.sol-tab{display:grid;grid-template-columns:repeat(7,1fr);gap:6px}.sol-tab{margin-top:12px;min-height:420px}" +
      ".sol-slot,.sol-col{position:relative;aspect-ratio:5/7;border-radius:8px;background:#0e5a3a33;display:flex;align-items:center;justify-content:center;font-size:24px;color:#0e5a3a88;cursor:pointer}" +
      ".sol-col{aspect-ratio:auto;min-height:100px;background:transparent;align-items:flex-start}.sol-col::before{content:'';position:absolute;inset:0 0 auto 0;aspect-ratio:5/7;border-radius:8px;background:#0e5a3a33}" +
      ".sol-card{position:absolute;left:0;top:0;width:100%;aspect-ratio:5/7;background:#fff;border:1px solid #999;border-radius:8px;padding:2px 4px;font-size:clamp(11px,2.6vw,17px);line-height:1.1;box-shadow:0 1px 3px #0003;cursor:pointer;overflow:hidden}" +
      ".sol-card .big{position:absolute;right:4px;bottom:2px;font-size:clamp(16px,5vw,32px)}.sol-card.back{background:repeating-linear-gradient(45deg,#2e86de,#2e86de 6px,#1b4f72 6px,#1b4f72 12px)}" +
      ".sol-waste .sol-card{width:82%}.sol-slot small{position:absolute;bottom:-18px;font-size:12px;color:var(--muted)}.sol-slot .ghost{font-size:30px}";
    document.head.appendChild(css);
  }
} });
