// Dots & Boxes: take turns drawing a line. Close the fourth side of a box to claim it and go again.
ArkGames.register("dots", { start: function (api) {
  var B = 4; // boxes per side
  function lineIds() { var ids = []; for (var r = 0; r <= B; r++) for (var c = 0; c < B; c++) ids.push("h" + r + "_" + c); for (r = 0; r < B; r++) for (c = 0; c <= B; c++) ids.push("v" + r + "_" + c); return ids; }
  var ALL = lineIds();
  function sides(lines, r, c) { return ["h" + r + "_" + c, "h" + (r + 1) + "_" + c, "v" + r + "_" + c, "v" + r + "_" + (c + 1)].filter(function (k) { return lines[k] != null; }).length; }
  function boxesOf(id) {
    var t = id[0], p = id.slice(1).split("_").map(Number), out = [];
    if (t === "h") { if (p[0] > 0) out.push([p[0] - 1, p[1]]); if (p[0] < B) out.push([p[0], p[1]]); }
    else { if (p[1] > 0) out.push([p[0], p[1] - 1]); if (p[1] < B) out.push([p[0], p[1]]); }
    return out;
  }
  var def = {
    levels: ["Easy", "Normal", "Hard"], colors: ["🔴 red", "🔵 blue"],
    init: function () { return { lines: {}, boxes: {}, t: 0, sc: [0, 0] }; },
    turn: function (s) { return s.t; },
    moves: function (s) { return ALL.filter(function (k) { return s.lines[k] == null; }); },
    apply: function (s, id) {
      var lines = Object.assign({}, s.lines), boxes = Object.assign({}, s.boxes), sc = s.sc.slice(), got = false;
      lines[id] = s.t;
      boxesOf(id).forEach(function (bx) { if (sides(lines, bx[0], bx[1]) === 4) { boxes[bx[0] + "_" + bx[1]] = s.t; sc[s.t]++; got = true; } });
      return { lines: lines, boxes: boxes, t: got ? s.t : 1 - s.t, sc: sc };
    },
    result: function (s) {
      if (s.sc[0] + s.sc[1] < B * B) return null;
      return s.sc[0] > s.sc[1] ? 0 : s.sc[1] > s.sc[0] ? 1 : "draw";
    },
    ai: function (s, level) {
      var ms = def.moves(s);
      var completes = ms.filter(function (id) { return boxesOf(id).some(function (b) { return sides(s.lines, b[0], b[1]) === 3; }); });
      if (completes.length && level > 0) return completes[0];
      var safe = ms.filter(function (id) { return !boxesOf(id).some(function (b) { return sides(s.lines, b[0], b[1]) === 2; }); });
      if (level === 0) return (Math.random() < 0.5 && completes.length ? completes : ms)[api.rnd((Math.random() < 0.5 && completes.length ? completes : ms).length)];
      if (safe.length) return safe[api.rnd(safe.length)];
      if (level === 2 && ms.length <= 14) return ArkGames.util.search(def, s, 4, function (st, me) { return st.sc[me] - st.sc[1 - me]; });
      // give away the smallest chain: pick the move that hands over the fewest boxes
      var best = ms[0], fewest = 99;
      ms.forEach(function (id) { var n = def.apply(s, id); var give = def.moves(n).filter(function (k) { return boxesOf(k).some(function (b) { return sides(n.lines, b[0], b[1]) === 3; }); }).length; if (give < fewest) { fewest = give; best = id; } });
      return best;
    },
    render: function (s, ui) {
      var S = 60, P = 20, size = B * S + 2 * P;
      var col = ["#e74c3c", "#3498db"];
      var svg = '<svg viewBox="0 0 ' + size + " " + size + '" style="width:min(100%,420px);touch-action:manipulation">';
      for (var key in s.boxes) { var rc = key.split("_").map(Number); svg += '<rect x="' + (P + rc[1] * S + 4) + '" y="' + (P + rc[0] * S + 4) + '" width="' + (S - 8) + '" height="' + (S - 8) + '" rx="6" fill="' + col[s.boxes[key]] + '44"/>'; }
      ALL.forEach(function (id) {
        var t = id[0], p = id.slice(1).split("_").map(Number), x1, y1, x2, y2;
        if (t === "h") { x1 = P + p[1] * S; y1 = P + p[0] * S; x2 = x1 + S; y2 = y1; } else { x1 = P + p[1] * S; y1 = P + p[0] * S; x2 = x1; y2 = y1 + S; }
        var owner = s.lines[id];
        svg += '<line x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '" stroke="' + (owner == null ? "#bbb" : col[owner]) + '" stroke-width="' + (owner == null ? 3 : 7) + '" stroke-linecap="round" ' + (owner == null ? 'stroke-dasharray="4 6"' : "") + (id === ui.last ? ' opacity="1" style="filter:drop-shadow(0 0 4px #f1c40f)"' : "") + "/>";
        if (owner == null) svg += '<line data-id="' + id + '" x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '" stroke="transparent" stroke-width="22" style="cursor:pointer"/>';
      });
      for (var r = 0; r <= B; r++) for (var c = 0; c <= B; c++) svg += '<circle cx="' + (P + c * S) + '" cy="' + (P + r * S) + '" r="6" fill="#1d1d1b"/>';
      svg += "</svg>";
      ui.el.innerHTML = '<p style="font-weight:700;margin:0">🔴 ' + s.sc[0] + " · 🔵 " + s.sc[1] + "</p>" + svg;
      ui.el.querySelectorAll("[data-id]").forEach(function (l) { l.addEventListener("click", function () { if (ui.canMove) ui.move(l.getAttribute("data-id")); }); });
    }
  };
  api.board(def);
} });
