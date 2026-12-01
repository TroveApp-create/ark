# PyInstaller recipe for the Ark desktop app.   pyinstaller desktop/ark.spec
# Windows: one portable Ark.exe.  Mac: Ark.app (packed into a .dmg by the workflow).
import sys
from pathlib import Path

ROOT = Path(SPECPATH).parent
datas = [(str(ROOT / d), d) for d in ("content", "web", "scripts", "systemd")] + [(str(ROOT / "os" / "VERSION"), "os")]
binaries, hidden = [], ["libzim", "uuid", "datetime", "enum", "pathlib", "traceback", "typing", "inspect", "io", "warnings"]
# Wikipedia/library support: libzim is one compiled module plus its native library in a libzim/ folder
import importlib.util
spec = importlib.util.find_spec("libzim")
if spec and spec.origin:
    site = Path(spec.origin).parent
    binaries.append((spec.origin, "."))
    for lib in (site / "libzim").glob("*"):
        if lib.suffix in (".so", ".dylib", ".dll") or ".so." in lib.name:
            binaries.append((str(lib), "libzim"))
    for extra in ("libzim.libs", ".dylibs"):          # delocate/auditwheel folders, if any
        for lib in (site / extra).glob("*"):
            binaries.append((str(lib), extra))
# helper scripts are imported at runtime (downloads, maps, drugs...) — bundle them and their imports
hidden += ["vault", "catalog_vault", "download_content", "drugs", "photos", "maps", "translate",
           "xml.etree.ElementTree", "lzma", "tarfile", "zipfile", "sqlite3", "fnmatch", "zlib", "webbrowser",
           "dictionary"]
# Ark updates itself inside the desktop app (newer code is downloaded to ~/Ark/data/app), so bundle the
# standard-library modules newer versions are likely to use even if this version doesn't.
hidden += ["ctypes", "unicodedata", "platform", "secrets", "shlex", "gzip", "bz2", "csv", "hashlib", "hmac", "random",
           "statistics", "difflib", "textwrap", "string", "heapq", "bisect", "decimal", "fractions", "queue",
           "concurrent.futures", "html", "html.parser", "xml.dom.minidom", "email", "email.utils", "base64",
           "binascii", "struct", "copy", "itertools", "functools", "collections", "contextlib", "dataclasses",
           "argparse", "glob", "getpass", "locale", "mimetypes", "selectors", "signal", "socketserver", "ssl",
           "http.client", "http.server", "urllib.parse", "urllib.request", "math", "operator", "weakref", "pprint"]

a = Analysis([str(ROOT / "desktop" / "ark_app.py")], pathex=[str(ROOT), str(ROOT / "scripts")],
             datas=datas, binaries=binaries, hiddenimports=hidden, excludes=["tkinter", "argostranslate", "torch"])
pyz = PYZ(a.pure)

if sys.platform == "darwin":
    exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="Ark", console=False)
    coll = COLLECT(exe, a.binaries, a.datas, name="Ark")
    app = BUNDLE(coll, name="Ark.app", bundle_identifier="org.ark.offline-library",
                 info_plist={"CFBundleShortVersionString": (ROOT / "os" / "VERSION").read_text().strip(),
                             "NSHighResolutionCapable": True})
else:
    # console window stays open while Ark runs: close it (or press Quit in Ark) to stop
    exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name="Ark", console=True, upx=False)
