"""Start the built desktop app, check it serves Ark, then quit it.  python desktop/smoke_test.py <path to app binary>"""
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request

exe = sys.argv[1]
home = tempfile.mkdtemp()
env = dict(os.environ, HOME=home, USERPROFILE=home, ARK_PORT="8765", ARK_AUTO_UPDATE="off", ARK_AUTO_VAULT="off",
           ARK_NO_BROWSER="1", BROWSER="true")
proc = subprocess.Popen([exe], env=env)
try:
    for _ in range(90):
        try:
            status = json.load(urllib.request.urlopen("http://127.0.0.1:8765/api/status", timeout=2))
            break
        except Exception:
            time.sleep(1)
    else:
        sys.exit("app did not start")
    print("status:", status)
    assert status["guides"] >= 40, status
    lib = json.load(urllib.request.urlopen("http://127.0.0.1:8765/api/library"))
    assert "libzim" not in lib["errors"], lib["errors"]           # Wikipedia support is bundled
    html = urllib.request.urlopen("http://127.0.0.1:8765/").read()
    assert b"Ark" in html
    urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8765/api/system/quit", data=b"{}", method="POST"))
    proc.wait(15)
    print("desktop app OK")
finally:
    if proc.poll() is None:
        proc.kill()
