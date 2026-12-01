// Memory Match: turn over two cards at a time and find all the pairs.
ArkGames.register("memory", { start: function (api) {
  var SYMBOLS = ["🍎", "🐟", "🌲", "⛺", "🔥", "💧", "🌻", "🐝", "🦉", "🐢", "⭐", "🌙", "🍄", "🐞", "🥕", "🧭"];
  var row = api.el("div", { "class": "g-row" });
  api.stage.appendChild(row);
  [[3, 4, "Small"], [4, 5, "Medium"], [4, 8, "Large"]].forEach(function (s) { var b = api.el("button", { type: "button" }, s[2] + " (" + s[0] * s[1] / 2 + " pairs)"); b.onclick = function () { row.remove(); play(s[0], s[1]); }; row.appendChild(b); });
  api.status("Choose a size.");
  function play(R, C) {
    var pairs = R * C / 2, cards = api.shuffle(api.shuffle(SYMBOLS.slice()).slice(0, pairs).concat([]).reduce(function (a, s) { return a.concat([s, s]); }, []));
    var open = [], found = 0, tries = 0, lock = false, t0 = Date.now();
    var box = api.el("div", { "class": "g-grid", style: "grid-template-columns:repeat(" + C + ",1fr);width:min(100%," + C * 90 + "px);margin:0 auto;gap:8px;padding:8px;background:transparent" });
    api.stage.appendChild(box);
    var els = cards.map(function (s, k) {
      var el = api.el("button", { type: "button", "class": "g-cell", style: "background:#2e86de;color:transparent;font-size:clamp(20px,7vw,38px);border-radius:10px" }, s);
      el.onclick = function () { flipCard(k); };
      box.appendChild(el); return el;
    });
    function show(k, on) { els[k].style.background = on ? "#fdfefe" : "#2e86de"; els[k].style.color = on ? "inherit" : "transparent"; }
    function flipCard(k) {
      if (lock || open.indexOf(k) >= 0 || els[k].dataset.done) return;
      show(k, true); open.push(k); api.beep(500, 20);
      if (open.length < 2) return;
      tries++;
      if (cards[open[0]] === cards[open[1]]) {
        open.forEach(function (j) { els[j].dataset.done = 1; els[j].style.background = "#d5f5e3"; });
        open = []; found++; api.beep(880, 80);
        if (found === pairs) { var secs = Math.round((Date.now() - t0) / 1000); api.over({ title: "All pairs found!", score: Math.max(10, pairs * 100 - (tries - pairs) * 10 - secs), text: tries + " tries, " + secs + " seconds" }); }
      } else {
        lock = true;
        api.after(800, function () { open.forEach(function (j) { show(j, false); }); open = []; lock = false; });
      }
      api.status("Pairs found: " + found + " / " + pairs + " · tries: " + tries);
    }
    api.status("Find all " + pairs + " pairs.");
  }
} });
