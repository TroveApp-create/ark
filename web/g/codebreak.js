// Code Breaker: guess the secret code of 4 colors in 10 tries.
// ● = right color in the right place, ○ = right color in the wrong place.
ArkGames.register("codebreak", { start: function (api) {
  var COLORS = ["#e74c3c", "#f1c40f", "#2ecc71", "#3498db", "#9b59b6", "#e67e22"], L = 4, TRIES = 10;
  var secret = [], guesses = [], cur = [], over = false;
  for (var i = 0; i < L; i++) secret.push(api.rnd(COLORS.length));
  var board = api.el("div", { style: "display:flex;flex-direction:column;gap:6px;align-items:center" });
  var palette = api.el("div", { "class": "g-keys" });
  api.stage.appendChild(board); api.stage.appendChild(palette);
  COLORS.forEach(function (c, k) { var b = api.el("button", { type: "button", style: "background:" + c + ";width:52px;height:52px;border-radius:50%;padding:0" }); b.onclick = function () { pick(k); }; palette.appendChild(b); });
  var back = api.el("button", { type: "button", "class": "secondary" }, "⌫"); back.onclick = function () { cur.pop(); draw(); }; palette.appendChild(back);
  var go = api.el("button", { type: "button" }, "Check"); go.onclick = submit; palette.appendChild(go);
  function pick(k) { if (!over && cur.length < L) { cur.push(k); api.beep(400 + k * 60, 30); draw(); } }
  function score(g) {
    var black = 0, white = 0, sa = [], ga = [];
    g.forEach(function (v, i) { if (v === secret[i]) black++; else { sa.push(secret[i]); ga.push(v); } });
    ga.forEach(function (v) { var j = sa.indexOf(v); if (j >= 0) { white++; sa.splice(j, 1); } });
    return [black, white];
  }
  function submit() {
    if (over || cur.length < L) return;
    var s = score(cur); guesses.push({ g: cur, s: s }); cur = [];
    api.beep(s[0] === L ? 990 : 300, 60);
    if (s[0] === L) { over = true; draw(); api.over({ title: "Code cracked!", score: (TRIES + 1 - guesses.length) * 100, text: "in " + guesses.length + " guesses" }); return; }
    if (guesses.length >= TRIES) { over = true; draw(); api.status("Out of tries — the code is shown at the top."); api.over({ title: "Out of guesses", score: 0, save: false, text: "Better luck next time!" }); return; }
    draw();
  }
  function peg(c, size) { return '<span style="display:inline-block;width:' + size + "px;height:" + size + "px;border-radius:50%;margin:2px;background:" + (c == null ? "#d5d8dc" : COLORS[c]) + ';border:2px solid #0003"></span>'; }
  function draw() {
    var html = '<div style="padding:6px 12px;background:#2c3e50;border-radius:10px">' + secret.map(function (c) { return over ? peg(c, 30) : peg(null, 30).replace("#d5d8dc", "#566573"); }).join("") + "</div>";
    for (var r = 0; r < TRIES; r++) {
      var gss = guesses[r], row = gss ? gss.g : r === guesses.length ? cur : [];
      var pegs = ""; for (var i = 0; i < L; i++) pegs += peg(row[i], 30);
      var fb = gss ? "●".repeat(gss.s[0]) + "○".repeat(gss.s[1]) : "";
      html += '<div style="display:flex;align-items:center;gap:10px;' + (r === guesses.length && !over ? "outline:2px solid var(--accent);border-radius:20px;" : "") + '">' +
        '<span style="width:22px;text-align:right;color:var(--muted)">' + (r + 1) + "</span>" + pegs + '<span style="width:70px;font-size:18px;letter-spacing:2px">' + fb + "</span></div>";
    }
    board.innerHTML = html;
  }
  api.status("Pick 4 colors and press Check. ● right color & place · ○ right color, wrong place. Colors can repeat.");
  draw();
} });
