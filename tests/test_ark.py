"""End-to-end tests: real server, real ZIM file, mock LLM.  python3 -m unittest -v"""
import http.client
import json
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


class ArkTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import make_test_zim
        cls.tmp = tempfile.TemporaryDirectory()
        data = Path(cls.tmp.name)
        (data / "zim").mkdir()
        make_test_zim.make(str(data / "zim" / "testbook_en_all_2026-01.zim"), 200)
        (data / "zim" / "broken_2026-01.zim").write_bytes(b"not a zim")  # partial download
        cls.port, llm_port = free_port(), free_port()
        env = dict(os.environ, ARK_DATA_DIR=str(data), ARK_PORT=str(cls.port), ARK_HOST="127.0.0.1",
                   ARK_LLM_URL=f"http://127.0.0.1:{llm_port}",
                   ARK_LLM_COMMAND=f"{sys.executable} {ROOT}/tests/mock_llm.py {llm_port}",
                   ARK_LLM_IDLE_STOP_S="1", ARK_IDLE_CLOSE_S="1")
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
