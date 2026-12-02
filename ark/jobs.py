"""Background downloads for the Vault, started from the web page or automatically.

Runs the same code as scripts/vault.py, one job at a time, and keeps the last
lines of its output so the page can show progress.
"""
import contextlib
import io
import os
import sys
import threading
import time
import urllib.request
from collections import deque
from types import SimpleNamespace

from . import config

sys.path.insert(0, str(config.ROOT / "scripts"))


def _vault_module(root):
    os.environ.setdefault("ARK_VAULT_DIR", str(root))
    import vault  # scripts/vault.py
    vault.VAULT = root
    return vault


def catalog():
    import catalog_vault
    return catalog_vault


class LineLog(io.TextIOBase):
    def __init__(self, sink):
        self.sink, self.buf = sink, ""

    def write(self, s):
        self.buf += s.replace("\r", "\n")
        while "\n" in self.buf:
            line, self.buf = self.buf.split("\n", 1)
            if line.strip():
                self.sink.append(line.rstrip())
        return len(s)


class Jobs:
    def __init__(self, vault_root):
        self.root = vault_root
        self.lock = threading.Lock()
        self.running = None
        self.log = deque(maxlen=60)
        self.finished_at = None

    def status(self):
        return dict(running=self.running, log=list(self.log), finished_at=self.finished_at)

    def start(self, kind, ids=None, size_set=None):
        """kind: software | books | preset. ids: specific items. size_set: essential|all|auto."""
        with self.lock:
            if self.running:
                return False
            self.running = f"{kind}:{size_set or ','.join(ids or [])}"
        threading.Thread(target=self._run, args=(kind, ids, size_set), daemon=True, name="vault-job").start()
        return True

    def start_fn(self, name, fn):
        """Run any function as a job, capturing its printed output."""
        with self.lock:
            if self.running:
                return False
            self.running = name
        def run():
            self.log.clear()
            try:
                with contextlib.redirect_stdout(LineLog(self.log)):
                    fn()
            except Exception as e:
                self.log.append(f"Stopped: {e}")
            finally:
                self.running = None
                self.finished_at = time.time()
        threading.Thread(target=run, daemon=True, name=f"job-{name}").start()
        return True

    def fetch_missing_essentials(self):
        """Download essential vault items not saved yet (called inside a job)."""
        vault = _vault_module(self.root)
        have = {i["id"] for i in vault.load()["items"]}
        want = [s["id"] for s in catalog().SOFTWARE if s.get("essential") and s["id"] not in have
                and (config.AUTO_VAULT == "all" or s.get("mb", 0) <= 500)]
        if config.AUTO_VAULT == "off" or not want:
            print("Nothing new to fetch." if config.AUTO_VAULT != "off" else "Automatic vault downloads are off.")
            return
        vault.cmd_software(SimpleNamespace(set="all", only=want))

    def fetch_books_and_manuals(self):
        """The whole Books shelf (public-domain books; ones already saved are skipped) and the archive.org
        field manuals (survival, medical, fuel, food), refreshed every 90 days. Called inside a job."""
        import json
        import shutil
        from pathlib import Path
        vault = _vault_module(self.root)
        vault.cmd_books(SimpleNamespace(shelf=None, force=False))
        marker = Path(self.root) / ".manuals.json"
        try:
            done = json.loads(marker.read_text())
        except (OSError, ValueError):
            done = {}
        for name in catalog().PRESETS:
            if time.time() - done.get(name, 0) < 90 * 86400:
                continue
            if shutil.disk_usage(self.root).free < 10e9:
                print("Field manuals: less than 10 GB free, skipping.")
                break
            print(f"\n== Field manuals: {name}")
            vault.cmd_preset(SimpleNamespace(name=name))
            done[name] = time.time()
            marker.parent.mkdir(parents=True, exist_ok=True)
            marker.write_text(json.dumps(done))

    def _run(self, kind, ids, size_set):
        self.log.clear()
        try:
            vault = _vault_module(self.root)
            with contextlib.redirect_stdout(LineLog(self.log)):
                if kind == "software":
                    if size_set in ("essential", "auto"):
                        ids = [s["id"] for s in catalog().SOFTWARE if s.get("essential")
                               and (size_set == "essential" or s.get("mb", 0) <= 500)]
                    vault.cmd_software(SimpleNamespace(set="all", only=ids))
                elif kind == "books":
                    vault.cmd_books(SimpleNamespace(shelf=None, force=False))
                elif kind == "preset":
                    for name in ids or []:
                        vault.cmd_preset(SimpleNamespace(name=name))
                print("Finished.")
        except Exception as e:  # offline, disk full, ...
            self.log.append(f"Stopped: {e}")
        finally:
            self.running = None
            self.finished_at = time.time()

    def auto_start(self):
        """On startup: if online and small essentials are missing, fetch them quietly."""
        if config.AUTO_VAULT == "off":
            return
        def go():
            time.sleep(5)
            try:
                urllib.request.urlopen("https://f-droid.org/", timeout=8).close()
            except Exception:
                return  # offline: nothing to do
            vault = _vault_module(self.root)
            have = {i["id"] for i in vault.load()["items"]}
            want = [s for s in catalog().SOFTWARE if s.get("essential") and s["id"] not in have]
            if config.AUTO_VAULT != "all":
                want = [s for s in want if s.get("mb", 0) <= 500]
            if want:
                self.start("software", ids=[s["id"] for s in want])
        threading.Thread(target=go, daemon=True, name="vault-auto").start()
