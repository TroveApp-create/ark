"""Keep Ark current whenever there's internet.

Every few hours (and shortly after start) it:
  1. updates Ark's own code from GitHub, then restarts itself,
  2. fetches missing Software Vault essentials,
  3. downloads/refreshes the library profile (newer monthly builds replace old ones),
  4. refreshes the Drug Reference once a month.
All of it runs through Jobs, so the web page shows progress and only one
download runs at a time. With no network, it quietly waits.
"""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import zipfile
from datetime import datetime
from pathlib import Path

from . import ai_setup, config

RESTART_EXIT_CODE = 3   # start scripts and systemd start Ark again on this code
SKIP_ON_UPDATE = {"data", "venv", "wheels", ".git", ".ark_version", "llama.cpp"}


def online(timeout=8):
    try:
        urllib.request.urlopen("https://api.github.com", timeout=timeout).close()
        return True
    except Exception:
        return False


def _git(root, *args, check=True):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")  # never hang asking for a password
    auth = []
    if config.GITHUB_TOKEN and args and args[0] == "fetch":
        import base64
        b64 = base64.b64encode(f"x-access-token:{config.GITHUB_TOKEN}".encode()).decode()
        auth = ["-c", f"http.https://github.com/.extraheader=AUTHORIZATION: basic {b64}"]
    r = subprocess.run(["git", *auth, *args], cwd=root, capture_output=True, text=True, env=env, timeout=600)
    if check and r.returncode:
        raise RuntimeError((r.stderr or r.stdout).strip().splitlines()[-1] if (r.stderr or r.stdout) else "git failed")
    return r.stdout.strip()


def current_version(root):
    root = Path(root)
    if (root / ".git").exists() and shutil.which("git"):
        try:
            return _git(root, "rev-parse", "--short", "HEAD")
        except Exception:
            pass
    v = root / ".ark_version"
    return v.read_text().strip()[:7] if v.exists() else "unknown"


def _api(url, token):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "ark-updater"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120)


def update_code(root, repo, token="", branch="main"):
    """Bring the code up to date. Returns True if anything changed."""
    root = Path(root)
    if (root / ".git").exists() and shutil.which("git"):
        _git(root, "fetch", "--quiet", "origin", branch)
        here, there = _git(root, "rev-parse", "HEAD"), _git(root, "rev-parse", f"origin/{branch}")
        if here == there:
            print("Ark is up to date.")
            return False
        if subprocess.run(["git", "merge-base", "--is-ancestor", "HEAD", f"origin/{branch}"], cwd=root).returncode:
            print("Local copy has its own changes; not updating automatically.")
            return False
        if _git(root, "status", "--porcelain", "--untracked-files=no"):
            print("Local files were edited; not updating automatically.")
            return False
        _git(root, "merge", "--ff-only", "--quiet", f"origin/{branch}")
        print(f"Updated Ark {here[:7]} → {there[:7]}")
        return True
    # Installed from a zip: compare with the latest commit and replace the files.
    sha = json.load(_api(f"https://api.github.com/repos/{repo}/commits/{branch}", token))["sha"]
    vfile = root / ".ark_version"
    if vfile.exists() and vfile.read_text().strip() == sha:
        print("Ark is up to date.")
        return False
    data = _api(f"https://api.github.com/repos/{repo}/zipball/{branch}", token).read()
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(io.BytesIO(data)) as z:
        z.extractall(tmp)
        top = next(Path(tmp).iterdir())
        for src in top.rglob("*"):
            rel = src.relative_to(top)
            if rel.parts[0] in SKIP_ON_UPDATE or src.is_dir():
                continue
            dest = root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
    vfile.write_text(sha)
    print(f"Updated Ark to {sha[:7]}")
    return True


def update_desktop_copy(app_dir, repo, token="", branch="main"):
    """Desktop app: keep the newest Ark in app_dir, swapped in whole so a broken download never mixes versions."""
    app_dir = Path(app_dir)
    sha = json.load(_api(f"https://api.github.com/repos/{repo}/commits/{branch}", token))["sha"]
    have = (app_dir / ".ark_version").read_text().strip() if (app_dir / ".ark_version").exists() else ""
    if have == sha:
        print("Ark is up to date.")
        return False
    nxt, old = app_dir.with_name(app_dir.name + ".next"), app_dir.with_name(app_dir.name + ".old")
    shutil.rmtree(nxt, ignore_errors=True)
    nxt.mkdir(parents=True)
    update_code(nxt, repo, token, branch)
    shutil.rmtree(old, ignore_errors=True)
    if app_dir.exists():
        app_dir.replace(old)
    nxt.replace(app_dir)
    shutil.rmtree(old, ignore_errors=True)
    print("The new version starts when Ark restarts (in a moment, once nothing is downloading).")
    return True


def library_profile(setting=None, path=None):
    """Resolve ARK_AUTO_LIBRARY; "auto" sizes the library to the drive it lives on."""
    setting = setting or config.AUTO_LIBRARY
    if setting != "auto":
        return setting
    path = Path(path or config.ZIM_DIR)
    while not path.exists() and path != path.parent:
        path = path.parent
    total = shutil.disk_usage(path).total
    # full ≈ 245 GB + other languages' Wikipedias + maps + vault; standard ≈ 113 GB
    return "full" if total >= 450e9 else "standard" if total >= 200e9 else "essential"


class Updater:
    def __init__(self, app):
        self.app = app
        self.state = dict(enabled=config.AUTO_UPDATE != "off", last_check=None, last_result="not run yet",
                          next_check=None, version=current_version(config.ROOT), restart_pending=False)
        self._wake = threading.Event()

    def status(self):
        return dict(self.state, library_profile=library_profile(), every_hours=config.UPDATE_HOURS)

    def start(self):
        if self.state["enabled"]:
            threading.Thread(target=self._loop, daemon=True, name="updater").start()

    def run_now(self):
        self._wake.set()

    def _loop(self):
        time.sleep(20)  # let the server settle first
        while True:
            self.cycle()
            self.state["next_check"] = time.time() + config.UPDATE_HOURS * 3600
            self._wake.wait(config.UPDATE_HOURS * 3600)
            self._wake.clear()

    def cycle(self):
        self.state["last_check"] = time.time()
        if not online():
            self.state["last_result"] = "No internet — will try again later."
            return
        jobs = self.app.jobs
        while jobs.running:  # let a download someone started finish first
            time.sleep(10)
        jobs.start_fn("update", self._work)
        while jobs.running:
            time.sleep(5)
        if self.state["restart_pending"]:
            self.restart_when_idle()

    def _work(self):
        """Runs inside Jobs (its output goes to the progress panel)."""
        problems = []
        print(f"== Checking for Ark updates ({datetime.now():%Y-%m-%d %H:%M})")
        try:
            if getattr(sys, "frozen", False):
                # desktop app: keep the newest Ark in data/app; the app starts from it next time
                if update_desktop_copy(config.DATA_DIR / "app", config.REPO, config.GITHUB_TOKEN):
                    self.state["restart_pending"] = True
            elif update_code(config.ROOT, config.REPO, config.GITHUB_TOKEN):
                self.state["restart_pending"] = True
        except Exception as e:
            problems.append("code")
            print(f"Could not update Ark's code: {e}")
            if "404" in str(e) or "401" in str(e):
                print("  (Check ARK_REPO, or set ARK_GITHUB_TOKEN if you use a private fork.)")
        if config.AUTO_AI != "off" and not config.LLM_COMMAND:
            print("== Noah (the AI helper)")
            try:
                ai_setup.ensure(log=print)
            except Exception as e:
                problems.append("noah")
                print(f"Noah: {e}")
        print("== Software Vault essentials")
        try:
            self.app.jobs.fetch_missing_essentials()
        except Exception as e:
            problems.append("vault")
            print(f"Vault: {e}")
        if config.AUTO_BOOKS != "off":
            print("== Books shelf and field manuals")
            try:
                self.app.jobs.fetch_books_and_manuals()
            except Exception as e:
                problems.append("books")
                print(f"Books: {e}")
        profile = library_profile()
        if profile != "off":
            print(f"== Library ({profile} profile" + (", sized to this drive)" if config.AUTO_LIBRARY == "auto" else ")"))
            try:
                sys.path.insert(0, str(config.ROOT / "scripts"))
                import download_content
                download_content.ZIM_DIR = config.ZIM_DIR
                download_content.MODEL_DIR = config.DATA_DIR / "models"
                if download_content.sync(profile, library=self.app.library):
                    problems.append("library")
            except Exception as e:
                problems.append("library")
                print(f"Library: {e}")
        langs = [l for l in config.LANGUAGES.replace(" ", "").split(",") if l]
        if langs:
            print(f"== Languages: {', '.join(langs)}")
            try:
                if self._ensure_argos():
                    sys.path.insert(0, str(config.ROOT / "scripts"))
                    import translate
                    translate.OUT = config.DATA_DIR / "translations"
                    translate.run(translate.ALL if langs == ["all"] else langs)
                else:
                    problems.append("translations")
            except Exception as e:
                problems.append("translations")
                print(f"Translations: {e}")
            if profile != "off":
                try:
                    import download_content
                    names = ["es", "fr", "pt", "de", "zh", "ar", "hi", "ru", "vi"] if langs == ["all"] else langs
                    kind = "mini" if profile == "essential" else "nopic"
                    download_content.sync(None, extra=[f"wikipedia_{l}_all_{kind}" for l in names], library=self.app.library)
                except Exception as e:
                    print(f"Wikipedia in other languages: {e}")
        if config.MAPS:
            print("== Maps")
            try:
                sys.path.insert(0, str(config.ROOT / "scripts"))
                import maps as maps_script
                maps_script.OUT, maps_script.TOOLS = config.DATA_DIR / "maps", config.DATA_DIR / "tools"
                if maps_script.sync(config.MAPS):
                    problems.append("maps")
            except Exception as e:
                problems.append("maps")
                print(f"Maps: {e}")
        print("== Photos for the guides")
        try:
            sys.path.insert(0, str(config.ROOT / "scripts"))
            import photos
            photos.OUT = config.DATA_DIR / "media" / "photos"
            if photos.main():
                problems.append("photos")
        except Exception as e:
            problems.append("photos")
            print(f"Photos: {e}")
        drugs = config.DATA_DIR / "drugs.sqlite"
        if config.AUTO_DRUGS != "off" and (not drugs.exists() or time.time() - drugs.stat().st_mtime > 30 * 86400):
            print("== Drug Reference (monthly refresh)")
            try:
                sys.path.insert(0, str(config.ROOT / "scripts"))
                import drugs as drugs_script
                drugs_script.DATA, drugs_script.RAW, drugs_script.OUT = config.DATA_DIR, config.DATA_DIR / "drugs-raw", drugs
                drugs_script.update(type("A", (), dict(all_labels=False, clean=True))())
            except (Exception, SystemExit) as e:
                problems.append("drugs")
                print(f"Drug Reference: {e}")
        dic = config.DATA_DIR / "dictionary.sqlite"
        if config.AUTO_DICTIONARY != "off" and (not dic.exists() or time.time() - dic.stat().st_mtime > 90 * 86400):
            print("== Dictionary (Wiktionary, every 90 days)")
            try:
                sys.path.insert(0, str(config.ROOT / "scripts"))
                import dictionary as dict_script
                dict_script.DATA, dict_script.RAW, dict_script.OUT = config.DATA_DIR, config.DATA_DIR / "dictionary-raw", dic
                dict_script.update(type("A", (), dict(clean=True))())
            except (Exception, SystemExit) as e:
                problems.append("dictionary")
                print(f"Dictionary: {e}")
        self.state["last_result"] = ("Everything is up to date." if not problems
                                     else "Finished with problems: " + ", ".join(problems) + " (see log)")
        if self.state["restart_pending"]:
            print("Restarting Ark to use the new version…")

    def _ensure_argos(self):
        """Argos Translate (offline translation). Installed into data/pylib on first use."""
        pylib = config.DATA_DIR / "pylib"
        if str(pylib) not in sys.path:
            sys.path.insert(0, str(pylib))
        try:
            import argostranslate  # noqa: F401
            return True
        except ImportError:
            pass
        print("Installing Argos Translate for offline translation (one time, ~1 GB)…")
        r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--target", str(pylib), "argostranslate"],
                           capture_output=True, text=True)
        if r.returncode:
            print("  could not install it: " + (r.stderr.strip().splitlines() or ["pip unavailable"])[-1])
            return False
        import importlib
        importlib.invalidate_caches()
        return True

    def restart_when_idle(self):
        """Exit with RESTART_EXIT_CODE once nothing is running; the launcher starts Ark again."""
        def go():
            while self.app.jobs.running or self.app.model.active:
                time.sleep(5)
            if getattr(sys, "frozen", False):  # desktop app: start the new version, then leave
                self.app.model.stop()
                env = dict(os.environ, ARK_RESTART_DELAY="2", ARK_NO_BROWSER="1", ARK_PORT=str(config.PORT_IN_USE or ""))
                env.pop("ARK_ROOT", None); env.pop("ARK_CONTENT_DIR", None); env.pop("ARK_WEB_DIR", None)
                subprocess.Popen([sys.executable], env=env, close_fds=True)
                os._exit(0)
            os._exit(RESTART_EXIT_CODE)
        threading.Thread(target=go, daemon=True).start()
