"""Ark desktop app (Windows .exe / Mac .app): starts Ark and opens it in the browser.

Built with PyInstaller (see .github/workflows/build-desktop.yml). Everything Ark
needs is inside the app; downloads (library, maps, vault, translations) go to an
"Ark" folder in your home folder so they survive app updates.
"""
import os
import socket
import sys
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
    if getattr(sys, "frozen", False):
        # inside the bundle: guides, web pages and scripts live next to the code
        os.environ.setdefault("ARK_CONTENT_DIR", str(Path(sys._MEIPASS) / "content"))
        os.environ.setdefault("ARK_WEB_DIR", str(Path(sys._MEIPASS) / "web"))
    port = int(os.environ.get("ARK_PORT") or free_port())
    sys.argv = [sys.argv[0], "--host", os.environ.get("ARK_HOST", "127.0.0.1"), "--port", str(port)]
    if not os.environ.get("ARK_NO_BROWSER"):
        sys.argv.append("--open")
    from ark.server import main as serve
    serve()


if __name__ == "__main__":
    main()
