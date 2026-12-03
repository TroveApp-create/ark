// Tiny offline QR code generator (byte mode, error correction level M, versions 1–10, up to ~210 bytes).
// Enough for web addresses and Wi-Fi join codes. Usage: QR.svg("http://ark.local", 6) → "<svg …>".
(function () {
  "use strict";
  // per version: EC codewords per block, [[block count, data codewords per block], …]
  var EC = { 1: [10, [[1, 16]]], 2: [16, [[1, 28]]], 3: [26, [[1, 44]]], 4: [18, [[2, 32]]], 5: [24, [[2, 43]]],
    6: [16, [[4, 27]]], 7: [18, [[4, 31]]], 8: [22, [[2, 38], [2, 39]]], 9: [22, [[3, 36], [2, 37]]], 10: [26, [[4, 43], [1, 44]]] };
  var ALIGN = { 1: [], 2: [6, 18], 3: [6, 22], 4: [6, 26], 5: [6, 30], 6: [6, 34], 7: [6, 22, 38], 8: [6, 24, 42], 9: [6, 26, 46], 10: [6, 28, 50] };
  var EXP = [], LOG = [], x = 1, i;
  for (i = 0; i < 255; i++) { EXP[i] = x; LOG[x] = i; x <<= 1; if (x & 256) x ^= 0x11d; }
  for (i = 255; i < 512; i++) EXP[i] = EXP[i - 255];
  function mul(a, b) { return a && b ? EXP[LOG[a] + LOG[b]] : 0; }
  function generator(n) {
    var g = [1];
    for (var k = 0; k < n; k++) {
      var next = new Array(g.length + 1).fill(0);
      for (var j = 0; j < g.length; j++) { next[j] ^= g[j]; next[j + 1] ^= mul(g[j], EXP[k]); }
      g = next;
    }
    return g;
  }
  function remainder(data, n) {
    var gen = generator(n), res = data.concat(new Array(n).fill(0));
    for (var k = 0; k < data.length; k++) {
      var c = res[k];
      if (c) for (var j = 0; j < gen.length; j++) res[k + j] ^= mul(gen[j], c);
    }
    return res.slice(data.length);
  }
  function utf8(s) { return Array.from(new TextEncoder().encode(s)); }
  function bit(v, k) { return ((v >>> k) & 1) !== 0; }

  function encode(text) {
    var bytes = utf8(text), ver, cap;
    for (ver = 1; ver <= 10; ver++) {
      cap = EC[ver][1].reduce(function (a, b) { return a + b[0] * b[1]; }, 0);
      if (4 + (ver < 10 ? 8 : 16) + 8 * bytes.length <= cap * 8) break;
    }
    if (ver > 10) throw new Error("text too long for a QR code");
    var bits = [];
    function put(v, n) { for (var k = n - 1; k >= 0; k--) bits.push((v >>> k) & 1); }
    put(4, 4); put(bytes.length, ver < 10 ? 8 : 16);
    bytes.forEach(function (b) { put(b, 8); });
    put(0, Math.min(4, cap * 8 - bits.length));
    while (bits.length % 8) bits.push(0);
    var data = [];
    for (var k = 0; k < bits.length; k += 8) data.push(parseInt(bits.slice(k, k + 8).join(""), 2));
    for (var pad = 0xec; data.length < cap; pad ^= 0xec ^ 0x11) data.push(pad);
    // split into blocks, add error correction, interleave
    var eccLen = EC[ver][0], blocks = [], pos = 0;
    EC[ver][1].forEach(function (g) { for (var b = 0; b < g[0]; b++) { var d = data.slice(pos, pos + g[1]); pos += g[1]; blocks.push({ d: d, e: remainder(d, eccLen) }); } });
    var out = [], maxD = Math.max.apply(null, blocks.map(function (b) { return b.d.length; }));
    for (k = 0; k < maxD; k++) blocks.forEach(function (b) { if (k < b.d.length) out.push(b.d[k]); });
    for (k = 0; k < eccLen; k++) blocks.forEach(function (b) { out.push(b.e[k]); });
    return { ver: ver, codewords: out };
  }

  function build(text) {
    var enc = encode(text), ver = enc.ver, size = ver * 4 + 17;
    var m = [], fn = [];
    for (var y = 0; y < size; y++) { m.push(new Array(size).fill(false)); fn.push(new Array(size).fill(false)); }
    function set(x, y, dark) { m[y][x] = dark; fn[y][x] = true; }
    for (var k = 0; k < size; k++) { set(6, k, k % 2 === 0); set(k, 6, k % 2 === 0); }
    [[3, 3], [size - 4, 3], [3, size - 4]].forEach(function (c) {
      for (var dy = -4; dy <= 4; dy++) for (var dx = -4; dx <= 4; dx++) {
        var d = Math.max(Math.abs(dx), Math.abs(dy)), xx = c[0] + dx, yy = c[1] + dy;
        if (xx >= 0 && xx < size && yy >= 0 && yy < size) set(xx, yy, d !== 2 && d !== 4);
      }
    });
    var al = ALIGN[ver], last = al.length - 1;
    for (var a = 0; a < al.length; a++) for (var b = 0; b < al.length; b++) {
      if ((a === 0 && b === 0) || (a === 0 && b === last) || (a === last && b === 0)) continue;
      for (var dy2 = -2; dy2 <= 2; dy2++) for (var dx2 = -2; dx2 <= 2; dx2++) set(al[a] + dx2, al[b] + dy2, Math.max(Math.abs(dx2), Math.abs(dy2)) !== 1);
    }
    function format(mask) {
      var data = (0 << 3) | mask, rem = data;  // level M = 0
      for (var j = 0; j < 10; j++) rem = (rem << 1) ^ ((rem >>> 9) * 0x537);
      var bits = ((data << 10) | rem) ^ 0x5412;
      for (j = 0; j <= 5; j++) set(8, j, bit(bits, j));
      set(8, 7, bit(bits, 6)); set(8, 8, bit(bits, 7)); set(7, 8, bit(bits, 8));
      for (j = 9; j < 15; j++) set(14 - j, 8, bit(bits, j));
      for (j = 0; j < 8; j++) set(size - 1 - j, 8, bit(bits, j));
      for (j = 8; j < 15; j++) set(8, size - 15 + j, bit(bits, j));
      set(8, size - 8, true);
    }
    format(0);
    if (ver >= 7) {
      var rem = ver;
      for (k = 0; k < 12; k++) rem = (rem << 1) ^ ((rem >>> 11) * 0x1f25);
      var vb = (ver << 12) | rem;
      for (k = 0; k < 18; k++) { var bb = bit(vb, k), p = size - 11 + (k % 3), q = Math.floor(k / 3); set(p, q, bb); set(q, p, bb); }
    }
    // data, zig-zag from the bottom right
    var cw = enc.codewords, n = 0;
    for (var right = size - 1; right >= 1; right -= 2) {
      if (right === 6) right = 5;
      for (var vert = 0; vert < size; vert++) for (var j = 0; j < 2; j++) {
        var xx = right - j, up = ((right + 1) & 2) === 0, yy = up ? size - 1 - vert : vert;
        if (!fn[yy][xx] && n < cw.length * 8) { m[yy][xx] = bit(cw[n >>> 3], 7 - (n & 7)); n++; }
      }
    }
    var MASKS = [function (x, y) { return (x + y) % 2 === 0; }, function (x, y) { return y % 2 === 0; },
      function (x) { return x % 3 === 0; }, function (x, y) { return (x + y) % 3 === 0; },
      function (x, y) { return (Math.floor(x / 3) + Math.floor(y / 2)) % 2 === 0; }, function (x, y) { return x * y % 2 + x * y % 3 === 0; },
      function (x, y) { return (x * y % 2 + x * y % 3) % 2 === 0; }, function (x, y) { return ((x + y) % 2 + x * y % 3) % 2 === 0; }];
    function applyMask(k) { for (var y = 0; y < size; y++) for (var x = 0; x < size; x++) if (!fn[y][x] && MASKS[k](x, y)) m[y][x] = !m[y][x]; }
    function penalty() {
      var p = 0, dark = 0, y, x, run;
      for (y = 0; y < size; y++) {
        run = 1;
        for (x = 1; x <= size; x++) {
          if (x < size && m[y][x] === m[y][x - 1]) run++; else { if (run >= 5) p += run - 2; run = 1; }
        }
      }
      for (x = 0; x < size; x++) {
        run = 1;
        for (y = 1; y <= size; y++) {
          if (y < size && m[y][x] === m[y - 1][x]) run++; else { if (run >= 5) p += run - 2; run = 1; }
        }
      }
      for (y = 0; y < size - 1; y++) for (x = 0; x < size - 1; x++) {
        var c = m[y][x];
        if (c === m[y][x + 1] && c === m[y + 1][x] && c === m[y + 1][x + 1]) p += 3;
      }
      for (y = 0; y < size; y++) for (x = 0; x < size; x++) if (m[y][x]) dark++;
      return p + Math.floor(Math.abs(dark * 20 - size * size * 10) / (size * size)) * 10;
    }
    var best = 0, bestP = Infinity;
    for (k = 0; k < 8; k++) {
      applyMask(k); format(k);
      var pk = penalty();
      if (pk < bestP) { bestP = pk; best = k; }
      applyMask(k);  // undo
    }
    applyMask(best); format(best);
    return m;
  }

  function svg(text, scale) {
    var m = build(text), size = m.length, q = 4, s = scale || 6, d = "";
    for (var y = 0; y < size; y++) for (var x = 0; x < size; x++) if (m[y][x]) d += "M" + (x + q) + " " + (y + q) + "h1v1h-1z";
    var w = (size + 2 * q);
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + w + " " + w + '" width="' + w * s + '" height="' + w * s +
      '" shape-rendering="crispEdges"><rect width="100%" height="100%" fill="#fff"/><path d="' + d + '" fill="#000"/></svg>';
  }

  var api = { svg: svg, matrix: build };
  if (typeof module !== "undefined") module.exports = api; else window.QR = api;
})();
