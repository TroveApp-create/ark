"""Ark desktop app (Windows .exe / Mac .app): starts Ark and opens it in the browser.

Built with PyInstaller (see .github/workflows/build-desktop.yml). Everything Ark
needs is inside the app; downloads (library, maps, vault, translations) go to an
"Ark" folder in your home folder so they survive app updates.
"""
import os
import socket
import sys
import time
from pathlib import Path


def free_port(preferred=8000):
    for port in [preferred] + list(range(8001, 8100)):
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    return 0


def main():
    home_data = Path.home() / "Ark" / "data"
    home_data.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("ARK_DATA_DIR", str(home_data))
    os.environ.setdefault("ARK_DESKTOP", "1")
    if os.environ.get("ARK_RESTART_DELAY"):  # restarted after an update: let the old copy free the port
        time.sleep(float(os.environ.pop("ARK_RESTART_DELAY")))
    if getattr(sys, "frozen", False):
        base = Path(sys._MEIPASS)
        updated = home_data / "app"
        if not os.environ.get("ARK_NO_APP_UPDATE") and (updated / "ark" / "server.py").exists() and (updated / ".ark_version").exists():
            # Ark keeps itself up to date: the updater downloads the newest version to ~/Ark/data/app.
            sys.path.insert(0, str(updated))
            sys.path.insert(1, str(updated / "scripts"))
            os.environ["ARK_ROOT"] = str(updated)  # must be set before ark.config is imported
            try:
                for name in [m for m in sys.modules if m == "ark" or m.startswith("ark.")]:
                    del sys.modules[name]
                import ark.server  # noqa: F401  (fails fast if the new code needs something this app lacks)
                base = updated
            except Exception as e:  # use the version built into the app instead
                print(f"Updated Ark could not start ({e}); using the built-in version.")
                os.environ.pop("ARK_ROOT", None)
                sys.path.remove(str(updated))
                sys.path.remove(str(updated / "scripts"))
                for name in [m for m in sys.modules if m == "ark" or m.startswith("ark.")]:
                    del sys.modules[name]
        # guides, web pages and scripts live next to the code
        os.environ.setdefault("ARK_CONTENT_DIR", str(base / "content"))
        os.environ.setdefault("ARK_WEB_DIR", str(base / "web"))
    port = int(os.environ.get("ARK_PORT") or free_port())
    sys.argv = [sys.argv[0], "--host", os.environ.get("ARK_HOST", "127.0.0.1"), "--port", str(port)]
    if not os.environ.get("ARK_NO_BROWSER"):
        sys.argv.append("--open")
    from ark.server import main as serve
    serve()


if __name__ == "__main__":
    main()
