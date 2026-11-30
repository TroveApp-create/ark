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
})();
