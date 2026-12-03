// Ark front end: search, AI answers, Handbook reader, School, Library.
(function () {
  var view = document.getElementById("view");
  var qInput = document.getElementById("q");
  var STATUS = { ai: false, books: 0 };
  // translate the fixed parts of the page and fill the language picker
  qInput.placeholder = T("Ask anything: how to purify water, fractions, wiring a solar panel…");
  document.getElementById("search-btn").textContent = T("Search");
  document.getElementById("foot").textContent = T("Works with no internet. Everything here is stored on this device.");
  (function () {
    var sel = document.getElementById("lang");
    sel.innerHTML = Object.keys(ARK_LANGS).map(function (k) {
      return '<option value="' + k + '"' + (k === arkLang() ? " selected" : "") + ">🌐 " + ARK_LANGS[k].name + "</option>";
    }).join("");
    sel.onchange = function () { setArkLang(sel.value); location.reload(); };
  })();
  var GUIDES = null;

  var SECTIONS = [
    { id: "noah", icon: "💬", name: "Ask Noah", desc: "Chat with Noah, the AI helper on this Ark — it looks things up in the library for you", href: "/noah" },
    { id: "survival", icon: "🔥", name: T("Survival"), desc: T("Fire, shelter, water, food, knots, navigation") },
    { id: "medical", icon: "🩹", name: T("First Aid & Health"), desc: T("Bleeding, CPR, burns, illness, sanitation, medicines") },
    { id: "drugs", icon: "💊", name: T("Drug Reference"), desc: T("Official labels for thousands of medicines: doses, warnings, interactions"), href: "/drugs" },
    { id: "build", icon: "🔨", name: T("Build"), desc: T("Tools, framing a small home, roofs, cabins") },
    { id: "utilities", icon: "⚡", name: T("Power & Plumbing"), desc: T("Solar and electricity, water systems, plumbing") },
    { id: "vehicles", icon: "🚗", name: "Vehicles & Engines", desc: "Maintenance, repairs, tires, brakes, engines, transmissions, small engines" },
    { id: "technology", icon: "📻", name: "Radios & Technology", desc: "How radio works, build radios and antennas, emergency communication" },
    { id: "home", icon: "🧵", name: "Home & Crafts", desc: "Clothes, shoes, drinks, soap and laundry, telling time" },
    { id: "hunting", icon: "🏹", name: T("Hunting & Defense"), desc: T("Spears, bows, slings, knives, bullet casting and reloading") },
    { id: "dictionary", icon: "🔤", name: "Dictionary", desc: "Meanings, examples and translations between all 10 languages — type a word or describe it", href: "/dictionary" },
    { id: "games", icon: "🎮", name: "Games", desc: "28 offline games: arcade, puzzles, cards and board games, with shared high scores and Wi-Fi multiplayer", href: "/games" },
    { id: "school", icon: "🎒", name: T("School"), desc: T("Math, English, science, and history lessons for kids"), href: "/school" },
    { id: "books", icon: "📖", name: T("Books"), desc: T("Stories and classics for every age, from picture books to adults"), href: "/books" },
    { id: "software", icon: "💾", name: T("Software Vault"), desc: T("GPS apps, maps, operating systems, rescue tools — checked for corruption"), href: "/software" },
    { id: "maps", icon: "🗺️", name: "Maps", desc: "Offline street and terrain maps — zoom, measure distances, find coordinates", href: "/maps" },
    { id: "connect", icon: "📱", name: "Use on your phone", desc: "QR codes to join the Wi-Fi and open Ark, and how to put Ark on a phone's home screen", href: "/connect" },
    { id: "library", icon: "📚", name: T("Library"), desc: T("Wikipedia and the full offline reference shelf"), href: "/library" }
  ];
  var SUBJECTS = [
    { id: "math", icon: "➗", name: T("Math") },
    { id: "english", icon: "📖", name: T("English") },
    { id: "science", icon: "🔬", name: T("Science") },
    { id: "history", icon: "🏛️", name: T("History") }
  ];

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function getJSON(url) { return fetch(url).then(function (r) { return r.json(); }); }
  function L() { return "lang=" + arkLang(); }
  function guides() { return GUIDES ? Promise.resolve(GUIDES) : getJSON("/api/guides?" + L()).then(function (g) { return (GUIDES = g); }); }

  function go(url, replace) {
    history[replace ? "replaceState" : "pushState"]({}, "", url);
    route();
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest("a");
    if (!a || a.target || e.metaKey || e.ctrlKey) return;
    var href = a.getAttribute("href");
    if (href && href[0] === "/" && !/^\/(zim|api|vault)\//.test(href)) { e.preventDefault(); go(href); }
  });
  window.addEventListener("popstate", route);
  document.getElementById("search-form").addEventListener("submit", function (e) {
    e.preventDefault();
    var q = qInput.value.trim();
    if (q) go("/?q=" + encodeURIComponent(q));
  });

  function route() {
    var p = location.pathname, q = new URLSearchParams(location.search).get("q");
    window.scrollTo(0, 0);
    if (window.ArkGames) ArkGames.stop();
    if (p === "/games" || p.indexOf("/games/") === 0) return showGames(p.slice(7));
    if (p === "/noah") return showNoah();
    if (p === "/connect") return showConnect();
    if (p === "/dictionary") return showDictionary(new URLSearchParams(location.search).get("w") || "");
    if (q) { qInput.value = q; return search(q); }
    if (p.indexOf("/guide/") === 0) return showGuide(decodeURIComponent(p.slice(7)));
    if (p.indexOf("/section/") === 0) return showSection(p.slice(9));
    if (p === "/school") return showSchool();
    if (p.indexOf("/school/") === 0) return showSubject(p.slice(8));
    if (p === "/library") return showLibrary();
    if (p === "/books") return showBooks();
    if (p === "/drugs") return showDrugs();
    if (p === "/updates") return showUpdates();
    if (p === "/emergency") return showGuide("emergency/" + arkLang());
    if (p === "/maps") return showMaps();
    if (p.indexOf("/drugs/") === 0) return showDrug(p.slice(7));
    if (p === "/software") return showSoftware();
    return showHome();
  }

  // ---------- Use Ark on a phone (QR codes + Add to Home Screen) ----------
  function showConnect() {
    document.title = "Use Ark on your phone — Ark";
    view.innerHTML = "<p>Loading…</p>";
    var s = document.createElement("script");
    s.src = "/qr.js";
    s.onload = function () { fetch("/api/system").then(function (r) { return r.json(); }).then(render).catch(function () { render({}); }); };
    document.head.appendChild(s);
    function card(title, qrText, caption) {
      return '<div class="connect-card"><h2>' + title + "</h2>" + (qrText ? '<div class="qr">' + QR.svg(qrText, 5) + "</div>" : "") + caption + "</div>";
    }
    function render(sys) {
      var addrs = (sys.addresses && sys.addresses.length) ? sys.addresses : [location.origin];
      var here = location.origin;
      if (/localhost|127\.0\.0\.1/.test(here)) here = addrs[0];   // a phone can't open "localhost"
      var wifi = sys.hotspot, wifiEsc = wifi ? wifi.replace(/([\\;,:"])/g, "\\$1") : "";
      var html = '<div class="connect"><h1>📱 Use Ark on your phone</h1><p class="meta">No app needed — Ark runs in the phone\'s web browser (Safari on iPhone, Chrome on Android). Print this page and keep it next to Ark.</p><div class="connect-grid">';
      if (wifi) html += card("1. Join the Wi-Fi", sys.hotspot_password ? "" : "WIFI:T:nopass;S:" + wifiEsc + ";;",
        "<p>Point the iPhone camera at the code and tap <b>Join</b> — or open Settings → Wi-Fi → <b>" + esc(wifi) + "</b>" +
        (sys.hotspot_password ? " and type its password." : ".") + "</p><p class=\"meta\">If a sign-in window opens, Ark is already in it. Tap <b>Cancel</b> → <b>Use Without Internet</b>, then use step 2 in Safari.</p>");
      html += card((wifi ? "2" : "1") + ". Open Ark", here,
        "<p>Scan with the camera, or type into Safari:</p><p class=\"addr\">" + addrs.concat(addrs.indexOf(here) < 0 ? [here] : []).map(function (a) { return "<code>" + esc(a.replace(/^http:\/\//, "")) + "</code>"; }).join("<br>") + "</p>" +
        (wifi ? "" : '<p class="meta">The phone must be on the same Wi-Fi as this computer.</p>'));
      html += card((wifi ? "3" : "2") + ". Put Ark on the home screen", "",
        '<ol class="steps"><li><b>iPhone:</b> in Safari tap the <b>Share</b> button <span class="ico">⬆︎</span> → <b>Add to Home Screen</b> → <b>Add</b>.</li>' +
        "<li><b>Android:</b> in Chrome tap <b>⋮</b> → <b>Add to Home screen</b> (or <b>Install app</b>).</li></ol>" +
        '<p>Ark then opens full-screen from its own ⛵ icon, like an app — and works whenever the phone is on Ark\'s Wi-Fi, with no internet.</p>' +
        '<img src="/icons/icon-180.png" alt="" width="72" height="72" style="border-radius:16px">');
      html += '</div><p class="noprint"><button type="button" onclick="window.print()">🖨️ Print this card</button></p></div>';
      view.innerHTML = html;
    }
  }

  // ---------- Ask Noah (chat) ----------
  function showNoah() {
    document.title = "Ask Noah — Ark";
    var convo = [];
    try { convo = JSON.parse(sessionStorage.getItem("ark-noah") || "[]"); } catch (e) { convo = []; }
    view.innerHTML = '<div class="chat"><h1>💬 Ask Noah</h1><p class="meta">Noah is a small AI running on this Ark. For every question it searches the library and cites what it finds; when the library doesn\'t cover something it says it is answering from general knowledge. It can make mistakes — check the sources, and never rely on it alone for doses or dangerous work.</p>' +
      '<div id="noah-off"></div><div id="chat-log"></div><form id="chat-form"><textarea id="chat-in" rows="2" placeholder="Ask anything — or just talk. Enter to send, Shift+Enter for a new line."></textarea>' +
      '<div class="g-row" style="justify-content:space-between"><button type="button" id="chat-new" class="secondary">New conversation</button><button id="chat-send">Send</button></div></form></div>';
    var log = document.getElementById("chat-log"), input = document.getElementById("chat-in"), form = document.getElementById("chat-form"), busy = false;
    fetch("/api/status").then(function (r) { return r.json(); }).then(function (st) {
      if (!st.ai) document.getElementById("noah-off").innerHTML = '<blockquote class="note">Noah isn\'t installed on this Ark yet — it installs itself (about 1 GB) the next time Ark is online. Until then your questions still search the library.</blockquote>';
    }).catch(function () {});
    function save() { try { sessionStorage.setItem("ark-noah", JSON.stringify(convo.slice(-30))); } catch (e) { /* storage full */ } }
    function bubble(m) {
      var d = document.createElement("div");
      d.className = "msg " + (m.role === "user" ? "user" : "noah");
      d.innerHTML = (m.role === "user" ? "" : '<div class="who">Noah</div>') + '<div class="txt"></div>' + (m.sources && m.sources.length ? '<div class="srcs">Sources: ' + m.sources.map(function (x, i) { return "[" + (i + 1) + '] <a href="' + esc(x.url) + '">' + esc(x.title) + "</a>"; }).join(" · ") + "</div>" : "");
      d.querySelector(".txt").textContent = m.content;
      log.appendChild(d);
      return d;
    }
    function render() { log.innerHTML = ""; if (!convo.length) log.innerHTML = '<p class="meta">Try: “How do I make water safe to drink?”, “What is this rash?”, “I feel scared and alone.”, “Explain how a solar panel works.”</p>'; convo.forEach(bubble); }
    render();
    function send(text) {
      if (busy || !text.trim()) return;
      busy = true;
      if (!convo.length) log.innerHTML = "";
      convo.push({ role: "user", content: text.trim() }); bubble(convo[convo.length - 1]);
      var reply = { role: "assistant", content: "", sources: [] }, el = bubble(reply), txt = el.querySelector(".txt");
      txt.textContent = "Thinking…"; el.scrollIntoView({ block: "end" });
      var history = convo.map(function (m) { return { role: m.role, content: m.content }; });
      fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ messages: history, lang: arkLang() }) }).then(function (r) {
        if (!r.ok || !r.body) throw new Error("bad response");
        var reader = r.body.getReader(), dec = new TextDecoder(), buf = "";
        function handle(evt, data) {
          if (evt === "sources") { reply.sources = data; var s = el.querySelector(".srcs"); if (!s && data.length) { s = document.createElement("div"); s.className = "srcs"; el.appendChild(s); }
            if (s) s.innerHTML = "Sources: " + data.map(function (x, i) { return "[" + (i + 1) + '] <a href="' + esc(x.url) + '">' + esc(x.title) + "</a>"; }).join(" · "); }
          else if (evt === "status") txt.textContent = data;
          else if (evt === "token") { if (!reply.content) txt.textContent = ""; reply.content += data; txt.textContent = reply.content; }
          else if (evt === "error") { reply.content = reply.content || data; txt.textContent = reply.content; }
        }
        function pump() {
          return reader.read().then(function (x) {
            if (x.done) return;
            buf += dec.decode(x.value, { stream: true });
            var parts = buf.split("\n\n"); buf = parts.pop();
            parts.forEach(function (p) {
              var evt = "message", data = "";
              p.split("\n").forEach(function (line) { if (line.indexOf("event: ") === 0) evt = line.slice(7); else if (line.indexOf("data: ") === 0) data += line.slice(6); });
              try { handle(evt, JSON.parse(data)); } catch (e) { /* ignore */ }
            });
            return pump();
          });
        }
        return pump();
      }).catch(function () { if (!reply.content) { reply.content = "Noah couldn't be reached. Is Ark still running?"; txt.textContent = reply.content; } })
        .then(function () { if (!reply.content) reply.content = "(no answer)"; convo.push(reply); save(); busy = false; input.focus(); });
    }
    form.onsubmit = function (e) { e.preventDefault(); var t = input.value; input.value = ""; send(t); };
    input.onkeydown = function (e) { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); form.onsubmit(e); } };
    document.getElementById("chat-new").onclick = function () { convo = []; save(); render(); input.focus(); };
    input.focus();
  }

  // ---------- Dictionary ----------
  var DICT_LANGS = { en: "English", es: "Español", fr: "Français", pt: "Português", de: "Deutsch", zh: "中文", ar: "العربية", hi: "हिन्दी", ru: "Русский", vi: "Tiếng Việt" };
  function showDictionary(w) {
    document.title = (w ? w + " — " : "") + "Dictionary — Ark";
    var lang = arkLang();
    view.innerHTML = "<h1>🔤 Dictionary</h1>" +
      '<form id="dict-form" class="g-row" style="justify-content:flex-start"><input id="dict-q" class="drugq" style="flex:1;min-width:0" autocomplete="off" placeholder="A word in any of the 10 languages, or describe it: &quot;fear of heights&quot;" value="' + esc(w) + '"><button>Look up</button></form><div id="dict-out"></div>';
    var form = document.getElementById("dict-form"), input = document.getElementById("dict-q");
    form.onsubmit = function (e) { e.preventDefault(); var v = input.value.trim(); if (v) go("/dictionary?w=" + encodeURIComponent(v)); };
    if (!w) input.focus();
    var out = document.getElementById("dict-out");
    fetch("/api/dict/info").then(function (r) { return r.json(); }).then(function (info) {
      if (!info.available) {
        out.innerHTML = '<blockquote class="note">The dictionary isn\'t on this Ark yet. It downloads by itself (about 530 MB) the next time Ark is online, or run <code>python3 scripts/dictionary.py update</code>.</blockquote>';
        return;
      }
      if (!w) { out.innerHTML = '<p class="meta">' + Number(info.entries || 0).toLocaleString() + " English words with meanings, examples and translations into Spanish, French, Portuguese, German, Chinese, Arabic, Hindi, Russian and Vietnamese. Type a word in any of these languages — or describe a meaning — to find it. Source: " + esc(info.source || "Wiktionary") + ", " + esc(info.built || "") + ".</p>"; return; }
      out.innerHTML = "<p>Looking up…</p>";
      fetch("/api/dict?w=" + encodeURIComponent(w) + "&lang=" + lang).then(function (r) { return r.json(); }).then(function (r) { out.innerHTML = dictHtml(r, lang); });
    });
  }
  function dictLink(word) { return '<a href="/dictionary?w=' + encodeURIComponent(word) + '">' + esc(word) + "</a>"; }
  function dictHtml(r, lang) {
    var h = "";
    if (r.via === "form") h += '<p class="meta">“' + esc(r.query) + "” is a form of " + dictLink(r.base) + ".</p>";
    if (r.via === "translation") h += '<p class="meta">“' + esc(r.query) + "” (" + esc(DICT_LANGS[r.from_lang] || r.from_lang) + ") in English and other languages:</p>";
    function entry(e) {
      var s = '<div class="result"><h2 style="margin:4px 0">' + esc(e.word) + ' <small class="meta">' + esc(e.pos) + (e.ipa ? " · " + esc(e.ipa) : "") + "</small></h2>";
      var mine = lang !== "en" && e.tr[lang];
      if (mine) s += '<p style="font-size:20px;margin:4px 0">' + esc(DICT_LANGS[lang]) + ": <b>" + mine.map(function (t) { return dictLink(t.w) + (t.r ? ' <small class="meta">(' + esc(t.r) + ")</small>" : ""); }).join(", ") + "</b></p>";
      s += "<ol>" + e.senses.map(function (x) { return "<li>" + (x.t.length ? '<small class="meta">(' + esc(x.t.join(", ")) + ")</small> " : "") + esc(x.g) + (x.x ? '<br><i class="meta">“' + esc(x.x) + "”</i>" : "") + "</li>"; }).join("") + "</ol>";
      if (e.syn.length) s += '<p class="meta">Similar: ' + e.syn.map(dictLink).join(", ") + "</p>";
      var langs = Object.keys(e.tr).filter(function (l) { return l !== lang; });
      if (langs.length) s += '<details class="sec"><summary>Translations (' + langs.length + " languages)</summary><table>" + langs.map(function (l) {
        return "<tr><td><b>" + esc(DICT_LANGS[l]) + "</b></td><td>" + e.tr[l].map(function (t) { return dictLink(t.w) + (t.r ? ' <small class="meta">(' + esc(t.r) + ")</small>" : "") + (t.s ? ' <small class="meta">— ' + esc(t.s) + "</small>" : ""); }).join("<br>") + "</td></tr>";
      }).join("") + "</table></details>";
      if (e.etym) s += '<details class="sec"><summary>Word origin</summary><p>' + esc(e.etym) + "</p></details>";
      return s + "</div>";
    }
    h += r.entries.map(entry).join("");
    if (r.also_lang && r.also_lang.length) h += "<h2>“" + esc(r.query) + "” in " + esc(DICT_LANGS[r.from_lang] || r.from_lang) + "</h2>" + r.also_lang.map(entry).join("");
    if (r.also_english && r.also_english.length) h += "<h2>Also an English word: “" + esc(r.query) + "”</h2>" + r.also_english.map(entry).join("");
    if (r.suggestions.length) h += "<p>Did you mean: " + r.suggestions.map(dictLink).join(", ") + "?</p>";
    if (r.meanings.length) h += "<h2>Words with that meaning</h2>" + r.meanings.map(function (m) { return '<div class="result">' + dictLink(m.word) + ' <small class="meta">' + esc(m.pos) + "</small><div class=\"s\">" + esc(m.gloss) + "</div></div>"; }).join("");
    if (!h) h = "<p>No match. Try another spelling, or describe the meaning in a few words.</p>";
    return h + '<p class="meta">From Wiktionary (CC BY-SA 4.0).</p>';
  }

  // ---------- Games (loaded on demand from /g/) ----------
  function showGames(id) {
    function go() { if (id) ArkGames.open(id, view); else ArkGames.hub(view); }
    if (window.ArkGames) return go();
    view.innerHTML = "<p>Loading games…</p>";
    var s = document.createElement("script");
    s.src = "/g/kit.js";
    s.onload = go;
    s.onerror = function () { view.innerHTML = "<p>Games could not be loaded.</p>"; };
    document.head.appendChild(s);
  }

  // ---------- Home ----------
  function showHome() {
    document.title = "Ark — Offline Library";
    view.innerHTML = "<h1>" + T("What do you need to know?") + "</h1>" +
      '<p class="meta">' + T("Search above, or pick a section. Everything works without internet.") + '</p>' +
      '<div class="grid">' + SECTIONS.map(function (s) {
        return '<a class="tile" href="' + (s.href || "/section/" + s.id) + '"><span class="icon">' + s.icon +
          "</span><b>" + s.name + "</b><small>" + s.desc + "</small></a>";
      }).join("") + "</div>" +
      "<h2>" + T("Start here in an emergency") + "</h2><div class=\"grid\">" +
      '<a class="tile emergency" href="/emergency"><span class="icon">🆘</span><b>' + T("Emergency card") + "</b><small>" +
        T("The most important life-saving steps, in your language") + "</small></a>" +
      [["medical/first-aid", "🩸", T("Stop bleeding, CPR, shock")],
       ["survival/water", "💧", T("Find and purify water")],
       ["survival/fire", "🔥", T("Start a fire")],
       ["survival/shelter", "⛺", T("Build a shelter, pitch a tent")]].map(function (x) {
        return '<a class="tile" href="/guide/' + x[0] + '"><span class="icon">' + x[1] + "</span><b>" + x[2] + "</b></a>";
      }).join("") + "</div>";
  }

  // ---------- Search ----------
  function resultHTML(r) {
    return '<div class="result"><a class="t" href="' + esc(r.url) + '">' + esc(r.title) + "</a>" +
      (r.snippet ? '<div class="s">' + r.snippet + "</div>" : "") + "</div>";
  }
  function search(q) {
    document.title = q + " — Ark";
    view.innerHTML = '<p class="meta">' + T("Searching…") + '</p>';
    getJSON("/api/search?q=" + encodeURIComponent(q) + "&" + L()).then(function (res) {
      var html = "";
      if (STATUS.ai) html += '<div id="ai"><button id="ask-btn">✨ ' + T("Ask Noah to answer from these sources") + '</button></div>';
      var groups = {};
      res.handbook.forEach(function (r) { (groups[r.source_title] = groups[r.source_title] || []).push(r); });
      res.library.forEach(function (r) { (groups[r.source_title] = groups[r.source_title] || []).push(r); });
      Object.keys(groups).forEach(function (g) { html += '<div class="src">' + esc(g) + "</div>" + groups[g].map(resultHTML).join(""); });
      if (!res.handbook.length && !res.library.length) html += "<p>" + T("No matches. Try simpler or different words.") + "</p>";
      html += '<p class="meta">' + (res.handbook.length + res.library.length) + " " + T("results in") + " " + res.ms + " ms" +
        (res.timed_out.length ? " · skipped slow sources: " + esc(res.timed_out.join(", ")) : "") + "</p>";
      view.innerHTML = html;
      var btn = document.getElementById("ask-btn");
      if (btn) btn.onclick = function () { ask(q); };
    }).catch(function () { view.innerHTML = "<p>Search failed. Is the Ark server running?</p>"; });
  }
  function ask(q) {
    var box = document.getElementById("ai");
    box.innerHTML = '<div class="answer"><div class="label">' + T("Noah's answer (check the sources below; Noah can make mistakes)") + '</div><span id="ans">Thinking…</span></div>';
    var ans = document.getElementById("ans"), first = true;
    var es = new EventSource("/api/ask?q=" + encodeURIComponent(q) + "&" + L());
    es.addEventListener("status", function (e) { ans.textContent = JSON.parse(e.data); });
    es.addEventListener("token", function (e) { if (first) { ans.textContent = ""; first = false; } ans.textContent += JSON.parse(e.data); });
    es.addEventListener("done", function () { es.close(); });
    es.addEventListener("error", function (e) { es.close(); if (e.data) ans.textContent = JSON.parse(e.data); else if (first) ans.textContent = "Noah is not responding."; });
  }

  // ---------- Handbook ----------
  function guideList(list) {
    return '<div class="grid">' + list.map(function (g) {
      return '<a class="tile" href="/guide/' + g.slug + '"><b>' + esc(g.title) + "</b><small>" + esc(g.summary || "") + "</small></a>";
    }).join("") + "</div>";
  }
  function showSection(id) {
    var s = SECTIONS.filter(function (x) { return x.id === id; })[0] || { name: id, icon: "" };
    guides().then(function (all) {
      document.title = s.name + " — Ark";
      view.innerHTML = "<h1>" + s.icon + " " + esc(s.name) + "</h1>" + guideList(all.filter(function (g) { return g.category === id; })) +
        '<p class="meta">Need more? Search above to look through Wikipedia, WikiHow, iFixit, and the rest of the library.</p>';
    });
  }
  function showGuide(slug) {
    var orig = new URLSearchParams(location.search).get("orig");
    getJSON("/api/guide/" + slug + "?" + L() + (orig ? "&orig=1" : "")).then(function (g) {
      if (g.error) { view.innerHTML = "<p>Guide not found.</p>"; return; }
      document.title = g.title + " — Ark";
      var back = g.category === "school" ? "/school/" + slug.split("/")[1] : g.category === "emergency" ? "/" : "/section/" + g.category;
      var note = "";
      if (g.machine_translated) note = '<p class="meta mt-note">🌐 ' + T("Machine-translated from English.") + ' <a href="' + location.pathname + '?orig=1">' + T("Show the English original") + "</a></p>";
      else if (arkLang() !== "en" && g.lang === "en" && !orig && g.category !== "emergency") note = '<p class="meta mt-note">🌐 ' + T("Not translated into your language yet — showing English.") + "</p>";
      view.innerHTML = '<p><a href="' + back + '">' + T("← Back") + '</a> · <a href="#" onclick="print();return false">' + T("Print") + '</a></p>' + note +
        '<article class="guide"' + (g.lang === "ar" ? ' dir="rtl"' : "") + ">" + renderMarkdown(g.body) + "</article>";
      activateQuizzes(view, slug);
      if (location.hash) { var el = document.getElementById(location.hash.slice(1)); if (el) el.scrollIntoView(); }
      // credit downloaded photos (photographer + license from Wikimedia Commons)
      if (view.querySelector('img[src^="/media/photos/"]')) getJSON("/media/photos/credits.json").then(function (cr) {
        [].forEach.call(view.querySelectorAll('img[src^="/media/photos/"]'), function (img) {
          var c = cr[img.getAttribute("src").replace(/^.*\//, "").replace(/\.jpg$/, "")];
          if (c) img.closest("figure").querySelector("figcaption").innerHTML += '<br><small>Photo: ' + esc(c.author || "Wikimedia Commons") + " · " + esc(c.license) + "</small>";
        });
      }).catch(function () {});
    });
  }

  // ---------- School ----------
  function showSchool() {
    document.title = "School — Ark";
    view.innerHTML = "<h1>🎒 School</h1><p class=\"meta\">Lessons go in order, from youngest to oldest. Each one has practice questions with answers.</p>" +
      '<div class="grid">' + SUBJECTS.map(function (s) {
        return '<a class="tile" href="/school/' + s.id + '"><span class="icon">' + s.icon + "</span><b>" + s.name + "</b></a>";
      }).join("") + '<a class="tile" href="/school/practice"><span class="icon">🧮</span><b>Math Practice</b><small>Endless practice problems</small></a></div>' +
      '<p class="meta">More: search for PhET (science simulations), Wikibooks (free textbooks), and Simple English Wikipedia in the <a href="/library">Library</a>.</p>';
  }
  function showSubject(id) {
    if (id === "practice") return showPractice();
    var s = SUBJECTS.filter(function (x) { return x.id === id; })[0];
    guides().then(function (all) {
      document.title = s.name + " — Ark";
      view.innerHTML = '<p><a href="/school">← School</a></p><h1>' + s.icon + " " + s.name + "</h1>" +
        guideList(all.filter(function (g) { return g.slug.indexOf("school/" + id + "/") === 0; }));
    });
  }
  function showPractice() {
    document.title = "Math Practice — Ark";
    var ops = { "+": "Add", "−": "Subtract", "×": "Multiply", "÷": "Divide" }, levels = ["Easy", "Medium", "Hard"];
    var st = { op: "+", level: 0, streak: 0, right: 0, total: 0, a: 0, b: 0, ans: 0 };
    function rnd(n) { return Math.floor(Math.random() * (n + 1)); }
    function next() {
      var max = [10, 20, 100][st.level], tmax = [5, 10, 12][st.level];
      if (st.op === "+") { st.a = rnd(max); st.b = rnd(max); st.ans = st.a + st.b; }
      if (st.op === "−") { st.a = rnd(max); st.b = rnd(st.a); st.ans = st.a - st.b; }
      if (st.op === "×") { st.a = rnd(tmax); st.b = rnd(tmax); st.ans = st.a * st.b; }
      if (st.op === "÷") { st.b = 1 + rnd(tmax - 1); st.ans = rnd(tmax); st.a = st.ans * st.b; }
      draw();
    }
    function chips(obj, key) {
      return '<div class="chips">' + Object.keys(obj).map(function (k) {
        var val = Array.isArray(obj) ? +k : k;
        return '<button data-' + key + '="' + k + '" class="' + (st[key] === val ? "on" : "") + '">' + obj[k] + "</button>";
      }).join("") + "</div>";
    }
    function draw(fb) {
      view.innerHTML = '<p><a href="/school">← School</a></p><div class="practice"><h1>🧮 Math Practice</h1>' +
        chips(ops, "op") + chips(levels, "level") +
        '<div class="problem">' + st.a + " " + st.op + " " + st.b + " = ?</div>" +
        '<form id="pf"><input id="pa" inputmode="numeric" autocomplete="off" aria-label="Your answer"> <button>Check</button></form>' +
        '<div class="fb">' + (fb || "") + '</div><p class="meta">Score: ' + st.right + " / " + st.total + " · Streak: " + st.streak + "</p></div>";
      var input = document.getElementById("pa"); input.focus();
      document.getElementById("pf").onsubmit = function (e) {
        e.preventDefault();
        if (input.value.trim() === "") return;
        st.total++;
        if (+input.value === st.ans) { st.right++; st.streak++; next(); document.querySelector(".fb").textContent = "✅ Correct!" + (st.streak % 5 === 0 ? " 🌟 " + st.streak + " in a row!" : ""); }
        else { st.streak = 0; draw("❌ Not quite. " + st.a + " " + st.op + " " + st.b + " = " + st.ans + ". Try the next one!"); setTimeout(next, 2200); }
      };
      [].forEach.call(view.querySelectorAll("[data-op],[data-level]"), function (b) {
        b.onclick = function () { if (b.dataset.op) st.op = b.dataset.op; else st.level = +b.dataset.level; next(); };
      });
    }
    next();
  }

  // ---------- Library ----------
  function showLibrary() {
    document.title = "Library — Ark";
    getJSON("/api/library").then(function (res) {
      var html = "<h1>📚 Library</h1>";
      if (!res.books.length) html += "<p>No library files installed yet. Run <code>scripts/download_content.py</code> to add Wikipedia and the rest (see README).</p>";
      else html += '<div class="grid">' + res.books.map(function (b) {
        return '<a class="tile" href="' + b.url + '"><b>' + esc(b.title) + "</b><small>" + esc(b.description) + "</small></a>";
      }).join("") + "</div>";
      var errs = Object.keys(res.errors || {});
      if (errs.length) html += '<p class="meta">Could not open: ' + esc(errs.join(", ")) + " (incomplete download?)</p>";
      view.innerHTML = html;
    });
  }

  // ---------- Drug Reference ----------
  var DRUG_NOTE = '<blockquote class="note">Official FDA label text. It is reference information, not a prescription: ' +
    'check the dose for the person\'s age and weight, and get medical help whenever you can. See also ' +
    '<a href="/guide/medical/medicines">Using Medicines Safely</a>.</blockquote>';
  function drugLine(d) {
    return esc(d.generic) + (d.brands.length ? ' <span class="meta">(' + esc(d.brands.slice(0, 4).join(", ")) + ")</span>" : "") +
      ' <span class="meta">· ' + esc(d.route) + " · " + esc(d.type) + "</span>";
  }
  function debounce(fn, ms) { var t; return function () { var a = arguments; clearTimeout(t); t = setTimeout(function () { fn.apply(null, a); }, ms); }; }
  function drugPicker(id, label, onPick) {
    var box = document.getElementById(id);
    box.innerHTML = '<input class="drugq" placeholder="' + label + '" autocomplete="off"><div class="picks"></div>';
    var input = box.querySelector("input"), picks = box.querySelector(".picks");
    input.oninput = debounce(function () {
      var q = input.value.trim();
      if (q.length < 2) { picks.innerHTML = ""; return; }
      getJSON("/api/drugs/search?q=" + encodeURIComponent(q)).then(function (list) {
        picks.innerHTML = list.length ? list.slice(0, 8).map(function (d, i) { return '<div class="result pick" data-i="' + i + '">' + drugLine(d) + "</div>"; }).join("") : '<p class="meta">No match.</p>';
        [].forEach.call(picks.querySelectorAll(".pick"), function (el) {
          el.onclick = function () { var d = list[+el.dataset.i]; input.value = d.generic + " · " + d.route; picks.innerHTML = ""; onPick(d); };
        });
      });
    }, 200);
  }
  function showDrugs() {
    document.title = "Drug Reference — Ark";
    getJSON("/api/status").then(function (s) {
      if (!s.drugs) { view.innerHTML = "<h1>💊 Drug Reference</h1><p>Not installed yet. On the Ark box run <code>scripts/drugs.py update</code> (needs internet once, see README).</p>"; return; }
      view.innerHTML = "<h1>💊 Drug Reference</h1>" + DRUG_NOTE +
        '<h2>Look up a medicine</h2><p class="meta">Type a generic or brand name (e.g. ibuprofen, Tylenol, amoxicillin) or what it treats.</p><div id="look"></div>' +
        '<h2>Check two medicines together</h2><div id="ia"></div><div id="ib"></div><div id="ires"></div>';
      drugPicker("look", "Medicine name or condition…", function (d) { go("/drugs/" + d.id); });
      var A = null, B = null;
      function check() {
        if (!A || !B) return;
        var out = document.getElementById("ires");
        out.innerHTML = '<p class="meta">Checking labels…</p>';
        getJSON("/api/drugs/interactions?a=" + A.id + "&b=" + B.id).then(function (r) {
          function list(x, y, items) {
            return "<h3>What the " + esc(x) + " label says about " + esc(y) + "</h3>" + (items.length ? items.map(function (m) {
              return '<div class="result"><div class="meta">' + esc(m.section) + " · mentioned " + esc(m.via) + "</div>" + esc(m.text) + "</div>";
            }).join("") : '<p class="meta">No mention found.</p>');
          }
          out.innerHTML = list(r.a.generic, r.b.generic, r.a_mentions_b) + list(r.b.generic, r.a.generic, r.b_mentions_a) +
            '<blockquote class="note">“No mention found” does <b>not</b> prove two medicines are safe together. Labels often warn about a whole drug class ' +
            "(for example “NSAIDs”, “blood thinners”, “MAO inhibitors”), so read each label's Drug interactions section too.</blockquote>";
        });
      }
      drugPicker("ia", "First medicine…", function (d) { A = d; check(); });
      drugPicker("ib", "Second medicine…", function (d) { B = d; check(); });
    });
  }
  function showDrug(id) {
    getJSON("/api/drugs/" + id).then(function (d) {
      if (d.error) { view.innerHTML = "<p>Not found.</p>"; return; }
      document.title = d.generic + " — Ark";
      var open = { boxed_warning: 1, purpose: 1, indications_and_usage: 1, dosage_and_administration: 1, contraindications: 1, do_not_use: 1, warnings: 1 };
      view.innerHTML = '<p><a href="/drugs">← Drug Reference</a></p><h1>' + esc(d.generic) + "</h1>" +
        '<p class="meta">' + (d.brands.length ? "Brands: " + esc(d.brands.join(", ")) + "<br>" : "") + esc(d.route) + " · " + esc(d.type) +
        (d.manufacturer ? " · label by " + esc(d.manufacturer) : "") + (d.effective ? " · label date " + esc(d.effective.slice(0, 4)) : "") + "</p>" +
        DRUG_NOTE + d.sections.map(function (s) {
          return '<details class="sec' + (s.key === "boxed_warning" ? " boxed" : "") + '"' + (open[s.key] ? " open" : "") + "><summary>" + esc(s.label) +
            '</summary><div class="labeltext">' + esc(s.text) + "</div></details>";
        }).join("");
    });
  }

  // ---------- Offline maps ----------
  function loadScript(src) {
    return new Promise(function (ok, fail) {
      if (document.querySelector('script[src="' + src + '"]')) return ok();
      var el = document.createElement("script"); el.src = src; el.onload = ok; el.onerror = fail; document.head.appendChild(el);
    });
  }
  function haversine(a, b) {
    var R = 6371, r = Math.PI / 180, dLat = (b[1] - a[1]) * r, dLon = (b[0] - a[0]) * r;
    var h = Math.sin(dLat / 2) * Math.sin(dLat / 2) + Math.cos(a[1] * r) * Math.cos(b[1] * r) * Math.sin(dLon / 2) * Math.sin(dLon / 2);
    return 2 * R * Math.asin(Math.sqrt(h));
  }
  function dms(v, pos, neg) {
    var a = Math.abs(v), d = Math.floor(a), m = Math.floor((a - d) * 60), s = ((a - d - m / 60) * 3600).toFixed(1);
    return d + "° " + m + "′ " + s + "″ " + (v >= 0 ? pos : neg);
  }
  function showMaps() {
    document.title = "Maps — Ark";
    getJSON("/api/maps").then(function (maps) {
      if (!maps.length) {
        view.innerHTML = "<h1>🗺️ Maps</h1><p>No maps downloaded yet. Ark downloads a world overview map by itself whenever it has internet; " +
          "add detailed maps for your area on the <a href=\"/updates\">Updates</a> page or with <code>scripts/maps.py region \"Your area\"</code>.</p>";
        return;
      }
      view.innerHTML = '<div class="maptools"><select id="mapsel">' + maps.map(function (m, i) {
          return '<option value="' + i + '">' + esc(m.title) + " (" + mb(m.size) + ")</option>";
        }).join("") + '</select> <button id="measure" class="secondary">📏 Measure</button> ' +
        '<input id="goto" class="drugq" style="width:220px;margin:0" placeholder="Go to: lat, lon"></div>' +
        '<div id="map"></div><p id="mapinfo" class="meta">Tap the map for coordinates.</p>' +
        '<p class="meta">Map data © OpenStreetMap contributors. For turn-by-turn GPS on a phone, use Organic Maps or OsmAnd from the Software Vault.</p>';
      if (!document.querySelector('link[href="/vendor/maplibre-gl.css"]')) {
        var css = document.createElement("link"); css.rel = "stylesheet"; css.href = "/vendor/maplibre-gl.css"; document.head.appendChild(css);
      }
      Promise.all([loadScript("/vendor/maplibre-gl.js"), loadScript("/vendor/pmtiles.js"), loadScript("/vendor/basemaps.js")]).then(function () {
        if (!window.__pmtilesProtocol) { window.__pmtilesProtocol = new pmtiles.Protocol(); maplibregl.addProtocol("pmtiles", window.__pmtilesProtocol.tile); }
        var map, measuring = false, pts = [];
        function style(m) {
          var layers = basemaps.layers("protomaps", basemaps.namedFlavor("light"), { lang: "en" });
          layers.forEach(function (l) { if (l.layout && l.layout["icon-image"]) delete l.layout["icon-image"]; });  // no icon sheet offline
          return { version: 8, glyphs: location.origin + "/vendor/fonts/{fontstack}/{range}.pbf",
            sources: { protomaps: { type: "vector", url: "pmtiles://" + location.origin + m.url, attribution: "© OpenStreetMap" } }, layers: layers };
        }
        function open(i) {
          var m = maps[i];
          if (map) map.remove();
          map = new maplibregl.Map({ container: "map", style: style(m), center: m.center, zoom: Math.min(m.center_zoom || 4, m.max_zoom), maxZoom: m.max_zoom + 3 });
          map.addControl(new maplibregl.NavigationControl());
          map.addControl(new maplibregl.ScaleControl({ unit: "metric" }));
          if (window.isSecureContext) map.addControl(new maplibregl.GeolocateControl({ trackUserLocation: true }));
          map.on("load", function () {
            map.addSource("measure", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
            map.addLayer({ id: "measure-line", type: "line", source: "measure", paint: { "line-color": "#b5461d", "line-width": 3 } });
            map.addLayer({ id: "measure-pts", type: "circle", source: "measure", paint: { "circle-radius": 5, "circle-color": "#b5461d" } });
          });
          map.on("click", function (e) {
            var ll = [e.lngLat.lng, e.lngLat.lat], info = document.getElementById("mapinfo");
            if (measuring) {
              pts.push(ll);
              var km = 0;
              for (var k = 1; k < pts.length; k++) km += haversine(pts[k - 1], pts[k]);
              map.getSource("measure").setData({ type: "FeatureCollection", features: [
                { type: "Feature", geometry: { type: "LineString", coordinates: pts } },
                { type: "Feature", geometry: { type: "MultiPoint", coordinates: pts } }] });
              info.textContent = "Distance: " + km.toFixed(2) + " km (" + (km * 0.621371).toFixed(2) + " miles) — tap to add points";
              return;
            }
            var names = map.queryRenderedFeatures(e.point).map(function (f) { return f.properties.name; }).filter(Boolean);
            info.textContent = ll[1].toFixed(5) + ", " + ll[0].toFixed(5) + "  ·  " + dms(ll[1], "N", "S") + "  " + dms(ll[0], "E", "W") +
              (names.length ? "  ·  " + names.slice(0, 3).join(", ") : "");
          });
        }
        open(0);
        document.getElementById("mapsel").onchange = function () { open(+this.value); };
        document.getElementById("measure").onclick = function () {
          measuring = !measuring; pts = [];
          this.textContent = measuring ? "✖ Stop measuring" : "📏 Measure";
          if (map.getSource("measure")) map.getSource("measure").setData({ type: "FeatureCollection", features: [] });
          document.getElementById("mapinfo").textContent = measuring ? "Tap points on the map to measure the distance." : "Tap the map for coordinates.";
        };
        document.getElementById("goto").onkeydown = function (e) {
          if (e.key !== "Enter") return;
          var m = this.value.match(/(-?\d+(?:\.\d+)?)[ ,;]+(-?\d+(?:\.\d+)?)/);
          if (m) { map.flyTo({ center: [+m[2], +m[1]], zoom: Math.max(map.getZoom(), 12) }); new maplibregl.Marker({ color: "#b5461d" }).setLngLat([+m[2], +m[1]]).addTo(map); }
        };
      }).catch(function () { view.innerHTML = "<p>Could not load the map viewer.</p>"; });
    });
  }

  // ---------- Books & Software Vault ----------
  function mb(n) { return n > 1e9 ? (n / 1e9).toFixed(1) + " GB" : (n / 1e6).toFixed(1) + " MB"; }
  var EMPTY_VAULT = "<p>Nothing downloaded yet. On the Ark box, run <code>scripts/vault.py books</code>, " +
    "<code>scripts/vault.py software</code>, and <code>scripts/vault.py preset survival-manuals</code> (see README).</p>";
  function postJSON(url, body) {
    return fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }).then(function (r) { return r.json(); });
  }
  var jobTimer = null;
  function jobPanel(job, onDone) {
    var el = document.getElementById("job");
    if (!el) return;
    if (!job.running && !job.log.length) { el.innerHTML = ""; return; }
    el.innerHTML = '<div class="job"><b>' + (job.running ? "⏳ Downloading…" : "Last download") + '</b><pre>' +
      esc(job.log.slice(-8).join("\n")) + "</pre></div>";
    clearTimeout(jobTimer);
    if (job.running) jobTimer = setTimeout(function () {
      getJSON("/api/vault/job").then(function (j) { if (!j.running && onDone) onDone(); else jobPanel(j, onDone); });
    }, 2000);
  }
  function startJob(body, reload) {
    postJSON("/api/vault/download", body).then(function (r) {
      if (!r.started) alert("A download is already running. It will show below.");
      jobPanel(r.job, reload);
    }).catch(function () { alert("Could not start the download."); });
  }
  function ago(t) {
    if (!t) return "never";
    var m = Math.round((Date.now() / 1000 - t) / 60);
    return m < 1 ? "just now" : m < 60 ? m + " min ago" : m < 1440 ? Math.round(m / 60) + " h ago" : Math.round(m / 1440) + " days ago";
  }
  function showUpdates() {
    document.title = "Updates — Ark";
    getJSON("/api/updates").then(function (u) {
      view.innerHTML = "<h1>🔄 Updates</h1>" +
        "<p>Whenever this device has internet, Ark updates itself and its content: new guides and fixes, " +
        "Software Vault essentials, the library (" + esc(u.library_profile) + " set) and the Drug Reference. " +
        "With no internet everything keeps working; it just waits.</p>" +
        '<div class="result"><b>Automatic updates:</b> ' + (u.enabled ? "✅ on" : "off") +
        "<br><b>Ark version:</b> " + esc(u.version) +
        "<br><b>Last check:</b> " + ago(u.last_check) + " — " + esc(u.last_result) +
        (u.next_check ? "<br><b>Next check:</b> in about " + Math.max(1, Math.round((u.next_check - Date.now() / 1000) / 3600)) + " h" : "") +
        "</div>" + (u.enabled ? '<p><button id="upnow">Check for updates now</button></p>' : "") + '<div id="job"></div>';
      var b = document.getElementById("upnow");
      if (b) b.onclick = function () {
        postJSON("/api/updates/run", {}).then(function () { b.disabled = true; b.textContent = "Checking…"; setTimeout(showUpdates, 4000); });
      };
      jobPanel(u.job, showUpdates);
    });
  }
  function showBooks() {
    document.title = "Books — Ark";
    getJSON("/api/vault").then(function (v) {
      var missing = v.items.filter(function (i) { return i.kind === "books" && i.missing; }).length;
      var html = "<h1>📖 Books</h1><p class=\"meta\">Tap <b>Read</b> to read here, or <b>EPUB</b> to save the book to a phone or e-reader.</p>" +
        (missing ? '<p><button id="getbooks">Download ' + missing + ' books (needs internet, ~1–2 GB)</button></p>' : "") + '<div id="job"></div>';
      v.shelves.forEach(function (sh) {
        var items = v.items.filter(function (i) {
          return (i.kind === "books" && i.shelf === sh.id) || (sh.id === "manuals" && i.kind === "archive" && i.category === "Field manuals & handbooks");
        });
        if (!items.length) return;
        html += "<h2>" + esc(sh.name) + ' <small class="meta">' + esc(sh.ages) + "</small></h2>" + items.map(function (b) {
          var epub = b.files.filter(function (f) { return /\.epub$/.test(f.name); })[0];
          var read = b.read_url || (b.files[0] && b.files[0].url);
          return '<div class="result' + (b.missing ? " missing" : "") + '"><b>' + esc(b.title) + "</b>" + (b.author ? ' <span class="meta">— ' + esc(b.author) + "</span>" : "") +
            (b.notes ? '<div class="s">' + esc(b.notes) + "</div>" : "") + '<p style="margin:8px 0 0">' +
            (b.missing ? '<span class="meta">Not downloaded yet</span>' :
              (read ? '<a class="btn" href="' + read + '" target="_blank">Read</a> ' : "") +
              (epub ? '<a class="btn secondary-btn" href="' + epub.url + '">EPUB</a>' : "")) + "</p></div>";
        }).join("");
      });
      html += '<h2>Field manuals</h2><p class="meta">Army survival, first-aid and engineering manuals, <i>Where There Is No Doctor</i>, FEMA wood-gas plans, USDA food guides — from archive.org.</p>' +
        '<p><button data-preset="survival-manuals">Get survival & medical manuals</button> <button data-preset="fuel-and-energy">Get fuel & energy manuals</button> <button data-preset="usda-food">Get food & garden guides</button></p>';
      view.innerHTML = html;
      var gb = document.getElementById("getbooks");
      if (gb) gb.onclick = function () { startJob({ kind: "books" }, showBooks); };
      [].forEach.call(view.querySelectorAll("[data-preset]"), function (btn) {
        btn.onclick = function () { startJob({ kind: "preset", ids: [btn.dataset.preset] }, showBooks); };
      });
      jobPanel(v.job, showBooks);
    });
  }
  function showSoftware() {
    document.title = "Software Vault — Ark";
    getJSON("/api/vault").then(function (v) {
      var items = v.items.filter(function (i) { return i.kind !== "books" && i.category !== "Field manuals & handbooks"; });
      var missing = items.filter(function (i) { return i.missing; });
      var essMB = missing.filter(function (i) { return i.essential; }).reduce(function (t, i) { return t + i.mb; }, 0);
      var allMB = missing.reduce(function (t, i) { return t + i.mb; }, 0);
      var html = "<h1>💾 Software Vault</h1><p class=\"meta\">Apps, maps and system installers kept safe on this device. Every saved file has a fingerprint (SHA-256), " +
        "checked weekly for corruption and repaired automatically. Small essentials download by themselves whenever Ark has internet.</p>" +
        (missing.length ? "<p>" + (essMB ? '<button id="getess">Download essentials (~' + mb(essMB * 1e6) + ")</button> " : "") +
          '<button id="getall" class="secondary">Download everything (~' + mb(allMB * 1e6) + ")</button></p>" : "") + '<div id="job"></div>';
      var cats = {};
      items.forEach(function (i) { (cats[i.category || "Other"] = cats[i.category || "Other"] || []).push(i); });
      Object.keys(cats).sort().forEach(function (c) {
        html += "<h2>" + esc(c) + "</h2>" + cats[c].map(function (s) {
          var body = s.missing ?
            '<p style="margin:8px 0 0"><button class="secondary" data-get="' + esc(s.id) + '">Download</button> <span class="meta">Not downloaded yet · about ' +
              mb(s.mb * 1e6) + (s.essential ? " · essential" : "") + "</span></p>" :
            s.files.map(function (f) {
              var badge = { ok: "✅ verified", corrupt: "❌ CORRUPT — repair before use", missing: "❌ missing" }[f.status] || "not checked yet";
              return '<p style="margin:8px 0 0"><a class="btn" href="' + f.url + '">Download to this device</a> ' + esc(f.name) + ' <span class="meta">' + mb(f.size) +
                " · " + badge + '</span><br><code class="meta" style="font-size:12px;word-break:break-all">SHA-256 ' + f.sha256 + "</code></p>";
            }).join("");
          return '<div class="result' + (s.missing ? " missing" : "") + '" id="' + esc(s.id) + '"><b>' + esc(s.title) + "</b>" +
            (s.platform ? ' <span class="meta">· ' + esc(s.platform) + "</span>" : "") +
            (s.notes ? '<div class="s">' + esc(s.notes) + "</div>" : "") + body + "</div>";
        }).join("");
      });
      html += "<h2>How to use these</h2><ul><li><b>Android app (.apk):</b> download it on the phone, open it, and allow “install unknown apps”.</li>" +
        "<li><b>Disk image (.iso / .img):</b> use Rufus or Ventoy (Windows) or Raspberry Pi Imager to write it to a USB stick or SD card, then boot from it.</li>" +
        "<li><b>Windows installer (.exe / .msi):</b> download and double-click.</li>" +
        "<li><b>Check a download:</b> Windows: <code>certutil -hashfile FILE SHA256</code>. Mac/Linux: <code>shasum -a 256 FILE</code>. It must match the SHA-256 shown here.</li></ul>";
      view.innerHTML = html;
      var ess = document.getElementById("getess"), all = document.getElementById("getall");
      if (ess) ess.onclick = function () { startJob({ kind: "software", set: "essential" }, showSoftware); };
      if (all) all.onclick = function () { if (confirm("Download everything, about " + mb(allMB * 1e6) + "?")) startJob({ kind: "software", set: "all" }, showSoftware); };
      [].forEach.call(view.querySelectorAll("[data-get]"), function (btn) {
        btn.onclick = function () { startJob({ kind: "software", ids: [btn.dataset.get] }, showSoftware); };
      });
      jobPanel(v.job, showSoftware);
    });
  }

  // ---------- Ark OS system bar (only on the Raspberry Pi image) ----------
  function osBar() {
    getJSON("/api/system").then(function (sys) {
      if (sys.desktop && sys.local && !document.getElementById("quit")) {  // desktop app: a way to stop Ark
        var q = document.createElement("button");
        q.id = "quit"; q.className = "secondary"; q.textContent = "⏻ Quit Ark"; q.title = "Stop Ark on this computer";
        q.onclick = function () { if (confirm("Quit Ark?")) postJSON("/api/system/quit", {}).then(function () { document.body.innerHTML = "<h1 style='padding:40px'>Ark has stopped. You can close this tab.</h1>"; }); };
        document.querySelector("header").appendChild(q);
      }
      if (!sys.os_mode) return;
      var bar = document.getElementById("osbar");
      if (!bar) {
        bar = document.createElement("div");
        bar.id = "osbar";
        document.body.classList.add("os");
        document.body.insertBefore(bar, document.body.firstChild);
        setInterval(function () { var c = document.getElementById("osclock"); if (c) c.textContent = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }); }, 1000);
        setInterval(osBar, 15000);
      }
      var used = sys.disk_total - sys.disk_free;
      bar.innerHTML = '<span><b>⛵ Ark OS</b> <span class="v">' + esc(sys.version) + "</span></span>" +
        '<span id="osclock">' + new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) + "</span>" +
        "<span>" + (sys.hotspot ? "📶 " + esc(sys.hotspot) + " · " + sys.clients + (sys.clients === 1 ? " device" : " devices") : "📶 hotspot off") +
        " · 💽 " + mb(sys.disk_free) + " free" + (sys.temp_c != null ? " · 🌡 " + sys.temp_c + "°C" : "") +
        (sys.local ? ' <button id="power" title="Power">⏻</button>' : "") + "</span>";
      var pw = document.getElementById("power");
      if (pw) pw.onclick = powerMenu;
    }).catch(function () {});
  }
  function powerMenu() {
    var m = document.createElement("div");
    m.className = "modal";
    m.innerHTML = '<div class="box"><h2>Ark OS</h2>' +
      '<p><button data-a="reboot">↻ Restart</button> <button data-a="shutdown">⏻ Shut down</button></p>' +
      '<h3>Wi-Fi hotspot</h3><p class="meta">Phones and laptops join this network to use Ark.</p>' +
      '<input id="hs-name" class="drugq" placeholder="Network name" maxlength="32">' +
      '<input id="hs-pass" class="drugq" placeholder="Password (8+ characters, or empty for open)" maxlength="63">' +
      '<p><button id="hs-save">Save hotspot</button> <button class="secondary" id="m-close">Close</button></p><p id="m-msg" class="meta"></p></div>';
    document.body.appendChild(m);
    m.querySelector("#m-close").onclick = function () { m.remove(); };
    [].forEach.call(m.querySelectorAll("[data-a]"), function (b) {
      b.onclick = function () {
        if (!confirm(b.textContent + "?")) return;
        postJSON("/api/system/power", { action: b.dataset.a }).then(function () { m.querySelector("#m-msg").textContent = "Okay — " + b.dataset.a + "…"; });
      };
    });
    m.querySelector("#hs-save").onclick = function () {
      postJSON("/api/system/hotspot", { ssid: m.querySelector("#hs-name").value, password: m.querySelector("#hs-pass").value })
        .then(function (r) { m.querySelector("#m-msg").textContent = r.ok ? "Saved. Devices need to rejoin the new network." : r.error; });
    };
  }

  osBar();
  getJSON("/api/status").then(function (s) {
    STATUS = s;
    document.getElementById("status").innerHTML = "· " + s.guides + " guides · " + s.books + " library books · AI " + (s.ai ? "on" : "off") +
      ' · <a href="/updates">Updates</a>';
  }).catch(function () {}).then(route);
})();
