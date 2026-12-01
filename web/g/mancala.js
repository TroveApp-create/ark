// Mancala (Kalah rules): pick a pit and sow its seeds one by one counter-clockwise.
// Land in your store: go again. Land in an empty pit on your side: capture the seeds opposite.
ArkGames.register("mancala", { start: function (api) {
  // pits 0-5 = player 0, 6 = store 0, 7-12 = player 1, 13 = store 1
  function sideEmpty(b, p) { for (var i = 0; i < 6; i++) if (b[p * 7 + i]) return false; return true; }
  var def = {
    levels: ["Easy", "Normal", "Hard"], colors: ["bottom row", "top row"],
    init: function () { var b = new Array(14).fill(4); b[6] = 0; b[13] = 0; return { b: b, t: 0 }; },
    turn: function (s) { return s.t; },
    moves: function (s) { var m = []; for (var i = 0; i < 6; i++) if (s.b[s.t * 7 + i]) m.push(s.t * 7 + i); return m; },
    apply: function (s, pit) {
      var b = s.b.slice(), seeds = b[pit], i = pit, me = s.t, myStore = me ? 13 : 6, theirStore = me ? 6 : 13;
      b[pit] = 0;
      while (seeds) { i = (i + 1) % 14; if (i === theirStore) continue; b[i]++; seeds--; }
      var again = i === myStore;
      if (!again && b[i] === 1 && i >= me * 7 && i < me * 7 + 6 && b[12 - i]) { b[myStore] += b[12 - i] + 1; b[12 - i] = 0; b[i] = 0; }
      if (sideEmpty(b, 0) || sideEmpty(b, 1)) { for (var k = 0; k < 6; k++) { b[6] += b[k]; b[k] = 0; b[13] += b[7 + k]; b[7 + k] = 0; } }
      return { b: b, t: again ? me : 1 - me };
    },
    result: function (s) {
      if (!(sideEmpty(s.b, 0) && sideEmpty(s.b, 1))) return null;
      return s.b[6] > s.b[13] ? 0 : s.b[13] > s.b[6] ? 1 : "draw";
    },
    ai: function (s, level) {
      if (level === 0) { var ms = def.moves(s); return ms[api.rnd(ms.length)]; }
      return ArkGames.util.search(def, s, level === 1 ? 4 : 7, function (st, me) { return (st.b[me ? 13 : 6] - st.b[me ? 6 : 13]) * 4 + 0.25 * (st.b.slice(me * 7, me * 7 + 6).reduce(function (a, v) { return a + v; }, 0)); });
    },
    render: function (s, ui) {
      var top = ui.flip ? 0 : 1, bottom = 1 - top;
      function pit(i) {
        var mine = ui.canMove && Math.floor(i / 7) === s.t && s.b[i];
        var dots = ""; for (var k = 0; k < Math.min(s.b[i], 15); k++) dots += '<i style="display:inline-block;width:9px;height:9px;border-radius:50%;margin:1px;background:hsl(' + (k * 47 % 360) + ',60%,55%)"></i>';
        return '<button type="button" data-pit="' + i + '" class="g-cell' + (i === ui.last ? " last" : "") + '" style="flex-direction:column;border-radius:50%;background:#a0522d;color:#fff;' + (mine ? "box-shadow:0 0 0 3px #f1c40f;" : "opacity:.92;") + 'font-size:16px;line-height:1"><b>' + s.b[i] + '</b><span style="max-width:90%;line-height:0">' + dots + "</span></button>";
      }
      var row = function (p, rev) { var idx = [0, 1, 2, 3, 4, 5].map(function (k) { return p * 7 + k; }); if (rev) idx.reverse(); return idx.map(pit).join(""); };
      ui.el.innerHTML = '<div style="display:grid;grid-template-columns:1.2fr repeat(6,1fr) 1.2fr;gap:6px;width:min(100%,620px);padding:12px;background:#6d4c41;border-radius:40px;align-items:center">' +
        '<div style="grid-row:span 2;height:100%;border-radius:30px;background:#4e342e;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:26px;font-weight:800">' + s.b[top ? 13 : 6] + "<small style='font-size:11px'>" + (top === 1 ? "top store" : "bottom store") + "</small></div>" +
        row(top, true) +
        '<div style="grid-row:span 2;height:100%;border-radius:30px;background:#4e342e;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:26px;font-weight:800">' + s.b[bottom ? 13 : 6] + "<small style='font-size:11px'>" + (bottom === 1 ? "top store" : "bottom store") + "</small></div>" +
        row(bottom, false) + "</div>" +
        '<p class="meta" style="margin:0">Your pits are on the bottom row; seeds move counter-clockwise into the store on your right.</p>';
      ui.el.querySelectorAll("[data-pit]").forEach(function (b) { b.onclick = function () { var i = +b.dataset.pit; if (ui.canMove && Math.floor(i / 7) === s.t && s.b[i]) ui.move(i); }; });
    }
  };
  api.board(def);
} });
