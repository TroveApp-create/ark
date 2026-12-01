// Chess: full rules (castling, en passant, promotion, check, checkmate, stalemate, 50-move rule).
// White = player 0 (uppercase), Black = player 1 (lowercase). Square index = row * 8 + col, row 0 = rank 8.
ArkGames.register("chess", { start: function (api) {
  var VAL = { p: 100, n: 320, b: 330, r: 500, q: 900, k: 0 };
  var GLYPH = { p: "♟", n: "♞", b: "♝", r: "♜", q: "♛", k: "♚" };
  var CENTER = [0, 1, 2, 3, 3, 2, 1, 0];
  function color(pc) { return pc ? (pc === pc.toUpperCase() ? 0 : 1) : -1; }
  function init() {
    var rows = ["rnbqkbnr", "pppppppp", "........", "........", "........", "........", "PPPPPPPP", "RNBQKBNR"], b = [];
    rows.forEach(function (r) { r.split("").forEach(function (ch) { b.push(ch === "." ? null : ch); }); });
    return { b: b, t: 0, castle: "KQkq", ep: -1, half: 0 };
  }
  function attacked(b, sq, by) {
    var r = sq >> 3, c = sq & 7;
    function at(rr, cc) { return rr >= 0 && rr < 8 && cc >= 0 && cc < 8 ? b[rr * 8 + cc] : undefined; }
    function is(pc, type) { return pc && color(pc) === by && pc.toLowerCase() === type; }
    var pr = by === 0 ? r + 1 : r - 1;
    if (is(at(pr, c - 1), "p") || is(at(pr, c + 1), "p")) return true;
    var kn = [[1, 2], [2, 1], [-1, 2], [-2, 1], [1, -2], [2, -1], [-1, -2], [-2, -1]];
    for (var i = 0; i < 8; i++) if (is(at(r + kn[i][0], c + kn[i][1]), "n")) return true;
    for (var dr = -1; dr <= 1; dr++) for (var dc = -1; dc <= 1; dc++) if ((dr || dc) && is(at(r + dr, c + dc), "k")) return true;
    var lines = [[1, 0, "rq"], [-1, 0, "rq"], [0, 1, "rq"], [0, -1, "rq"], [1, 1, "bq"], [1, -1, "bq"], [-1, 1, "bq"], [-1, -1, "bq"]];
    for (i = 0; i < 8; i++) {
      var rr = r + lines[i][0], cc = c + lines[i][1];
      while (rr >= 0 && rr < 8 && cc >= 0 && cc < 8) {
        var pc = b[rr * 8 + cc];
        if (pc) { if (color(pc) === by && lines[i][2].indexOf(pc.toLowerCase()) >= 0) return true; break; }
        rr += lines[i][0]; cc += lines[i][1];
      }
    }
    return false;
  }
  function pseudo(s) {
    var b = s.b, me = s.t, out = [];
    function add(f, t) {
      var pc = b[f];
      if (pc.toLowerCase() === "p" && ((t >> 3) === 0 || (t >> 3) === 7)) ["q", "r", "b", "n"].forEach(function (p) { out.push({ f: f, t: t, p: p }); });
      else out.push({ f: f, t: t });
    }
    for (var f = 0; f < 64; f++) {
      var pc = b[f]; if (!pc || color(pc) !== me) continue;
      var type = pc.toLowerCase(), r = f >> 3, c = f & 7;
      if (type === "p") {
        var dir = me === 0 ? -1 : 1, start = me === 0 ? 6 : 1, one = f + dir * 8;
        if (r + dir >= 0 && r + dir < 8 && !b[one]) { add(f, one); if (r === start && !b[one + dir * 8]) add(f, one + dir * 8); }
        [-1, 1].forEach(function (dc) {
          var cc = c + dc, t = (r + dir) * 8 + cc;
          if (cc < 0 || cc > 7 || r + dir < 0 || r + dir > 7) return;
          if ((b[t] && color(b[t]) !== me) || t === s.ep) add(f, t);
        });
      } else if (type === "n" || type === "k") {
        var steps = type === "n" ? [[1, 2], [2, 1], [-1, 2], [-2, 1], [1, -2], [2, -1], [-1, -2], [-2, -1]] : [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]];
        steps.forEach(function (d) { var rr = r + d[0], cc = c + d[1]; if (rr >= 0 && rr < 8 && cc >= 0 && cc < 8 && color(b[rr * 8 + cc]) !== me) add(f, rr * 8 + cc); });
        if (type === "k") {
          var home = me === 0 ? 60 : 4, K = me === 0 ? "K" : "k", Q = me === 0 ? "Q" : "q";
          if (f === home && !attacked(b, f, 1 - me)) {
            if (s.castle.indexOf(K) >= 0 && !b[f + 1] && !b[f + 2] && !attacked(b, f + 1, 1 - me) && !attacked(b, f + 2, 1 - me)) out.push({ f: f, t: f + 2 });
            if (s.castle.indexOf(Q) >= 0 && !b[f - 1] && !b[f - 2] && !b[f - 3] && !attacked(b, f - 1, 1 - me) && !attacked(b, f - 2, 1 - me)) out.push({ f: f, t: f - 2 });
          }
        }
      } else {
        var dirs = type === "r" ? [[1, 0], [-1, 0], [0, 1], [0, -1]] : type === "b" ? [[1, 1], [1, -1], [-1, 1], [-1, -1]] : [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]];
        dirs.forEach(function (d) {
          var rr = r + d[0], cc = c + d[1];
          while (rr >= 0 && rr < 8 && cc >= 0 && cc < 8) {
            var t = rr * 8 + cc;
            if (b[t]) { if (color(b[t]) !== me) out.push({ f: f, t: t }); break; }
            out.push({ f: f, t: t }); rr += d[0]; cc += d[1];
          }
        });
      }
    }
    return out;
  }
  function apply(s, m) {
    var b = s.b.slice(), pc = b[m.f], type = pc.toLowerCase(), me = s.t, captured = b[m.t], ep = -1, castle = s.castle;
    b[m.t] = m.p ? (me === 0 ? m.p.toUpperCase() : m.p) : pc; b[m.f] = null;
    if (type === "p" && m.t === s.ep) { b[m.t + (me === 0 ? 8 : -8)] = null; captured = "p"; }
    if (type === "p" && Math.abs(m.t - m.f) === 16) ep = (m.t + m.f) / 2;
    if (type === "k" && Math.abs(m.t - m.f) === 2) { // castle: move the rook too
      if (m.t > m.f) { b[m.f + 1] = b[m.f + 3]; b[m.f + 3] = null; } else { b[m.f - 1] = b[m.f - 4]; b[m.f - 4] = null; }
    }
    if (type === "k") castle = castle.replace(me === 0 ? /[KQ]/g : /[kq]/g, "");
    [[63, "K"], [56, "Q"], [7, "k"], [0, "q"]].forEach(function (x) { if (m.f === x[0] || m.t === x[0]) castle = castle.replace(x[1], ""); });
    return { b: b, t: 1 - me, castle: castle, ep: ep, half: type === "p" || captured ? 0 : s.half + 1 };
  }
  function inCheck(b, who) { return attacked(b, b.indexOf(who === 0 ? "K" : "k"), 1 - who); }
  function legal(s) { return pseudo(s).filter(function (m) { return !inCheck(apply(s, m).b, s.t); }); }
  function insufficient(b) {
    var rest = b.filter(function (p) { return p && p.toLowerCase() !== "k"; });
    return !rest.length || (rest.length === 1 && "nb".indexOf(rest[0].toLowerCase()) >= 0);
  }
  var cache = { key: null, moves: null };
  function moves(s) { var key = s.b.join() + s.t + s.castle + s.ep; if (cache.key !== key) { cache.key = key; cache.moves = legal(s); } return cache.moves; }
  var def = {
    levels: ["Beginner", "Casual", "Club"], colors: ["White", "Black"],
    init: init, turn: function (s) { return s.t; }, moves: moves, apply: apply,
    result: function (s) {
      if (!moves(s).length) return inCheck(s.b, s.t) ? 1 - s.t : "draw";
      if (s.half >= 100 || insufficient(s.b)) return "draw";
      return null;
    },
    ai: function (s, level) {
      if (level === 0 && Math.random() < 0.35) { var ms = moves(s); return ms[api.rnd(ms.length)]; }
      return ArkGames.util.search(def, s, [1, 2, 3][level], function (st, me) {
        var sc = 0;
        st.b.forEach(function (pc, i) {
          if (!pc) return; var t = pc.toLowerCase(), cl = color(pc), r = i >> 3, c = i & 7, v = VAL[t];
          if (t === "n" || t === "b") v += (CENTER[r] + CENTER[c]) * 4;
          if (t === "p") v += (cl === 0 ? 6 - r : r - 1) * 6 + (c > 1 && c < 6 ? CENTER[r] * 3 : 0);
          if (t === "k") v += (cl === 0 ? (r === 7 ? 10 : 0) : (r === 0 ? 10 : 0));
          sc += cl === me ? v : -v;
        });
        return sc;
      }, function (st, ms) { return ms.sort(function (a, b) { return (st.b[b.t] ? VAL[st.b[b.t].toLowerCase()] : 0) - (st.b[a.t] ? VAL[st.b[a.t].toLowerCase()] : 0); }); });
    },
    render: function (s, ui) {
      var sel = ui.el._sel, ms = ui.canMove ? moves(s) : [];
      ui.el.innerHTML = "";
      var check = inCheck(s.b, s.t), kingSq = s.b.indexOf(s.t === 0 ? "K" : "k");
      var targets = {}; ms.forEach(function (m) { if (m.f === sel) (targets[m.t] = targets[m.t] || []).push(m); });
      var box = api.el("div", { "class": "g-grid", style: "grid-template-columns:repeat(8,1fr);width:min(100%,520px);gap:0;padding:4px;background:#4e342e" });
      for (var r = 0; r < 8; r++) for (var c = 0; c < 8; c++) {
        var i = ui.flip ? (7 - r) * 8 + (7 - c) : r * 8 + c, pc = s.b[i], light = ((i >> 3) + (i & 7)) % 2 === 0;
        var last = ui.last && (ui.last.f === i || ui.last.t === i);
        var cell = api.el("button", { type: "button", "class": "g-cell" + (targets[i] ? " hint" : "") + (i === sel ? " sel" : ""),
          style: "border-radius:0;position:relative;font-size:clamp(22px,8.5vw,46px);line-height:1;background:" + (check && i === kingSq ? "#e74c3c" : last ? (light ? "#f7dc6f" : "#d4ac0d") : light ? "#f0d9b5" : "#b58863") });
        if (pc) cell.innerHTML = '<span style="color:' + (color(pc) === 0 ? "#fdfefe" : "#1d1d1b") + ";text-shadow:" + (color(pc) === 0 ? "0 0 2px #000,0 0 1px #000" : "0 0 2px #fff8") + '">' + GLYPH[pc.toLowerCase()] + "</span>";
        if ((ui.flip ? r === 7 : r === 7)) cell.insertAdjacentHTML("beforeend", '<small style="position:absolute;right:2px;bottom:0;font-size:10px;color:#0008">' + "abcdefgh"[i & 7] + "</small>");
        if (c === 0) cell.insertAdjacentHTML("beforeend", '<small style="position:absolute;left:2px;top:0;font-size:10px;color:#0008">' + (8 - (i >> 3)) + "</small>");
        (function (i) {
          cell.onclick = function () {
            if (!ui.canMove) return;
            if (targets[i]) {
              var opts = targets[i]; ui.el._sel = null;
              if (opts.length === 1) return ui.move(opts[0]);
              var pick = api.el("div", { "class": "g-row" }, "Promote to: ");
              opts.forEach(function (m) { var b = api.el("button", { type: "button", style: "font-size:28px" }, GLYPH[m.p]); b.onclick = function () { ui.move(m); }; pick.appendChild(b); });
              ui.el.appendChild(pick); return;
            }
            if (s.b[i] && color(s.b[i]) === s.t) { ui.el._sel = i; def.render(s, ui); }
          };
        })(i);
        box.appendChild(cell);
      }
      ui.el.appendChild(box);
      if (check && def.result(s) == null) ui.el.appendChild(api.el("p", { style: "font-weight:700;color:#c0392b;margin:0" }, "Check!"));
    }
  };
  api.board(def);
} });
