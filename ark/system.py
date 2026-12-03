"""Ark OS system panel: status for the on-screen top bar, and power/hotspot
controls that only work from the Pi's own screen (localhost)."""
import shutil
import subprocess
import time
from pathlib import Path

from . import config


def version():
    for p in (Path("/etc/ark-release"),):
        if p.exists():
            for line in p.read_text().splitlines():
                if line.startswith("VERSION="):
                    return line.split("=", 1)[1].strip('"')
    v = config.ROOT / "os" / "VERSION"
    return v.read_text().strip() if v.exists() else "dev"


def _run(*cmd, timeout=5):
    try:
        r = subprocess.run(list(cmd), capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def status():
    du = shutil.disk_usage(config.DATA_DIR if config.DATA_DIR.exists() else config.ROOT)
    temp = None
    t = Path("/sys/class/thermal/thermal_zone0/temp")
    if t.exists():
        try:
            temp = round(int(t.read_text()) / 1000)
        except ValueError:
            pass
    uptime = None
    try:
        uptime = int(float(Path("/proc/uptime").read_text().split()[0]))
    except (OSError, ValueError):
        pass
    ssid = _run("nmcli", "-g", "802-11-wireless.ssid", "con", "show", "ark-hotspot")
    secured = bool(_run("nmcli", "-g", "802-11-wireless-security.key-mgmt", "con", "show", "ark-hotspot")) if ssid else None
    stations = _run("iw", "dev", "wlan0", "station", "dump")
    clients = stations.count("Station ") if stations else 0
    return dict(name="Ark OS", version=version(), os_mode=config.OS_MODE, time=time.time(),
                disk_total=du.total, disk_free=du.free, temp_c=temp, uptime_s=uptime,
                hotspot=ssid or None, hotspot_password=secured, clients=clients)


def addresses(port, this_ip=None):
    """Web addresses other devices can use to open Ark, best first (ark.local, then IP addresses)."""
    import socket
    suffix = "" if port in (80, None) else f":{port}"
    out = []
    if socket.gethostname().split(".")[0].lower() == "ark":
        out.append(f"http://ark.local{suffix}")
    ips = [this_ip] if this_ip and not this_ip.startswith("127.") else []
    ips += (_run("hostname", "-I") or "").split()
    if not ips:
        try:
            ips += [a[4][0] for a in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)]
        except OSError:
            pass
    for ip in ips:
        if ":" not in ip and not ip.startswith("127.") and f"http://{ip}{suffix}" not in out:
            out.append(f"http://{ip}{suffix}")
    return out


def power(action):
    cmd = {"reboot": ["sudo", "-n", "/usr/bin/systemctl", "reboot"],
           "shutdown": ["sudo", "-n", "/usr/bin/systemctl", "poweroff"]}.get(action)
    if not cmd:
        return False
    subprocess.Popen(cmd)
    return True


def set_hotspot(ssid, password):
    if not ssid or len(ssid) > 32 or (password and not 8 <= len(password) <= 63):
        return "Name must be 1–32 characters; password empty (open) or 8–63 characters."
    args = ["sudo", "-n", "/usr/bin/nmcli", "con", "modify", "ark-hotspot", "802-11-wireless.ssid", ssid]
    if password:
        args += ["wifi-sec.key-mgmt", "wpa-psk", "wifi-sec.psk", password]
    else:
        args += ["wifi-sec.key-mgmt", ""]
    if subprocess.run(args, capture_output=True).returncode:
        return "Could not change the hotspot (is this Ark OS?)."
    subprocess.run(["sudo", "-n", "/usr/bin/nmcli", "con", "up", "ark-hotspot"], capture_output=True)
    return ""
