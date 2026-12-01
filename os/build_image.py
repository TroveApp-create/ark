#!/usr/bin/env python3
"""Build an Ark OS image for Raspberry Pi (Pi 4, Pi 5, Pi 400, Zero 2 W).

Takes the official Raspberry Pi OS image and adds Ark to its boot partition.
On first boot the Pi installs Ark from the card (no internet needed), starts
the "Ark Library" Wi-Fi hotspot, and shows Ark full-screen on any attached
screen. Needs only Python 3, mtools and xz — no root, no mounting.

    python3 os/build_image.py                          # downloads Raspberry Pi OS (desktop)
    python3 os/build_image.py --base raspios.img.xz    # or use an image you already have
    python3 os/build_image.py --lite                   # no screen: hotspot only, smaller
Options: --ssid "Ark Library" --wifi-password secret --password ark --library auto

Write the result to an SD card with Raspberry Pi Imager ("Use custom") or
balenaEtcher/Rufus. Don't use Imager's own customisation settings with it.
"""
import argparse
import hashlib
import lzma
import os
import re
import shlex
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = (ROOT / "os" / "VERSION").read_text().strip()
BUILD = ROOT / "os" / "build"
BASE_URLS = {"desktop": "https://downloads.raspberrypi.com/raspios_arm64_latest",
             "lite": "https://downloads.raspberrypi.com/raspios_lite_arm64_latest"}
RUN_ARGS = ("systemd.run=/boot/firmware/ark/firstboot.sh systemd.run_success_action=reboot "
            "systemd.unit=kernel-command-line.target")


def fat_offset(img):
    """Byte offset of the FAT boot partition, read from the MBR."""
    with open(img, "rb") as f:
        mbr = f.read(512)
    if mbr[510:512] != b"\x55\xaa":
        sys.exit("Not a disk image (no MBR signature)")
    for i in range(4):
        entry = mbr[446 + 16 * i: 462 + 16 * i]
        ptype, start = entry[4], struct.unpack("<I", entry[8:12])[0]
        if ptype in (0x0B, 0x0C, 0x0E):
            return start * 512
    sys.exit("No FAT boot partition found")


class Fat:
    """Read/write files in the boot partition with mtools (no mounting)."""
    def __init__(self, img):
        self.target = f"{img}@@{fat_offset(img)}"
        self.env = dict(os.environ, MTOOLS_SKIP_CHECK="1")

    def _m(self, *args, check=True):
        return subprocess.run(list(args), env=self.env, capture_output=True, check=check)

    def read(self, path):
        r = self._m("mtype", "-i", self.target, f"::/{path}", check=False)
        return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None

    def write(self, path, text):
        with tempfile.NamedTemporaryFile("w", delete=False, newline="\n") as t:
            t.write(text)
        try:
            self._m("mcopy", "-o", "-i", self.target, t.name, f"::/{path}")
        finally:
            os.unlink(t.name)

    def put(self, local, path):
        self._m("mcopy", "-o", "-s", "-i", self.target, str(local), f"::/{path}")

    def mkdir(self, path):
        self._m("mmd", "-i", self.target, f"::/{path}", check=False)


def password_hash(pw):
    try:
        return subprocess.run(["openssl", "passwd", "-6", pw], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        sys.exit("openssl is needed to hash the password")


def bundle(out):
    """Ark's code (with git history, so it can update itself), without downloaded data."""
    try:
        files = [f for f in subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT,
                                           capture_output=True, text=True, check=True).stdout.split("\0") if f]
    except (OSError, subprocess.CalledProcessError):
        files = [str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file()
                 and p.relative_to(ROOT).parts[0] not in ("data", "venv", "wheels", "os", ".git")]
    with tarfile.open(out, "w:gz") as t:
        for f in files:
            if not f.startswith(("os/build/",)):
                t.add(ROOT / f, f)
        if (ROOT / ".git").is_dir():
            t.add(ROOT / ".git", ".git")
    return out


def aarch64_wheels(dest):
    dest.mkdir(parents=True, exist_ok=True)
    have = list((ROOT / "wheels").glob("libzim-*aarch64*.whl")) if (ROOT / "wheels").exists() else []
    if have:
        shutil.copy(sorted(have)[-1], dest)
    else:
        subprocess.run([sys.executable, "-m", "pip", "download", "libzim", "--only-binary=:all:",
                        "--platform", "manylinux_2_28_aarch64", "--python-version", "3.11", "-d", str(dest), "-q"],
                       check=True)
    return list(dest.glob("*.whl"))


def decompress(src, dst):
    if str(src).endswith(".xz"):
        if shutil.which("xz"):
            with open(dst, "wb") as out:
                subprocess.run(["xz", "-dc", "-T0", str(src)], stdout=out, check=True)
        else:
            with lzma.open(src) as i, open(dst, "wb") as o:
                shutil.copyfileobj(i, o, 1 << 20)
    else:
        shutil.copy(src, dst)


def compress(img, out):
    if shutil.which("xz"):
        with open(out, "wb") as o:
            subprocess.run(["xz", "-c", "-T0", "-6", str(img)], stdout=o, check=True)
    else:
        with open(img, "rb") as i, lzma.open(out, "wb", preset=6) as o:
            shutil.copyfileobj(i, o, 1 << 20)


def add_first_boot(fat, cloud_init):
    """Make the Pi run ark/firstboot.sh once on first start."""
    if cloud_init:  # newer images: cloud-init reads user-data on the boot partition
        ud = fat.read("user-data") or "#cloud-config\n"
        if "ark/firstboot.sh" not in ud:
            item = "  - [bash, /boot/firmware/ark/firstboot.sh]\n"
            ud = re.sub(r"(?m)^runcmd:\s*\n", lambda m: m.group(0) + item, ud, count=1) if re.search(r"(?m)^runcmd:", ud) \
                else ud.rstrip("\n") + "\nruncmd:\n" + item
            if not re.search(r"(?m)^power_state:", ud):
                ud += "power_state:\n  mode: reboot\n  condition: true\n"
            fat.write("user-data", ud)
    else:  # Bookworm: same mechanism Raspberry Pi Imager uses for firstrun.sh
        cmd = (fat.read("cmdline.txt") or "").strip()
        if "ark/firstboot.sh" not in cmd:
            fat.write("cmdline.txt", f"{cmd} {RUN_ARGS}\n")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--base", help="Raspberry Pi OS .img or .img.xz (downloaded if omitted)")
    p.add_argument("--lite", action="store_true", help="no desktop/screen support (hotspot only)")
    p.add_argument("--user", default="ark")
    p.add_argument("--password", default="ark", help="login password for the 'ark' user (change it later)")
    p.add_argument("--ssid", default="Ark Library")
    p.add_argument("--wifi-password", default="", help="leave empty for an open network")
    p.add_argument("--languages", default="all", help='guides to machine-translate, e.g. "es,fr", "all" or ""')
    p.add_argument("--country", default="US", help="Wi-Fi country code (2 letters), required for the hotspot")
    p.add_argument("--library", default="auto", choices=["auto", "essential", "standard", "full", "off"],
                   help="library set to download automatically whenever it has internet "
                        "(auto: sized to the data drive — full on a 500 GB+ drive)")
    p.add_argument("--github-token", default=os.environ.get("ARK_GITHUB_TOKEN", ""),
                   help="read-only token, only needed while the repo is private")
    p.add_argument("--out", help="output .img.xz")
    p.add_argument("--no-compress", action="store_true")
    a = p.parse_args()
    if a.wifi_password and len(a.wifi_password) < 8:
        sys.exit("Wi-Fi passwords must be at least 8 characters")
    for tool in ("mcopy", "mtype", "mmd"):
        if not shutil.which(tool):
            sys.exit("mtools is needed:  sudo apt install mtools   (Mac: brew install mtools)")

    BUILD.mkdir(parents=True, exist_ok=True)
    flavor = "lite" if a.lite else "desktop"
    base = Path(a.base) if a.base else BUILD / f"raspios-{flavor}.img.xz"
    if not base.exists():
        sys.path.insert(0, str(ROOT / "scripts"))
        from vault import download
        print(f"Downloading Raspberry Pi OS ({flavor})…")
        download(BASE_URLS[flavor], base)
    img = BUILD / f"ark-os-{VERSION}{'-lite' if a.lite else ''}.img"
    print(f"Unpacking {base.name}…")
    decompress(base, img)

    fat = Fat(img)
    cloud_init = fat.read("user-data") is not None
    print(f"Boot partition found ({'cloud-init' if cloud_init else 'firstrun'} style image)")
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp) / "ark"
        stage.mkdir()
        bundle(stage / "ark-bundle.tar.gz")
        wheels = aarch64_wheels(stage / "wheels")
        shutil.copy(ROOT / "os" / "firstboot.sh", stage / "firstboot.sh")
        conf = {
            "ARK_VERSION": VERSION, "ARK_USER": a.user, "ARK_PASSWORD_HASH": password_hash(a.password),
            "ARK_SSID": a.ssid, "ARK_WIFI_PASSWORD": a.wifi_password, "ARK_LIBRARY": a.library,
            "ARK_KIOSK": "0" if a.lite else "1", "ARK_GITHUB_TOKEN": a.github_token,
            "ARK_COUNTRY": a.country.upper()[:2], "ARK_LANGUAGES": a.languages,
        }
        (stage / "ark-os.conf").write_text("".join(f"{k}={shlex.quote(v)}\n" for k, v in conf.items()))
        (stage / "README.txt").write_text(
            f"Ark OS {VERSION}\nThis folder installs Ark the first time the Pi starts.\n"
            f"Log: firstboot.log   Done marker: firstboot.done\n")
        fat.mkdir("ark")
        for f in stage.iterdir():
            fat.put(f, f"ark/{f.name}")
        size = sum(f.stat().st_size for f in stage.rglob("*") if f.is_file())
        print(f"Added Ark {VERSION} ({size / 1e6:.1f} MB, {len(wheels)} wheel)")
    fat.write("userconf.txt", f"{a.user}:{password_hash(a.password)}\n")  # skips the setup wizard
    add_first_boot(fat, cloud_init)

    if a.no_compress:
        out = img
    else:
        out = Path(a.out) if a.out else img.with_suffix(".img.xz")
        print(f"Compressing → {out.name} (takes a few minutes)…")
        compress(img, out)
        img.unlink()
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    out.with_name(out.name + ".sha256").write_text(f"{digest}  {out.name}\n")
    print(f"\nDone: {out}  ({out.stat().st_size / 1e9:.2f} GB)\nSHA-256 {digest}")
    print("Write it to an SD card (16 GB+, 128 GB+ for the library) with Raspberry Pi Imager → 'Use custom'.")
    print(f"First boot takes a few minutes and reboots once. Login: {a.user} / {a.password}  ·  "
          f"Wi-Fi: '{a.ssid}'" + (" (open)" if not a.wifi_password else ""))


if __name__ == "__main__":
    main()
