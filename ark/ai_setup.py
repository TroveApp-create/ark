"""Install Noah (the local AI) automatically: a llama.cpp `llama-server` and a small model.

Runs from the updater whenever Ark is online, so nobody has to download or configure
anything by hand. Order of attempts for the server program:
  1. an official prebuilt llama.cpp release for this system (Windows, Mac, Linux x64/arm64),
  2. building llama.cpp from source when cmake and a C++ compiler are available (e.g. a Pi),
Everything lives in data/ai/; setup.json records what was installed.
Set ARK_LLM_COMMAND to use your own llama-server instead, or ARK_AUTO_AI=off to skip.
"""
import json
import os
import platform
import re
import shlex
import shutil
import tarfile
import subprocess
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

from . import config

# Not /releases/latest: that one can be a tag without builds. The numbered builds (b1234) carry the programs.
RELEASES = "https://api.github.com/repos/ggml-org/llama.cpp/releases?per_page=15"
SOURCE_ZIP = "https://github.com/ggml-org/llama.cpp/archive/refs/tags/{tag}.zip"
MODELS = {
    # Qwen2.5 instruct: multilingual, good at answering from sources. Largest first.
    # "large" (3B, Qwen research licence: free for non-commercial use) is used when Noah is quiet;
    # "small" (1.5B, Apache 2.0) when many people are asking at once — see ai.ModelManager.
    "large": ("qwen2.5-3b-instruct-q4_k_m.gguf",
              "https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF/resolve/main/qwen2.5-3b-instruct-q4_k_m.gguf"),
    "small": ("qwen2.5-1.5b-instruct-q4_k_m.gguf",
              "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf"),
    "tiny": ("qwen2.5-0.5b-instruct-q4_k_m.gguf",
             "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf"),
}
EXE = "llama-server.exe" if os.name == "nt" else "llama-server"


def ai_dir():
    return config.DATA_DIR / "ai"


def state():
    try:
        return json.loads((ai_dir() / "setup.json").read_text())
    except (OSError, ValueError):
        return {}


def save_state(st):
    ai_dir().mkdir(parents=True, exist_ok=True)
    (ai_dir() / "setup.json").write_text(json.dumps(st, indent=1))


def model_keys():
    """Installed models, largest first (e.g. ["large", "small"]); [] if none or ARK_LLM_COMMAND is used."""
    if config.LLM_COMMAND:
        return []
    models = state().get("models") or {}
    return [k for k in MODELS if k in models and Path(models[k]).exists()]


def argv(key=None):
    """The llama-server command as a list: ARK_LLM_COMMAND if set, else the auto-installed one ([] if none).
    key picks one of the installed models ("large", "small"...); default: the largest."""
    if config.LLM_COMMAND:
        return shlex.split(config.LLM_COMMAND, posix=os.name != "nt")
    st = state()
    models = st.get("models") or {}
    server = st.get("server")
    model = models.get(key) if key else None
    if not model:
        keys = model_keys()
        model = models[keys[0]] if keys else st.get("model")
    if not server or not model or not Path(server).exists() or not Path(model).exists():
        return []
    port = (config.LLM_URL.rsplit(":", 1)[-1].split("/")[0]) or "8081"
    threads = max(1, (os.cpu_count() or 2) - (1 if (os.cpu_count() or 2) > 2 else 0))
    return [server, "-m", model, "--host", "127.0.0.1", "--port", port, "-c", "4096", "-t", str(threads), "--parallel", "1"]


def ram_gb():
    try:
        if os.name == "nt":
            import ctypes

            class MS(ctypes.Structure):
                _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong), ("total", ctypes.c_ulonglong),
                            ("avail", ctypes.c_ulonglong), ("a", ctypes.c_ulonglong), ("b", ctypes.c_ulonglong),
                            ("c", ctypes.c_ulonglong), ("d", ctypes.c_ulonglong), ("e", ctypes.c_ulonglong)]
            m = MS(); m.l = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return m.total / 1e9
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9
    except (OSError, ValueError, AttributeError, ImportError):
        return 4.0


def plan_models():
    """Which models to install, largest first. With enough memory both a large and a small one, so
    Noah can use the large one when it's quiet and the small, faster one when many people ask at once."""
    choice = config.AI_MODEL
    if choice in MODELS:
        return [choice]
    ram = ram_gb()
    if ram >= 7.0:
        return ["large", "small"]
    return ["small"] if ram >= 3.0 else ["tiny"]


def pick_model():
    return plan_models()[0]


def asset_patterns(system=None, machine=None):
    """Regexes for the llama.cpp release zip that runs on this computer, best first."""
    system = (system or platform.system()).lower()
    machine = (machine or platform.machine()).lower()
    arm = machine in ("arm64", "aarch64", "armv8l", "arm64e")
    ext = r"\.(zip|tar\.gz)$"
    if system == "windows":
        return [r"bin-win-cpu-arm64" + ext] if arm else [r"bin-win-cpu-x64" + ext, r"bin-win-avx2-x64" + ext]
    if system == "darwin":
        return [r"bin-macos-arm64" + ext] if arm else [r"bin-macos-x64" + ext]
    if system == "linux":
        if arm:
            return [r"bin-ubuntu-arm64" + ext, r"bin-linux-arm64" + ext]
        if machine in ("x86_64", "amd64"):
            return [r"bin-ubuntu-x64" + ext, r"bin-linux-x64" + ext]
    return []


def pick_asset(release, patterns):
    names = {a["name"]: a for a in release.get("assets", [])}
    for pat in patterns:
        for name in sorted(names):
            if re.search(pat, name) and not re.search(r"cuda|vulkan|sycl|hip|rocm|openvino|opencl|snapdragon|kleidi|cudart", name):
                return names[name]
    return None


def fetch(url, dest, log=print):
    """Resumable download to dest."""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    have = part.stat().st_size if part.exists() else 0
    req = urllib.request.Request(url, headers={"User-Agent": "Ark-offline-library"})
    if have:
        req.add_header("Range", f"bytes={have}-")
    with urllib.request.urlopen(req, timeout=120) as r:
        total = int(r.headers.get("Content-Length") or 0) + (have if r.status == 206 else 0)
        mode = "ab" if have and r.status == 206 else "wb"
        done, last = (have if mode == "ab" else 0), time.time()
        with open(part, mode) as f:
            while True:
                chunk = r.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
                done += len(chunk)
                if time.time() - last > 20:
                    last = time.time()
                    log(f"  {done / 1e6:.0f} / {total / 1e6:.0f} MB")
    if total and part.stat().st_size < total:
        raise RuntimeError("download incomplete (will resume next time)")
    part.replace(dest)
    return dest


def works(server):
    try:
        r = subprocess.run([str(server), "--version"], capture_output=True, timeout=60)
        return r.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def install_prebuilt(release, log=print):
    asset = pick_asset(release, asset_patterns())
    if not asset:
        return None
    dest = ai_dir() / f"llama-{release['tag_name']}"
    if not dest.exists():
        log(f"Noah: downloading {asset['name']} ({asset['size'] / 1e6:.0f} MB)")
        z = fetch(asset["browser_download_url"], ai_dir() / asset["name"], log)
        tmp = dest.with_name(dest.name + ".tmp")
        shutil.rmtree(tmp, ignore_errors=True)
        if asset["name"].endswith(".zip"):
            with zipfile.ZipFile(z) as zf:
                zf.extractall(tmp)
        else:
            with tarfile.open(z) as tf:
                tf.extractall(tmp, filter="data") if hasattr(tarfile, "data_filter") else tf.extractall(tmp)
        tmp.replace(dest)
        z.unlink(missing_ok=True)
    server = next((p for p in dest.rglob(EXE)), None)
    if not server:
        return None
    if os.name != "nt":
        for p in server.parent.iterdir():
            if p.is_file():
                p.chmod(p.stat().st_mode | 0o755)
    return server if works(server) else None


def build_from_source(release, log=print):
    if not (shutil.which("cmake") and (shutil.which("c++") or shutil.which("g++") or shutil.which("clang++"))):
        log("Noah: no prebuilt server for this system and no compiler (cmake, g++) to build one.")
        return None
    tag = release["tag_name"]
    src = ai_dir() / f"src-{tag}"
    if not src.exists():
        log(f"Noah: downloading llama.cpp {tag} source to build it here (this takes 10–30 minutes on a Pi)")
        z = fetch(SOURCE_ZIP.format(tag=tag), ai_dir() / f"llama.cpp-{tag}.zip", log)
        with zipfile.ZipFile(z) as zf:
            zf.extractall(ai_dir() / f"src-{tag}.tmp")
        inner = next((ai_dir() / f"src-{tag}.tmp").iterdir())
        inner.replace(src)
        shutil.rmtree(ai_dir() / f"src-{tag}.tmp", ignore_errors=True)
        z.unlink(missing_ok=True)
    build = src / "build"
    jobs = str(os.cpu_count() or 2)
    subprocess.run(["cmake", "-S", str(src), "-B", str(build), "-DCMAKE_BUILD_TYPE=Release", "-DLLAMA_CURL=OFF",
                    "-DBUILD_SHARED_LIBS=OFF"], check=True, capture_output=True)
    subprocess.run(["cmake", "--build", str(build), "--config", "Release", "-j", jobs, "--target", "llama-server"],
                   check=True, capture_output=True)
    server = next((p for p in build.rglob(EXE)), None)
    return server if server and works(server) else None


def ensure(log=print):
    """Make sure a model and a working llama-server are installed. Returns True when Noah is ready."""
    if config.AUTO_AI == "off" or config.LLM_COMMAND:
        return bool(config.LLM_COMMAND)
    st = state()
    # 1. the models (smallest first, so Noah can start answering sooner)
    plan = plan_models()
    models = {}
    for key in reversed(plan):
        fname, url = MODELS[key]
        model = ai_dir() / fname
        if not model.exists():
            log(f"Noah: downloading the {key} AI model ({fname})")
            fetch(url, model, log)
        models[key] = str(model)
        st["models"] = dict(models)
        save_state(st)
    st["model"] = models[plan[0]]
    for key, (fname, _) in MODELS.items():  # free the space of models no longer used here
        if key not in plan and (ai_dir() / fname).exists():
            (ai_dir() / fname).unlink()
    # 2. the server program (re-checked once a week for newer llama.cpp releases)
    server_ok = st.get("server") and Path(st["server"]).exists() and works(st["server"])
    if not server_ok or time.time() - st.get("checked", 0) > 7 * 86400:
        try:
            req = urllib.request.Request(RELEASES, headers={"User-Agent": "Ark-offline-library", "Accept": "application/vnd.github+json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                releases = json.load(r)
            releases = releases if isinstance(releases, list) else [releases]
            # newest release that actually has a build for this computer (else the newest, to build from source)
            release = next((rl for rl in releases if pick_asset(rl, asset_patterns())), releases[0] if releases else None)
        except (OSError, ValueError) as e:
            if not server_ok:
                raise RuntimeError(f"can't reach the llama.cpp releases: {e}")
            release = None
        if release and (not server_ok or release.get("tag_name") != st.get("version")):
            server = install_prebuilt(release, log) or build_from_source(release, log)
            if server:
                st.update(server=str(server), version=release["tag_name"])
                server_ok = True
                log(f"Noah: llama.cpp {release['tag_name']} installed")
            elif not server_ok:
                save_state(st)
                raise RuntimeError("no way to install llama-server on this system")
        st["checked"] = time.time()
    save_state(st)
    return bool(server_ok)


if __name__ == "__main__":
    ok = ensure()
    print("Noah is ready:", " ".join(argv()) if ok else "not installed")
    sys.exit(0 if ok else 1)
