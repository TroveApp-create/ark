// Minimal, dependency-free Markdown renderer for the Ark Handbook.
(function () {
  function esc(s) { return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
  function slug(s) { return s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, ""); }
  function inline(s) {
    s = esc(s);
    s = s.replace(/`([^`]+)`/g, "<code>$1</code>");
    s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    s = s.replace(/(^|[^*])\*([^*\s][^*]*)\*/g, "$1<em>$2</em>");
    s = s.replace(/!\[([^\]]*)\]\(([^)\s]+)\)/g, '<img src="$2" alt="$1" loading="lazy">');
    s = s.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, '<a href="$2">$1</a>');
    return s;
  }
  function render(md) {
    var lines = md.replace(/\r/g, "").split("\n"), out = [], i = 0;
    while (i < lines.length) {
      var l = lines[i];
      if (/^```/.test(l)) {
        var code = []; i++;
        while (i < lines.length && !/^```/.test(lines[i])) code.push(esc(lines[i++]));
        i++; out.push("<pre><code>" + code.join("\n") + "</code></pre>"); continue;
      }
      var img = l.match(/^!\[([^\]]*)\]\(([^)\s]+)\)\s*$/);
      if (img) {  // pictures on their own lines become captioned figures; several in a row form a gallery
        var figs = [];
        while (i < lines.length && (img = lines[i].match(/^!\[([^\]]*)\]\(([^)\s]+)\)\s*$/))) {
          var photo = img[2].indexOf("/media/") === 0;
          figs.push('<figure>' + (photo ? '<a href="' + esc(img[2]) + '" target="_blank">' : "") +
            '<img src="' + esc(img[2]) + '" alt="' + esc(img[1]) + '" loading="lazy"' +
            (photo ? ' onerror="this.closest(\'figure\').remove()">' + "</a>" : ">") +
            "<figcaption>" + inline(img[1]) + "</figcaption></figure>");
          i++;
        }
        out.push(figs.length > 1 ? '<div class="gallery">' + figs.join("") + "</div>" : figs[0]);
        continue;
      }
      var h = l.match(/^(#{1,4})\s+(.*)$/);
      if (h) { var n = h[1].length; out.push("<h" + n + ' id="' + slug(h[2]) + '">' + inline(h[2]) + "</h" + n + ">"); i++; continue; }
      if (/^\s*\|/.test(l)) {
        var rows = [];
        while (i < lines.length && /^\s*\|/.test(lines[i])) rows.push(lines[i++]);
        var cells = function (r) { return r.trim().replace(/^\||\|$/g, "").split("|").map(function (c) { return c.trim(); }); };
        var t = "<table><thead><tr>" + cells(rows[0]).map(function (c) { return "<th>" + inline(c) + "</th>"; }).join("") + "</tr></thead><tbody>";
        rows.slice(/^[\s|:-]+$/.test(rows[1] || "") ? 2 : 1).forEach(function (r) {
          t += "<tr>" + cells(r).map(function (c) { return "<td>" + inline(c) + "</td>"; }).join("") + "</tr>";
        });
        out.push(t + "</tbody></table>"); continue;
      }
      if (/^>\s?/.test(l)) {
        var q = [];
        while (i < lines.length && /^>\s?/.test(lines[i])) q.push(lines[i++].replace(/^>\s?/, ""));
        out.push("<blockquote>" + render(q.join("\n")) + "</blockquote>"); continue;
      }
      if (/^\s*([-*]|\d+\.)\s+/.test(l)) {
        var ordered = /^\s*\d+\./.test(l), items = [];
        while (i < lines.length && /^\s*([-*]|\d+\.)\s+/.test(lines[i])) {
          var item = lines[i++].replace(/^\s*([-*]|\d+\.)\s+/, "");
          while (i < lines.length && /^\s{2,}\S/.test(lines[i]) && !/^\s*([-*]|\d+\.)\s+/.test(lines[i])) item += " " + lines[i++].trim();
          items.push("<li>" + inline(item) + "</li>");
        }
        out.push((ordered ? "<ol>" : "<ul>") + items.join("") + (ordered ? "</ol>" : "</ul>")); continue;
      }
      if (/^:::quiz/.test(l)) {
        // ? question / + right choice / - wrong choice / = typed answer (alternatives with |)
        var qs = [], cur = null; i++;
        while (i < lines.length && !/^:::/.test(lines[i])) {
          var t = lines[i++], m = t.match(/^([?+\-=])\s*(.*)$/);
          if (!m) continue;
          if (m[1] === "?") { cur = { q: m[2], opts: [], typed: null }; qs.push(cur); }
          else if (cur && m[1] === "=") cur.typed = m[2].split("|").map(function (x) { return x.trim().toLowerCase(); });
          else if (cur) cur.opts.push({ t: m[2], ok: m[1] === "+" });
        }
        i++;
        var qid = "q" + Math.random().toString(36).slice(2, 8);
        out.push('<div class="quiz" data-quiz="' + encodeURIComponent(JSON.stringify(qs)) + '" id="' + qid + '"></div>');
        continue;
      }
      if (/^:::answers/.test(l)) {
        var a = []; i++;
        while (i < lines.length && !/^:::/.test(lines[i])) a.push(lines[i++]);
        i++; out.push('<details class="answers"><summary>' + (window.T ? T("Show answers") : "Show answers") + '</summary>' + render(a.join("\n")) + "</details>"); continue;
      }
      if (/^\s*$/.test(l)) { i++; continue; }
      if (/^---+$/.test(l)) { out.push("<hr>"); i++; continue; }
      var p = [];
      while (i < lines.length && !/^\s*$/.test(lines[i]) && !/^(#|```|>|\s*\||\s*([-*]|\d+\.)\s|:::)/.test(lines[i])) p.push(lines[i++]);
      out.push("<p>" + inline(p.join(" ")) + "</p>");
    }
    return out.join("\n");
  }
  window.renderMarkdown = render;
  // turn quiz placeholders into interactive quizzes (call after inserting rendered HTML)
  window.activateQuizzes = function (root, key) {
    [].forEach.call(root.querySelectorAll(".quiz"), function (box, n) {
      var qs = JSON.parse(decodeURIComponent(box.dataset.quiz)), store = "quiz:" + key + ":" + n;
      function shuffle(a) { return a.map(function (x) { return [Math.random(), x]; }).sort().map(function (x) { return x[1]; }); }
      var best = localStorage.getItem(store);
      box.innerHTML = '<h3>✏️ Quiz' + (best ? ' <small class="meta">best: ' + best + "</small>" : "") + "</h3>" + qs.map(function (q, k) {
        var body = q.typed ? '<input class="qa" autocomplete="off">' :
          shuffle(q.opts).map(function (o) { return '<label class="qo"><input type="radio" name="' + box.id + k + '" value="' + (o.ok ? 1 : 0) + '"> ' + esc(o.t) + "</label>"; }).join("");
        return '<div class="qq" data-k="' + k + '"><p><b>' + (k + 1) + ".</b> " + esc(q.q) + "</p>" + body + '<div class="qf"></div></div>';
      }).join("") + '<p><button class="qcheck">Check my answers</button> <button class="secondary qretry">Try again</button></p><p class="qscore"></p>';
      box.querySelector(".qcheck").onclick = function () {
        var right = 0;
        [].forEach.call(box.querySelectorAll(".qq"), function (el) {
          var q = qs[+el.dataset.k], ok, fb = el.querySelector(".qf");
          if (q.typed) {
            var v = el.querySelector(".qa").value.trim().toLowerCase().replace(/\s+/g, " ");
            ok = q.typed.indexOf(v) >= 0;
            fb.textContent = ok ? "✅" : "❌ Answer: " + q.typed[0];
          } else {
            var c = el.querySelector("input:checked");
            ok = !!c && c.value === "1";
            fb.textContent = ok ? "✅" : "❌ Answer: " + q.opts.filter(function (o) { return o.ok; })[0].t;
          }
          fb.className = "qf " + (ok ? "good" : "bad");
          right += ok;
        });
        var score = right + " / " + qs.length, pct = Math.round(100 * right / qs.length);
        box.querySelector(".qscore").innerHTML = "<b>Score: " + score + " (" + pct + "%)</b> " + (pct === 100 ? "🌟 Perfect!" : pct >= 80 ? "👍 Great job!" : pct >= 50 ? "Good try — read the lesson again and retry." : "Read the lesson again, then try once more.");
        var prev = localStorage.getItem(store);
        if (!prev || right > +prev.split(" / ")[0]) localStorage.setItem(store, score);
      };
      box.querySelector(".qretry").onclick = function () { window.activateQuizzes(box.parentNode, key); };
    });
  };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
})();
