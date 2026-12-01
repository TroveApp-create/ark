// Echo: watch the lights and tones, then repeat the sequence. It grows by one each round.
ArkGames.register("echo", { start: function (api) {
  var PADS = [["#27ae60", "#58d68d", 330], ["#c0392b", "#f1948a", 392], ["#f1c40f", "#f9e79f", 494], ["#2e86de", "#85c1e9", 587]];
  var seq = [], pos = 0, busy = true, over = false;
  var box = api.el("div", { "class": "g-grid", style: "grid-template-columns:1fr 1fr;width:min(100%,380px);margin:0 auto;gap:14px;padding:14px;background:#10141c;border-radius:50%" });
  api.stage.appendChild(box);
  var els = PADS.map(function (p, k) {
    var el = api.el("button", { type: "button", "class": "g-cell", style: "background:" + p[0] + ";border-radius:" + ["100% 10px 10px 10px", "10px 100% 10px 10px", "10px 10px 10px 100%", "10px 10px 100% 10px"][k] });
    el.onclick = function () { press(k); };
    box.appendChild(el); return el;
  });
  var info = api.el("p", { style: "text-align:center;font-size:20px;font-weight:700" });
  api.stage.appendChild(info);
  function light(k, ms) {
    els[k].style.background = PADS[k][1]; api.beep(PADS[k][2], ms - 40, 0.06);
    api.after(ms, function () { els[k].style.background = PADS[k][0]; });
  }
  function playSeq() {
    busy = true; pos = 0; info.textContent = "Watch… (" + seq.length + ")";
    var speed = Math.max(260, 600 - seq.length * 20);
    seq.forEach(function (k, i) { api.after(600 + i * speed, function () { light(k, speed - 80); }); });
    api.after(600 + seq.length * speed, function () { busy = false; info.textContent = "Your turn (" + seq.length + ")"; });
  }
  function next() { seq.push(api.rnd(4)); playSeq(); }
  function press(k) {
    if (busy || over) return;
    light(k, 250);
    if (k !== seq[pos]) { over = true; api.beep(110, 600); info.textContent = "Wrong!"; api.over({ score: seq.length - 1, label: "Longest sequence", text: "You repeated " + (seq.length - 1) + " in a row." }); return; }
    pos++;
    if (pos === seq.length) { busy = true; api.after(700, next); }
  }
  api.listen(window, "keydown", function (e) { var k = "1234".indexOf(e.key); if (k >= 0) press(k); });
  api.status("Repeat the pattern by tapping the colors (or keys 1–4).");
  api.after(300, next);
} });
