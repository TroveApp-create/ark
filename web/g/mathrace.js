// Math Race: answer as many sums as you can in 60 seconds — alone, or racing friends on the Wi-Fi.
ArkGames.register("mathrace", { start: function (api) {
  var SECS = 60;
  function rng(seed) { return function () { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }; }
  function problem(r, lvl) {
    var ops = lvl < 1 ? ["+", "−"] : lvl < 2 ? ["+", "−", "×"] : ["+", "−", "×", "÷"];
    var op = ops[Math.floor(r() * ops.length)], max = [12, 20, 50][lvl], a = 1 + Math.floor(r() * max), b = 1 + Math.floor(r() * max);
    if (op === "−" && b > a) { var t = a; a = b; b = t; }
    if (op === "×") { a = 2 + Math.floor(r() * (lvl < 2 ? 10 : 12)); b = 2 + Math.floor(r() * 10); }
    if (op === "÷") { b = 2 + Math.floor(r() * 10); a = b * (1 + Math.floor(r() * 10)); }
    var ans = op === "+" ? a + b : op === "−" ? a - b : op === "×" ? a * b : a / b;
    return { q: a + " " + op + " " + b, a: ans };
  }
  api.chooseMode({ solo: "Play alone", cpu: false, local: false, players: 6, min: 2 }).then(function (mode) {
    var levelRow = api.el("div", { "class": "g-row" });
    api.stage.appendChild(levelRow);
    var net = mode.net;
    if (net && net.seat !== 0) { api.status("Waiting for the host to choose a level…"); levelRow.remove(); }
    else ["Easy (+ −)", "Medium (+ − ×)", "Hard (+ − × ÷)"].forEach(function (t, i) {
      var b = api.el("button", { type: "button" }, t);
      b.onclick = function () { levelRow.remove(); var seed = Math.floor(Math.random() * 1e9); if (net) net.send({ go: { lvl: i, seed: seed } }); run(i, seed); };
      levelRow.appendChild(b);
    });
    var others = {};
    if (net) net.on(function (m) {
      if (m.type !== "msg") return;
      if (m.data.go && net.seat !== 0) run(m.data.go.lvl, m.data.go.seed);
      if (m.data.score != null) { others[m.from] = { score: m.data.score, done: m.data.done }; board(); }
    });
    var boardEl = api.el("div", { style: "margin-top:14px" });
    function board() {
      if (!net) return;
      var rows = net.players.map(function (p) { var o = p.n === net.seat ? mine : others[p.n] || { score: 0 }; return { name: p.name, score: o.score, done: o.done }; })
        .sort(function (a, b) { return b.score - a.score; });
      boardEl.innerHTML = "<h3>Race</h3><ol>" + rows.map(function (r) { return "<li><b>" + api.esc(r.name) + "</b> — " + r.score + (r.done ? " ✔" : "") + "</li>"; }).join("") + "</ol>";
    }
    var mine = { score: 0, done: false };
    function run(lvl, seed) {
      var r = rng(seed), p = problem(r, lvl), score = 0, right = 0, wrong = 0, end = Date.now() + SECS * 1000, streak = 0;
      var wrap = api.el("div", { "class": "practice" });
      wrap.innerHTML = '<div class="g-row" style="font-size:20px;font-weight:700"><span class="mr-time"></span><span class="mr-score"></span></div><div class="problem"></div>' +
        '<input inputmode="numeric" autocomplete="off"><div class="fb"></div>';
      api.stage.appendChild(wrap); api.stage.appendChild(boardEl);
      var qEl = wrap.querySelector(".problem"), inp = wrap.querySelector("input"), fb = wrap.querySelector(".fb");
      var tEl = wrap.querySelector(".mr-time"), sEl = wrap.querySelector(".mr-score");
      function show() { qEl.textContent = p.q + " = ?"; sEl.textContent = "Score " + score; }
      show(); inp.focus();
      api.listen(inp, "input", function () {
        if (inp.value === "" || inp.value === "-") return;
        if (+inp.value === p.a) {
          streak++; right++; score += 10 + Math.min(10, streak) * 2; fb.textContent = "✔"; fb.style.color = "#27ae60"; api.beep(800, 40);
          inp.value = ""; p = problem(r, lvl); show();
          mine.score = score; if (net) { net.send({ score: score }); board(); }
        } else if (String(p.a).length <= inp.value.length) {
          streak = 0; wrong++; fb.textContent = "✘ " + p.q + " = " + p.a; fb.style.color = "#c0392b"; api.beep(200, 80);
          inp.value = ""; p = problem(r, lvl); show();
        }
      });
      var tick = api.every(200, function () {
        var left = Math.max(0, Math.ceil((end - Date.now()) / 1000));
        tEl.textContent = "⏱ " + left + "s";
        if (left <= 0) {
          clearInterval(tick); inp.disabled = true; mine.done = true;
          if (net) { net.send({ score: score, done: true }); board(); }
          api.over({ score: score, text: right + " right, " + wrong + " wrong", save: !net });
        }
      });
      api.status(["Easy", "Medium", "Hard"][lvl] + " — type the answer; it moves on by itself.");
      board();
    }
  });
} });
