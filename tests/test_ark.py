"""End-to-end tests: real server, real ZIM file, mock LLM.  python3 -m unittest -v"""
import http.client
import json
import re
import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def make_vault(root):
    """A tiny vault: one zipped Gutenberg-style book and one 3 MB 'installer'."""
    import hashlib
    import zipfile
    book = root / "books" / "pg11"
    book.mkdir(parents=True)
    with zipfile.ZipFile(book / "book.zip", "w") as z:
        z.writestr("11-h/images/cover.jpg", b"\xff\xd8fakejpeg")
        z.writestr("11-h/11-h.htm", "<html><title>Alice's Adventures in Wonderland</title>"
                                     '<body><img src="images/cover.jpg">Down the Rabbit-Hole</body></html>')
    (book / "book.epub").write_bytes(b"PK epub")
    sw = root / "software" / "ventoy"
    sw.mkdir(parents=True)
    (sw / "ventoy-windows.zip").write_bytes(os.urandom(3_000_000))

    def f(p):
        return dict(name=p.name, size=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    (root / "manifest.json").write_text(json.dumps({"items": [
        dict(id="pg11", kind="books", title="Alice's Adventures in Wonderland", author="Lewis Carroll",
             shelf="kids", files=[f(book / "book.zip"), f(book / "book.epub")]),
        dict(id="ventoy", kind="software", title="Ventoy (multi-boot USB maker)", category="Rescue tools",
             platform="Windows", files=[f(sw / "ventoy-windows.zip")]),
    ]}))


def make_fda_labels(raw_dir):
    """A miniature openFDA drug-label export in the real file format."""
    import zipfile
    def lab(generic, brand, ptype, eff, **sections):
        return dict(effective_time=eff, openfda=dict(generic_name=[generic.upper()], brand_name=[brand],
                    product_type=[ptype], route=["ORAL"], manufacturer_name=["Acme"]),
                    **{k: [v] for k, v in sections.items()})
    results = [
        lab("ibuprofen", "Advil", "HUMAN OTC DRUG", "20200101", purpose="Pain reliever/fever reducer",
            warnings="Stomach bleeding warning: this product contains an NSAID. Do not take with aspirin."),
        lab("ibuprofen", "Motrin", "HUMAN OTC DRUG", "20240101", purpose="Pain reliever/fever reducer",
            dosage_and_administration="Adults: take 1 tablet every 4 to 6 hours.",
            warnings="Stomach bleeding warning: this product contains an NSAID."),
        lab("warfarin sodium", "Coumadin", "HUMAN PRESCRIPTION DRUG", "20230501",
            boxed_warning="WARNING: BLEEDING RISK. Warfarin can cause major or fatal bleeding.",
            indications_and_usage="Prophylaxis and treatment of venous thrombosis.",
            drug_interactions="7 DRUG INTERACTIONS Concomitant use of NSAIDs, including ibuprofen, increases the risk of bleeding. Monitor INR closely."),
        lab("naproxen sodium", "Aleve", "HUMAN OTC DRUG", "20230101", purpose="Pain reliever/fever reducer"),
        lab("amoxicillin", "Amoxil", "HUMAN PRESCRIPTION DRUG", "20220101",
            indications_and_usage="Infections of the ear, nose, and throat caused by susceptible bacteria.",
            dosage_and_administration="Children: 25 mg/kg/day in divided doses every 12 hours."),
        lab("dog wormer", "PetCare", "VETERINARY", "20220101", purpose="Dewormer"),
        {"effective_time": "20220101", "purpose": ["no openfda block, skipped"]},
    ]
    raw_dir.mkdir(parents=True)
    body = json.dumps({"meta": {"results": {"total": len(results)}}, "results": results}, indent=1)
    with zipfile.ZipFile(raw_dir / "drug-label-0001-of-0001.json.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("drug-label-0001-of-0001.json", body)


class ArkTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import make_test_zim
        cls.tmp = tempfile.TemporaryDirectory()
        data = Path(cls.tmp.name)
        (data / "zim").mkdir()
        make_test_zim.make(str(data / "zim" / "testbook_en_all_2026-01.zim"), 200)
        (data / "zim" / "broken_2026-01.zim").write_bytes(b"not a zim")  # partial download
        cls.vault_dir = data / "vault"
        make_vault(cls.vault_dir)
        make_fda_labels(data / "drugs-raw")
        subprocess.run([sys.executable, str(ROOT / "scripts" / "dictionary.py"), "build", "--src",
                        str(ROOT / "tests" / "dictionary_fixture.jsonl"), "--out", str(data / "dictionary.sqlite")],
                       check=True, capture_output=True)
        try:
            import make_test_map
            (data / "maps").mkdir()
            make_test_map.make(str(data / "maps" / "test-town.pmtiles"), maxzoom=8)
            cls.have_map = True
        except ImportError:  # mapbox-vector-tile / pmtiles not installed
            cls.have_map = False
        subprocess.run([sys.executable, str(ROOT / "scripts" / "translate.py"), "es"], check=True, capture_output=True,
                       env=dict(os.environ, ARK_DATA_DIR=str(data), ARK_TRANSLATOR="mock"))
        subprocess.run([sys.executable, str(ROOT / "scripts" / "drugs.py"), "build"], check=True,
                       env=dict(os.environ, ARK_DATA_DIR=str(data)), capture_output=True)
        cls.port, llm_port = free_port(), free_port()
        env = dict(os.environ, ARK_DATA_DIR=str(data), ARK_PORT=str(cls.port), ARK_HOST="127.0.0.1",
                   ARK_LLM_URL=f"http://127.0.0.1:{llm_port}",
                   ARK_LLM_COMMAND=f"{sys.executable} {ROOT}/tests/mock_llm.py {llm_port}",
                   ARK_LLM_IDLE_STOP_S="1", ARK_LLM_ALWAYS_ON="off", ARK_IDLE_CLOSE_S="1", ARK_AUTO_VAULT="off", ARK_AUTO_UPDATE="off")
        cls.srv = subprocess.Popen([sys.executable, "-m", "ark"], cwd=ROOT, env=env,
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        for _ in range(100):
            try:
                cls.get("/api/status")
                break
            except OSError:
                time.sleep(0.1)

    @classmethod
    def tearDownClass(cls):
        cls.srv.terminate()
        cls.srv.wait()
        cls.tmp.cleanup()

    @classmethod
    def get(cls, path, host=None):
        c = http.client.HTTPConnection("127.0.0.1", cls.port, timeout=30)
        c.request("GET", path, headers={"Host": host} if host else {})
        r = c.getresponse()
        body = r.read()
        c.close()
        return r.status, dict(r.getheaders()), body

    def json(self, path):
        status, _, body = self.get(path)
        self.assertEqual(status, 200, body)
        return json.loads(body)

    def test_status(self):
        s = self.json("/api/status")
        self.assertEqual(s["books"], 1)
        self.assertGreaterEqual(s["guides"], 30)
        self.assertTrue(s["ai"])

    def test_broken_zim_is_skipped_not_fatal(self):
        lib = self.json("/api/library")
        self.assertIn("broken_2026-01.zim", lib["errors"])
        self.assertEqual(lib["books"][0]["title"], "Test Encyclopedia")

    def test_handbook_search(self):
        r = self.json("/api/search?q=how+do+I+purify+water+with+bleach")
        self.assertTrue(r["handbook"])
        self.assertIn("water", r["handbook"][0]["url"])
        self.assertNotIn("text", r["handbook"][0])  # full text is not sent to the browser

    def test_every_school_subject_is_indexed(self):
        slugs = [g["slug"] for g in self.json("/api/guides")]
        for subject in ("math", "english", "science", "history"):
            self.assertTrue(any(s.startswith(f"school/{subject}/") for s in slugs), subject)

    def test_zim_search_and_read(self):
        r = self.json("/api/search?q=bow+drill+friction")
        hits = [x for x in r["library"] if x["title"] == "Bow drill"]
        self.assertTrue(hits, r["library"])
        self.assertIn("<mark>", hits[0]["snippet"])
        status, headers, body = self.get(hits[0]["url"])
        self.assertEqual(status, 200)
        self.assertIn(b"spindle", body)

    def test_zim_redirects_and_main_page(self):
        status, headers, _ = self.get("/zim/testbook_en_all_2026-01/Fire_by_friction")
        self.assertEqual((status, headers["Location"]), (302, "/zim/testbook_en_all_2026-01/Bow_drill"))
        status, headers, _ = self.get("/zim/testbook_en_all_2026-01/")
        self.assertEqual(headers["Location"], "/zim/testbook_en_all_2026-01/Main_Page")

    def test_search_is_under_two_seconds(self):
        t = time.monotonic()
        r = self.json("/api/search?q=copper+roof+timber+winter")
        self.assertLess(time.monotonic() - t, 2.0)
        self.assertTrue(r["library"])

    def test_captive_portal_redirects(self):
        status, headers, _ = self.get("/generate_204")
        self.assertEqual(status, 302)
        status, headers, _ = self.get("/anything", host="www.google.com")
        self.assertEqual(status, 302)
        self.assertTrue(headers["Location"].endswith("/"))

    def test_static_and_path_traversal(self):
        self.assertEqual(self.get("/")[0], 200)
        self.assertEqual(self.get("/guide/survival/fire")[0], 200)
        self.assertEqual(self.get("/../ark/config.py")[0], 404)
        self.assertEqual(self.get("/%2e%2e/ark/config.py")[0], 404)

    def test_book_reads_straight_from_zip(self):
        v = self.json("/api/vault")
        book = next(i for i in v["items"] if i["id"] == "pg11")
        status, headers, _ = self.get(book["read_url"])
        self.assertEqual((status, headers["Location"]), (302, "/vault/read/pg11/11-h/11-h.htm"))
        status, headers, body = self.get(headers["Location"])
        self.assertIn(b"Rabbit-Hole", body)
        status, headers, body = self.get("/vault/read/pg11/11-h/images/cover.jpg")  # relative image
        self.assertEqual((status, headers["Content-Type"]), (200, "image/jpeg"))
        self.assertEqual(self.get("/vault/read/pg11/../../manifest.json")[0], 404)

    def test_software_download_supports_resume(self):
        url = "/vault/file/software/ventoy/ventoy-windows.zip"
        status, headers, body = self.get(url)
        self.assertEqual((status, len(body)), (200, 3_000_000))
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        c.request("GET", url, headers={"Range": "bytes=2999000-"})
        r = c.getresponse()
        self.assertEqual((r.status, len(r.read())), (206, 1000))
        self.assertEqual(r.getheader("Content-Range"), "bytes 2999000-2999999/3000000")
        # only files listed in the manifest are served
        self.assertEqual(self.get("/vault/file/software/ventoy/../../manifest.json")[0], 404)

    def test_vault_lists_catalog_before_download(self):
        v = self.json("/api/vault")
        ventoy = next(i for i in v["items"] if i["id"] == "ventoy")
        self.assertFalse(ventoy.get("missing"))          # downloaded: real files
        organic = next(i for i in v["items"] if i["id"] == "organic-maps-android")
        self.assertTrue(organic["missing"] and organic["essential"] and organic["mb"] > 0)
        self.assertTrue(any(i["kind"] == "books" and i.get("missing") for i in v["items"]))

    def test_vault_download_rejects_bad_requests(self):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        c.request("POST", "/api/vault/download", body=b'{"kind": "shell"}', headers={"Content-Type": "application/json"})
        self.assertEqual(c.getresponse().status, 400)

    def test_vault_items_show_in_search(self):
        r = self.json("/api/search?q=alice+wonderland")
        self.assertTrue(any(x["source"] == "vault" and x["url"] == "/vault/read/pg11/" for x in r["handbook"]))

    def test_hunting_guides_indexed(self):
        r = self.json("/api/search?q=cast+lead+bullets")
        self.assertIn("/guide/hunting/bullets-casting-and-reloading", r["handbook"][0]["url"])
        r = self.json("/api/search?q=how+to+make+a+spear")
        self.assertIn("/guide/hunting/handmade-weapons", r["handbook"][0]["url"])

    def test_drug_reference_dedupes_and_merges_brands(self):
        found = self.json("/api/drugs/search?q=motrin")
        self.assertEqual(len(found), 1)
        d = found[0]
        self.assertEqual((d["generic"], d["brands"], d["type"]), ("Ibuprofen", ["Advil", "Motrin"], "Over the counter"))
        full = self.json(f"/api/drugs/{d['id']}")
        keys = [s["key"] for s in full["sections"]]
        self.assertIn("dosage_and_administration", keys)  # the newer (2024) label was kept
        self.assertEqual([x["generic"] for x in self.json("/api/drugs/search?q=dog+wormer")], [])

    def test_drug_search_by_condition_and_boxed_warning_first(self):
        amox = self.json("/api/drugs/search?q=ear+infection")
        self.assertEqual(amox[0]["generic"], "Amoxicillin")
        warf = self.json("/api/drugs/search?q=coumadin")[0]
        self.assertEqual(self.json(f"/api/drugs/{warf['id']}")["sections"][0]["key"], "boxed_warning")

    def test_drug_interactions(self):
        ibu = self.json("/api/drugs/search?q=ibuprofen")[0]["id"]
        warf = self.json("/api/drugs/search?q=warfarin")[0]["id"]
        r = self.json(f"/api/drugs/interactions?a={warf}&b={ibu}")
        self.assertTrue(any("bleeding" in m["text"] for m in r["a_mentions_b"]))
        self.assertEqual(r["b_mentions_a"], [])
        # naproxen isn't named in the warfarin label, but "NSAIDs" is: still flagged
        nap = self.json("/api/drugs/search?q=naproxen")[0]["id"]
        r = self.json(f"/api/drugs/interactions?a={warf}&b={nap}")
        self.assertEqual(r["a_mentions_b"][0]["via"], "as one of the NSAIDs")

    def test_drugs_in_unified_search(self):
        r = self.json("/api/search?q=tylenol+or+advil")
        self.assertTrue(any(x["source"] == "drugs" and x["title"].startswith("Ibuprofen") for x in r["handbook"]))
        r = self.json("/api/search?q=child+fever+medicine+dose")
        self.assertTrue(any(x["url"].startswith("/guide/medical/medicines") for x in r["handbook"]))

    def test_maps(self):
        if not self.have_map:
            self.skipTest("needs mapbox-vector-tile and pmtiles")
        m = self.json("/api/maps")[0]
        self.assertEqual((m["name"], m["max_zoom"]), ("test-town", 8))
        self.assertAlmostEqual(m["bounds"][0], -97.9)
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        c.request("GET", m["url"], headers={"Range": "bytes=0-126"})
        r = c.getresponse()
        self.assertEqual(r.status, 206)
        self.assertTrue(r.read().startswith(b"PMTiles"))
        self.assertEqual(self.get("/mapdata/../handbook.sqlite")[0], 404)
        self.assertEqual(self.get("/vendor/fonts/Noto%20Sans%20Regular/0-255.pbf")[0], 200)

    def test_languages(self):
        # Spanish search prefers the Spanish version of a section
        r = self.json("/api/search?q=purify+water&lang=es")
        self.assertEqual(r["handbook"][0]["lang"], "es")
        self.assertEqual(self.json("/api/search?q=purify+water")["handbook"][0]["lang"], "en")
        # machine-translated guide is marked; ?orig=1 gives the English original
        g = self.json("/api/guide/survival/water?lang=es")
        self.assertTrue(g["machine_translated"] and g["title"].startswith("[es]"))
        self.assertEqual(self.json("/api/guide/survival/water?lang=es&orig=1")["lang"], "en")
        # a language with no translations falls back to English
        self.assertEqual(self.json("/api/guide/survival/water?lang=fr")["lang"], "en")
        # hand-written emergency cards are never marked machine-translated
        card = self.json("/api/guide/emergency/ar?lang=ar")
        self.assertFalse(card["machine_translated"])
        self.assertIn("بطاقة الطوارئ", card["title"])
        # guide lists are titled in the user's language, without emergency cards
        titles = {x["slug"]: x["title"] for x in self.json("/api/guides?lang=es")}
        self.assertTrue(titles["survival/fire"].startswith("[es]"))
        self.assertFalse(any(k.startswith("emergency/") for k in titles))

    def test_every_language_has_an_emergency_card_and_full_ui(self):
        import re as _re
        langs = ["en", "es", "fr", "pt", "de", "zh", "ar", "hi", "ru", "vi"]
        for l in langs:
            self.assertEqual(self.get(f"/api/guide/emergency/{l}")[0], 200, l)
        js = (ROOT / "web" / "i18n.js").read_text()
        n_keys = js.split("var K = [")[1].split("];")[0].count('",') + 1
        for l in langs[1:]:
            block = js.split(f"    {l}: [")[1].split("]")[0]
            self.assertEqual(len(_re.findall(r'"(?:[^"\\]|\\.)*"', block)), n_keys, l)

    def post(self, path, obj):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        c.request("POST", path, json.dumps(obj), {"Content-Type": "application/json"})
        r = c.getresponse()
        body = json.loads(r.read() or b"{}")
        c.close()
        return r.status, body

    def test_dictionary_lookup_forms_translations_and_meanings(self):
        from urllib.parse import quote
        r = self.json("/api/dict?w=Water&lang=es")
        self.assertEqual((r["via"], r["entries"][0]["word"]), ("word", "water"))
        self.assertEqual(r["entries"][0]["tr"]["es"][0]["w"], "agua")
        self.assertEqual([t["w"] for t in r["entries"][0]["tr"]["zh"]], ["水"])  # Mandarin only, no dialects
        r = self.json("/api/dict?w=geese")
        self.assertEqual((r["via"], r["base"], r["entries"][0]["word"]), ("form", "goose", "goose"))
        self.assertEqual(self.json("/api/dict?w=ran")["entries"][0]["word"], "run")
        r = self.json("/api/dict?lang=hi&w=" + quote("दौड़ना"))  # translations listed under a sense
        self.assertEqual((r["via"], r["entries"][0]["word"]), ("translation", "run"))
        # Russian stress mark and capital letters don't matter
        self.assertEqual(self.json("/api/dict?lang=ru&w=" + quote("ВОДА"))["entries"][0]["word"], "water")
        r = self.json("/api/dict?w=agua&lang=es")
        self.assertEqual((r["via"], r["from_lang"], r["entries"][0]["word"]), ("translation", "es", "water"))
        r = self.json("/api/dict?w=fear%20of%20heights")
        self.assertEqual(r["meanings"][0]["word"], "acrophobia")
        self.assertIn("water", self.json("/api/dict?w=watr")["suggestions"])
        r = self.json("/api/search?q=agua&lang=es")
        self.assertEqual(r["handbook"][0]["source"], "dictionary")
        self.assertTrue(self.json("/api/dict/info")["available"])

    def test_chat_with_noah_streams_sources_and_answer(self):
        msgs = [{"role": "user", "content": "how do I purify water?"},
                {"role": "assistant", "content": "Boil it."},
                {"role": "user", "content": "with bleach?"}]  # short follow-up: searched with the earlier question
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=60)
        c.request("POST", "/api/chat", json.dumps({"messages": msgs, "lang": "en"}), {"Content-Type": "application/json"})
        r = c.getresponse()
        self.assertEqual(r.getheader("Content-Type"), "text/event-stream")
        text = r.read().decode()
        c.close()
        sources = json.loads(text.split("event: sources\ndata: ")[1].split("\n")[0])
        self.assertTrue(any("water" in s["url"] for s in sources), sources)
        self.assertIn("event: token", text)
        self.assertIn("event: done", text)
        self.assertEqual(self.post("/api/chat", {"messages": [{"role": "assistant", "content": "hi"}]})[0], 400)
        self.assertEqual(self.get("/noah")[0], 200)

    def test_phone_home_screen_and_connect_page(self):
        status, headers, body = self.get("/manifest.webmanifest")
        self.assertEqual(status, 200)
        self.assertIn("manifest+json", headers.get("Content-Type", ""))
        man = json.loads(body)
        self.assertEqual((man["short_name"], man["display"]), ("Ark", "standalone"))
        for icon in man["icons"]:
            self.assertEqual(self.get(icon["src"])[0], 200)
        status, _, html = self.get("/")
        self.assertIn(b'rel="apple-touch-icon"', html)
        self.assertEqual(self.get("/icons/icon-180.png")[0], 200)
        self.assertEqual(self.get("/connect")[0], 200)
        self.assertEqual(self.get("/qr.js")[0], 200)
        addrs = self.json("/api/system")["addresses"]
        self.assertTrue(addrs and all(a.startswith("http://") for a in addrs), addrs)

    def test_game_leaderboard(self):
        for name, sc in (("Ann", 50), ("Bo<b>", 120), ("Cy", 80)):
            status, res = self.post("/api/games/score", {"game": "unit-test", "name": name, "score": sc})
            self.assertEqual(status, 200)
        self.assertEqual(res["rank"], 2)
        top = self.json("/api/games/scores?game=unit-test")
        self.assertEqual([e["score"] for e in top], [120, 80, 50])
        self.assertEqual(top[0]["name"], "Bob")  # markup stripped from names
        self.post("/api/games/score", {"game": "unit-fast", "name": "A", "score": 30, "lower": True})
        status, res = self.post("/api/games/score", {"game": "unit-fast", "name": "B", "score": 20, "lower": True})
        self.assertEqual(res["rank"], 1)  # lower-is-better games keep the smallest first
        self.assertEqual(self.post("/api/games/score", {"game": "../x", "name": "A", "score": 1})[0], 400)
        self.assertEqual(self.post("/api/games/score", {"game": "ok", "name": "A", "score": "lots"})[0], 400)

    def test_game_rooms_relay_messages(self):
        status, host = self.post("/api/games/create", {"game": "unit-board", "name": "Host"})
        self.assertEqual((status, host["seat"]), (200, 0))
        self.assertEqual(len(self.json("/api/games/rooms?game=unit-board")), 1)
        status, guest = self.post("/api/games/join", {"room": host["room"], "name": "Guest"})
        self.assertEqual((status, guest["seat"], len(guest["players"])), (200, 1, 2))
        self.assertEqual(self.json("/api/games/rooms?game=unit-board"), [])  # full rooms are not listed
        self.assertEqual(self.post("/api/games/join", {"room": host["room"], "name": "Late"})[0], 400)
        self.assertEqual(self.post("/api/games/send", {"room": host["room"], "token": "wrong", "data": {}})[0], 404)
        self.post("/api/games/send", {"room": host["room"], "token": host["token"], "data": {"move": 0}})
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        c.request("GET", f"/api/games/events?room={host['room']}&token={guest['token']}")
        r = c.getresponse()
        self.assertEqual(r.getheader("Content-Type"), "text/event-stream")
        seen = []
        while not any('"move": 0' in l for l in seen):
            seen.append(r.fp.readline().decode())
        c.close()
        self.assertTrue(any('"from": 0' in l for l in seen))

    def test_games_page_and_scripts_are_served(self):
        status, _, body = self.get("/games/chess")
        self.assertEqual(status, 200)
        self.assertIn(b"<main", body)  # single-page app shell
        status, _, body = self.get("/g/kit.js")
        self.assertEqual(status, 200)
        ids = re.findall(r'\{ id: "([a-z]+)"', body.decode())
        self.assertGreaterEqual(len(ids), 25)
        for gid in ids:
            self.assertEqual(self.get(f"/g/{gid}.js")[0], 200, gid)

    def test_ai_starts_on_demand_streams_and_stops_when_idle(self):
        status, _, body = self.get("/api/ask?q=how+to+purify+water")
        text = body.decode()
        self.assertIn("event: sources", text)
        self.assertIn("event: status", text)  # model had to be woken up
        tokens = "".join(json.loads(l[6:]) for l in text.splitlines()
                         if l.startswith("data: ") and "event: token" in text.split(l)[0][-40:])
        self.assertEqual(tokens, "Boil water for 1 minute [1].")
        self.assertIn("event: done", text)
        self.assertTrue(self.json("/api/status")["ai_loaded"])
        deadline = time.monotonic() + 60  # reaper runs every 30 s; idle limit is 1 s here
        while time.monotonic() < deadline and self.json("/api/status")["ai_loaded"]:
            time.sleep(1)
        self.assertFalse(self.json("/api/status")["ai_loaded"], "model should stop after idling")
        self.assertTrue(self.json("/api/status")["ai"])  # still available on demand


if __name__ == "__main__":
    unittest.main()


class AlwaysOnAITest(unittest.TestCase):
    """With ARK_LLM_ALWAYS_ON the model starts by itself and comes back after a crash."""

    def test_model_starts_at_boot_and_restarts_after_crash(self):
        from ark import ai, config
        port = free_port()
        saved = (config.LLM_URL, config.LLM_COMMAND, config.LLM_ALWAYS_ON)
        config.LLM_URL = f"http://127.0.0.1:{port}"
        config.LLM_COMMAND = f"{sys.executable} {ROOT}/tests/mock_llm.py {port}"
        config.LLM_ALWAYS_ON = True
        orig_keeper = ai.ModelManager._keeper
        ai.ModelManager._keeper = lambda self: orig_keeper(self, interval=0.5)
        try:
            mm = ai.ModelManager()
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline and not ai.available():
                time.sleep(0.25)
            self.assertTrue(ai.available(), "model should start without any request")
            mm.proc.kill()
            mm.proc.wait()
            time.sleep(0.5)
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline and not ai.available():
                time.sleep(0.25)
            self.assertTrue(ai.available(), "keeper should restart the model")
        finally:
            ai.ModelManager._keeper = orig_keeper
            mm.close()
            config.LLM_URL, config.LLM_COMMAND, config.LLM_ALWAYS_ON = saved


class NoahAutoSetupTest(unittest.TestCase):
    """ark/ai_setup.py installs llama-server + a model by itself (here from local fake downloads)."""

    def test_picks_the_right_download_for_each_system(self):
        from ark import ai_setup
        rel = {"assets": [{"name": n} for n in (  # names as published for llama.cpp b12898
               "llama-b1-bin-win-cpu-x64.zip", "llama-b1-bin-win-cuda-12.4-x64.zip", "cudart-llama-bin-win-cuda-12.4-x64.zip",
               "llama-b1-bin-win-cpu-arm64.zip", "llama-b1-bin-macos-arm64.tar.gz", "llama-b1-bin-macos-x64.tar.gz",
               "llama-b1-bin-ubuntu-x64.tar.gz", "llama-b1-bin-ubuntu-vulkan-x64.tar.gz", "llama-b1-bin-ubuntu-arm64.tar.gz",
               "llama-b1-bin-linux-arm64-snapdragon.tar.gz", "llama-b1-bin-ubuntu-vulkan-arm64.tar.gz")]}
        pick = lambda sysname, mach: (ai_setup.pick_asset(rel, ai_setup.asset_patterns(sysname, mach)) or {}).get("name")
        self.assertEqual(pick("Windows", "AMD64"), "llama-b1-bin-win-cpu-x64.zip")
        self.assertEqual(pick("Windows", "ARM64"), "llama-b1-bin-win-cpu-arm64.zip")
        self.assertEqual(pick("Darwin", "arm64"), "llama-b1-bin-macos-arm64.tar.gz")
        self.assertEqual(pick("Linux", "x86_64"), "llama-b1-bin-ubuntu-x64.tar.gz")
        self.assertEqual(pick("Linux", "aarch64"), "llama-b1-bin-ubuntu-arm64.tar.gz")  # Raspberry Pi
        self.assertIsNone(ai_setup.pick_asset({"assets": []}, ai_setup.asset_patterns("Linux", "aarch64")))

    @unittest.skipIf(os.name == "nt", "uses a shell script as the fake server")
    def test_installs_model_and_server_then_noah_can_start(self):
        import zipfile
        from ark import ai_setup, config
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "model.gguf").write_bytes(b"GGUF fake model")
            import io
            import tarfile
            with tarfile.open(d / "llama-b9-bin-test.tar.gz", "w:gz") as tf:  # Linux/Mac builds are .tar.gz
                data = b"#!/bin/sh\necho version 9\n"
                info = tarfile.TarInfo("build/bin/llama-server")
                info.size, info.mode = len(data), 0o755
                tf.addfile(info, io.BytesIO(data))
            # like the real API: a list, and the newest release ("v1.1.0") has no builds at all
            (d / "release.json").write_text(json.dumps([{"tag_name": "v1.1.0", "assets": []}, {"tag_name": "b9", "assets": [
                {"name": "llama-b9-bin-test.tar.gz", "size": 100,
                 "browser_download_url": (d / "llama-b9-bin-test.tar.gz").as_uri()}]}]))
            saved = (config.DATA_DIR, config.LLM_COMMAND, config.AUTO_AI, ai_setup.RELEASES, dict(ai_setup.MODELS),
                     ai_setup.asset_patterns)
            try:
                config.DATA_DIR, config.LLM_COMMAND, config.AUTO_AI = d / "data", "", "on"
                ai_setup.RELEASES = (d / "release.json").as_uri()
                for key in ai_setup.MODELS:  # never download real models in tests
                    ai_setup.MODELS[key] = (f"{key}.gguf", (d / "model.gguf").as_uri())
                ai_setup.asset_patterns = lambda *a: [r"bin-test\.tar\.gz$"]
                self.assertEqual(ai_setup.argv(), [])          # nothing installed yet
                self.assertTrue(ai_setup.ensure(log=lambda *a: None))
                argv = ai_setup.argv()
                self.assertTrue(argv[0].endswith("llama-server") and Path(argv[0]).exists())
                self.assertEqual(argv[argv.index("-m") + 1], str(d / "data" / "ai" / f"{ai_setup.plan_models()[0]}.gguf"))
                self.assertEqual(ai_setup.state()["version"], "b9")
                self.assertTrue(ai_setup.ensure(log=lambda *a: None))  # second run: nothing to do
            finally:
                (config.DATA_DIR, config.LLM_COMMAND, config.AUTO_AI, ai_setup.RELEASES, models,
                 ai_setup.asset_patterns) = saved
                ai_setup.MODELS.clear(); ai_setup.MODELS.update(models)

    def test_desktop_update_swaps_in_a_complete_copy(self):
        from ark import updater
        with tempfile.TemporaryDirectory() as d:
            app = Path(d) / "app"
            calls = []

            def fake_update(root, repo, token="", branch="main"):
                calls.append(root)
                (Path(root) / "ark").mkdir(parents=True, exist_ok=True)
                (Path(root) / "ark" / "server.py").write_text("# new")
                (Path(root) / ".ark_version").write_text("abc123")
                return True
            saved = (updater._api, updater.update_code)
            try:
                updater._api = lambda url, token: __import__("io").BytesIO(json.dumps({"sha": "abc123"}).encode())
                updater.update_code = fake_update
                self.assertTrue(updater.update_desktop_copy(app, "x/y"))
                self.assertEqual((app / ".ark_version").read_text(), "abc123")
                self.assertFalse((Path(d) / "app.next").exists())
                self.assertFalse(updater.update_desktop_copy(app, "x/y"))  # already current
                self.assertEqual(len(calls), 1)
            finally:
                updater._api, updater.update_code = saved


class DataDriveTest(unittest.TestCase):
    """Ark OS puts its data on the big data drive and sizes the library to it — nothing to do by hand."""

    def test_library_profile_follows_drive_size(self):
        import shutil
        from ark import updater
        from unittest import mock
        shutil_usage = type(shutil.disk_usage("/"))
        for total, want in ((1000e9, "full"), (500e9, "full"), (256e9, "standard"), (128e9, "essential")):
            with mock.patch("shutil.disk_usage", return_value=shutil_usage(total, 0, total)):
                self.assertEqual(updater.library_profile("auto", ROOT), want)
        self.assertEqual(updater.library_profile("standard", ROOT), "standard")

    @unittest.skipIf(os.name == "nt", "bash script")
    def test_storage_script_uses_drive_and_never_formats_a_used_one(self):
        lsblk_rows = {
            "partitioned": ['NAME="sda" TYPE="disk" SIZE="64000000000" FSTYPE="" PKNAME=""',
                            'NAME="sda2" TYPE="part" SIZE="63000000000" FSTYPE="ext4" PKNAME="sda"',
                            'NAME="sdb" TYPE="disk" SIZE="1000204886016" FSTYPE="" PKNAME=""',
                            'NAME="sdb1" TYPE="part" SIZE="1000203837440" FSTYPE="exfat" PKNAME="sdb"'],
            "blank": ['NAME="sda" TYPE="disk" SIZE="64000000000" FSTYPE="" PKNAME=""',
                      'NAME="sda2" TYPE="part" SIZE="63000000000" FSTYPE="ext4" PKNAME="sda"',
                      'NAME="sdb" TYPE="disk" SIZE="1000204886016" FSTYPE="" PKNAME=""'],
            "none": ['NAME="sda" TYPE="disk" SIZE="64000000000" FSTYPE="" PKNAME=""',
                     'NAME="sda2" TYPE="part" SIZE="63000000000" FSTYPE="ext4" PKNAME="sda"'],
        }
        for case, rows in lsblk_rows.items():
            with self.subTest(case), tempfile.TemporaryDirectory() as d:
                d = Path(d)
                fake = d / "bin"
                fake.mkdir()
                log = d / "calls.log"
                (fake / "lsblk").write_text("#!/bin/bash\nif [[ \"$*\" == *-bnPo* ]]; then cat <<'L'\n" + "\n".join(rows) +
                                            "\nL\nelif [[ \"$*\" == *PKNAME* ]]; then echo sda; fi\n")
                for tool in ("findmnt", "udevadm", "blkid", "wipefs", "mount", "umount", "mountpoint", "mkfs.ext4",
                             "chown", "sleep"):
                    body = f'echo "{tool} $*" >> "{log}"\n'
                    body += {"findmnt": "echo /dev/sda2\n", "mountpoint": "exit 1\n"}.get(tool, "")
                    (fake / tool).write_text("#!/bin/bash\n" + body)
                for f in fake.iterdir():
                    f.chmod(0o755)
                data = d / "opt" / "ark" / "data"
                (data / "zim").mkdir(parents=True)
                (data / "zim" / "book.zim").write_text("x")
                env = dict(os.environ, PATH=f"{fake}:{os.environ['PATH']}", ARK_DEST=str(d / "opt" / "ark"),
                           ARK_MNT=str(d / "mnt"))
                out = subprocess.run(["bash", str(ROOT / "scripts" / "setup_storage.sh")], env=env,
                                     capture_output=True, text=True).stdout
                calls = log.read_text() if log.exists() else ""
                if case == "none":
                    self.assertIn("no data drive", out)
                    self.assertTrue((data / "zim" / "book.zim").exists())
                    continue
                self.assertEqual("mkfs.ext4" in calls, case == "blank", calls)   # only a blank drive is formatted
                self.assertIn("/dev/sdb1" if case == "partitioned" else "/dev/sdb", out)
                self.assertTrue(data.is_symlink())
                self.assertTrue((d / "mnt" / "ark-data" / "zim" / "book.zim").exists())  # earlier downloads moved over


class DownloadSizeTest(unittest.TestCase):
    def test_catalog_sizes_rounded_to_kib_are_accepted(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        import download_content as d
        self.assertTrue(d.size_ok(27945133, 27945984))      # Kiwix catalog rounds up to whole KiB
        self.assertTrue(d.size_ok(1000, 1000))
        self.assertFalse(d.size_ok(27000000, 27945984))     # truly incomplete
        self.assertFalse(d.size_ok(999, 1000))              # exact sizes from the server must match
        self.assertTrue(d.size_ok(5, 0))                    # unknown size


class NoahModelByDemandTest(unittest.TestCase):
    """With two models installed, Noah uses the large one when quiet and the small one when busy."""

    def test_switches_to_small_when_busy_and_back_when_quiet(self):
        from ark import ai, ai_setup, config
        port = free_port()
        saved = (config.LLM_URL, config.LLM_ALWAYS_ON, config.LLM_CALM_MIN, ai_setup.model_keys, ai_setup.argv)
        config.LLM_URL, config.LLM_ALWAYS_ON = f"http://127.0.0.1:{port}", False
        launched = []

        def fake_argv(key=None):
            launched.append(key)
            return [sys.executable, str(ROOT / "tests" / "mock_llm.py"), str(port)]
        ai_setup.model_keys, ai_setup.argv = (lambda: ["large", "small"]), fake_argv
        mm = ai.ModelManager()
        try:
            self.assertEqual(mm.wanted(), "large")                      # quiet
            self.assertTrue(mm.ensure_running())
            self.assertEqual(mm.loaded, "large")
            mm.starts = [time.monotonic()] * config.LLM_BUSY_PER_5MIN    # a burst of questions
            self.assertEqual(mm.wanted(), "small")
            self.assertTrue(mm.ensure_running(idle_others=False))        # someone mid-answer: don't switch yet
            self.assertEqual(mm.loaded, "large")
            self.assertTrue(mm.ensure_running())                          # between answers: switch
            self.assertEqual(mm.loaded, "small")
            mm.starts, mm.busy_until = [], time.monotonic() - 1          # calm period over
            self.assertEqual(mm.wanted(), "large")
            self.assertTrue(mm.ensure_running())
            self.assertEqual(mm.loaded, "large")
            self.assertEqual(launched, ["large", "small", "large"])
            msgs = [{"role": "system", "content": "test"}, {"role": "user", "content": "Sources: none"}]
            answer = "".join(c for k, c in mm.run(msgs) if k == "token")
            self.assertTrue(answer)
        finally:
            mm.close()
            config.LLM_URL, config.LLM_ALWAYS_ON, config.LLM_CALM_MIN, ai_setup.model_keys, ai_setup.argv = saved

    def test_plans_two_models_only_with_enough_memory(self):
        from ark import ai_setup, config
        saved = (ai_setup.ram_gb, config.AI_MODEL)
        try:
            config.AI_MODEL = "auto"
            for ram, plan in ((8.4, ["large", "small"]), (16, ["large", "small"]), (4, ["small"]), (2, ["tiny"])):
                ai_setup.ram_gb = lambda r=ram: r
                self.assertEqual(ai_setup.plan_models(), plan)
            config.AI_MODEL = "small"
            self.assertEqual(ai_setup.plan_models(), ["small"])
        finally:
            ai_setup.ram_gb, config.AI_MODEL = saved


class BooksAutoDownloadTest(unittest.TestCase):
    def test_books_every_update_and_manuals_once_per_90_days(self):
        from types import SimpleNamespace
        from ark import jobs
        calls = []
        fake = SimpleNamespace(cmd_books=lambda a: calls.append(("books", a.force)),
                               cmd_preset=lambda a: calls.append(("preset", a.name)))
        saved = (jobs._vault_module, jobs.catalog)
        try:
            jobs._vault_module = lambda root: fake
            jobs.catalog = lambda: SimpleNamespace(PRESETS={"survival-manuals": {}, "usda-food": {}})
            with tempfile.TemporaryDirectory() as d:
                j = jobs.Jobs(Path(d))
                j.fetch_books_and_manuals()
                j.fetch_books_and_manuals()
            self.assertEqual(calls, [("books", False), ("preset", "survival-manuals"), ("preset", "usda-food"),
                                     ("books", False)])  # books checked each time (saved ones skip); manuals once
        finally:
            jobs._vault_module, jobs.catalog = saved


class VaultToolTest(unittest.TestCase):
    """scripts/vault.py verify / protect / repair against a real corrupted file."""

    def run_vault(self, root, *args):
        env = dict(os.environ, ARK_VAULT_DIR=str(root))
        return subprocess.run([sys.executable, str(ROOT / "scripts" / "vault.py"), *args],
                              env=env, capture_output=True, text=True)

    def test_detects_and_repairs_corruption(self):
        import shutil
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            make_vault(root)
            self.assertEqual(self.run_vault(root, "verify").returncode, 0)
            if shutil.which("par2"):
                self.assertEqual(self.run_vault(root, "protect").returncode, 0)
            target = root / "software" / "ventoy" / "ventoy-windows.zip"
            data = bytearray(target.read_bytes())
            data[1_000_000:1_000_100] = b"\0" * 100  # simulate bit rot
            target.write_bytes(bytes(data))
            r = self.run_vault(root, "verify")
            self.assertEqual(r.returncode, 1)
            self.assertIn("CORRUPT", r.stdout)
            status = json.loads((root / "manifest.json").read_text())["items"][1]["files"][0]["status"]
            self.assertEqual(status, "corrupt")
            if not shutil.which("par2"):
                self.skipTest("par2 not installed")
            r = self.run_vault(root, "repair")
            self.assertIn("repaired and verified", r.stdout, r.stdout + r.stderr)
            self.assertEqual(self.run_vault(root, "verify").returncode, 0)


class UpdaterTest(unittest.TestCase):
    """Self-update from git (fast-forward only) and from a GitHub zip."""

    def git(self, cwd, *args):
        return subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *args], cwd=cwd,
                              check=True, capture_output=True, text=True).stdout.strip()

    def test_git_update_fast_forwards_and_respects_local_edits(self):
        from ark import updater
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            self.git(d, "init", "-q", "--bare", "-b", "main", "origin.git")
            self.git(d, "clone", "-q", str(d / "origin.git"), "dev")
            (d / "dev" / "guide.md").write_text("v1")
            self.git(d / "dev", "add", ".")
            self.git(d / "dev", "commit", "-qm", "v1")
            self.git(d / "dev", "push", "-q", "origin", "HEAD:main")
            self.git(d, "clone", "-q", str(d / "origin.git"), "box")       # the user's Ark
            self.assertFalse(updater.update_code(d / "box", "x/y"))         # nothing new
            (d / "dev" / "guide.md").write_text("v2")
            self.git(d / "dev", "commit", "-qam", "v2")
            self.git(d / "dev", "push", "-q", "origin", "HEAD:main")
            self.assertTrue(updater.update_code(d / "box", "x/y"))          # pulled
            self.assertEqual((d / "box" / "guide.md").read_text(), "v2")
            (d / "dev" / "guide.md").write_text("v3")
            self.git(d / "dev", "commit", "-qam", "v3")
            self.git(d / "dev", "push", "-q", "origin", "HEAD:main")
            (d / "box" / "guide.md").write_text("my own edit")
            self.assertFalse(updater.update_code(d / "box", "x/y"))         # never overwrites edits
            self.assertEqual((d / "box" / "guide.md").read_text(), "my own edit")

    def test_zip_update_replaces_code_but_not_data(self):
        import io
        import zipfile
        from unittest import mock
        from ark import updater
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("owner-ark-abc123/content/new.md", "# New guide")
            z.writestr("owner-ark-abc123/data/should_not_copy.txt", "x")

        def fake_api(url, token):
            if url.endswith("/commits/main"):
                return io.BytesIO(json.dumps({"sha": "abc123def"}).encode())
            return io.BytesIO(buf.getvalue())
        with tempfile.TemporaryDirectory() as d, mock.patch.object(updater, "_api", fake_api):
            d = Path(d)
            (d / "data").mkdir()
            self.assertTrue(updater.update_code(d, "owner/ark"))
            self.assertEqual((d / "content" / "new.md").read_text(), "# New guide")
            self.assertFalse((d / "data" / "should_not_copy.txt").exists())
            self.assertEqual((d / ".ark_version").read_text(), "abc123def")
            self.assertFalse(updater.update_code(d, "owner/ark"))           # same version: no-op

    def test_offline_cycle_just_waits(self):
        from unittest import mock
        from ark import updater
        app = mock.Mock()
        u = updater.Updater(app)
        with mock.patch.object(updater, "online", return_value=False):
            u.cycle()
        self.assertIn("No internet", u.state["last_result"])
        app.jobs.start_fn.assert_not_called()


@unittest.skipUnless(__import__("shutil").which("mcopy") and __import__("shutil").which("mkfs.fat"), "needs mtools, dosfstools")
class OSImageTest(unittest.TestCase):
    """Build Ark OS on a miniature Raspberry Pi OS image, then run first boot against a fake root."""

    def fake_base(self, d, cloud_init):
        import struct
        env = dict(os.environ, MTOOLS_SKIP_CHECK="1")
        fat = d / "fat.bin"
        subprocess.run(["truncate", "-s", "40M", str(fat)], check=True)
        subprocess.run(["mkfs.fat", "-F", "32", str(fat)], check=True, capture_output=True)
        (d / "cmdline.txt").write_text("console=tty1 root=PARTUUID=1234-02 rootwait\n")
        files = ["cmdline.txt"]
        if cloud_init:
            (d / "user-data").write_text("#cloud-config\nruncmd:\n  - [echo, hi]\n")
            files.append("user-data")
        for f in files:
            subprocess.run(["mcopy", "-i", str(fat), str(d / f), "::/" + f], check=True, env=env)
        img = d / "base.img"
        with open(img, "wb") as o:
            mbr = bytearray(512)
            mbr[446:462] = bytes([0, 0, 0, 0, 0x0C, 0, 0, 0]) + struct.pack("<II", 2048, 81920)
            mbr[510:512] = b"\x55\xaa"
            o.write(mbr)
            o.seek(2048 * 512)
            o.write(fat.read_bytes())
        return img

    def read(self, img, path):
        return subprocess.run(["mtype", "-i", f"{img}@@{2048 * 512}", "::/" + path], capture_output=True, text=True,
                              env=dict(os.environ, MTOOLS_SKIP_CHECK="1")).stdout

    def test_build_and_first_boot(self):
        for cloud in (False, True):
            with self.subTest(cloud_init=cloud), tempfile.TemporaryDirectory() as d:
                d = Path(d)
                base = self.fake_base(d, cloud)
                r = subprocess.run([sys.executable, str(ROOT / "os" / "build_image.py"), "--base", str(base),
                                    "--no-compress", "--wifi-password", "it's a secret"], capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                img = next((ROOT / "os" / "build").glob("ark-os-*.img"))
                try:
                    if cloud:
                        ud = self.read(img, "user-data")
                        self.assertIn("[bash, /boot/firmware/ark/firstboot.sh]", ud)
                        self.assertIn("[echo, hi]", ud)          # existing commands kept
                    else:
                        self.assertIn("systemd.run=/boot/firmware/ark/firstboot.sh", self.read(img, "cmdline.txt"))
                    self.assertTrue(self.read(img, "userconf.txt").startswith("ark:$6$"))
                    boot = d / "boot"
                    boot.mkdir()
                    subprocess.run(["mcopy", "-s", "-i", f"{img}@@{2048 * 512}", "::/ark", str(boot)], check=True,
                                   env=dict(os.environ, MTOOLS_SKIP_CHECK="1"))
                    (boot / "cmdline.txt").write_text("x\n")
                    root = d / "root"
                    r = subprocess.run(["bash", str(boot / "ark" / "firstboot.sh")], capture_output=True, text=True,
                                       env=dict(os.environ, ARK_ROOT=str(root), ARK_BOOT=str(boot), ARK_DRY="1"))
                    self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                    self.assertIn("wifi-sec.psk it's a secret", r.stdout)
                    self.assertTrue((root / "opt/ark/ark/server.py").exists())
                    self.assertTrue((root / "etc/systemd/system/ark.service").exists())
                    self.assertIn(f'VERSION="{(ROOT / "os" / "VERSION").read_text().strip()}"', (root / "etc/ark-release").read_text())
                    self.assertIn("ARK_OS_MODE=1", (root / "etc/ark/ark.env").read_text())
                finally:
                    img.unlink()
