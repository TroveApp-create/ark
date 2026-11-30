#!/usr/bin/env python3
"""Start Ark automatically when this computer starts (Windows, Mac, Linux).

    python3 scripts/autostart.py install     (Windows: py scripts\\autostart.py install)
    python3 scripts/autostart.py remove

Ark then runs quietly in the background: open http://localhost:8000 any time.
It keeps itself updated whenever there's internet. (On the Raspberry Pi the
installer already does this with systemd.)
"""
import os
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "ark-offline-library"


def windows(install):
    startup = Path(os.environ["APPDATA"]) / "Microsoft/Windows/Start Menu/Programs/Startup"
    vbs = startup / f"{NAME}.vbs"
    if not install:
        vbs.unlink(missing_ok=True)
        return f"Removed {vbs}"
    bat = ROOT / "start.bat"
    # run start.bat hidden, without opening a browser window at every login
    vbs.write_text(
        'Set sh = CreateObject("WScript.Shell")\r\n'
        'sh.Environment("PROCESS")("ARK_NO_BROWSER") = "1"\r\n'
        f'sh.Run """{bat}""", 0, False\r\n', encoding="utf-8")
    return f"Ark will start hidden at login ({vbs}). Open http://localhost:8000"


def mac(install):
    plist = Path.home() / f"Library/LaunchAgents/com.{NAME}.plist"
    if plist.exists():
        subprocess.run(["launchctl", "unload", str(plist)], capture_output=True)
    if not install:
        plist.unlink(missing_ok=True)
        return f"Removed {plist}"
    plist.parent.mkdir(parents=True, exist_ok=True)
    plist.write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.{NAME}</string>
  <key>ProgramArguments</key><array><string>/bin/bash</string><string>{ROOT}/start.sh</string></array>
  <key>EnvironmentVariables</key><dict><key>ARK_NO_BROWSER</key><string>1</string></dict>
  <key>WorkingDirectory</key><string>{ROOT}</string>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>{ROOT}/data/ark.log</string>
  <key>StandardErrorPath</key><string>{ROOT}/data/ark.log</string>
</dict></plist>
""")
    (ROOT / "data").mkdir(exist_ok=True)
    subprocess.run(["launchctl", "load", str(plist)], check=False)
    return f"Ark will start at login ({plist}). Open http://localhost:8000"


def linux(install):
    unit = Path.home() / f".config/systemd/user/{NAME}.service"
    if not install:
        subprocess.run(["systemctl", "--user", "disable", "--now", NAME], capture_output=True)
        unit.unlink(missing_ok=True)
        return f"Removed {unit}"
    unit.parent.mkdir(parents=True, exist_ok=True)
    unit.write_text(f"""[Unit]
Description=Ark offline library
After=network.target

[Service]
WorkingDirectory={ROOT}
Environment=ARK_NO_BROWSER=1
ExecStart=/bin/bash {ROOT}/start.sh
Restart=always
RestartSec=5

[Install]
WantedBy=default.target
""")
    subprocess.run(["systemctl", "--user", "daemon-reload"], check=False)
    subprocess.run(["systemctl", "--user", "enable", "--now", NAME], check=False)
    subprocess.run(["loginctl", "enable-linger", os.environ.get("USER", "")], capture_output=True)
    return f"Ark will start at boot ({unit}). Open http://localhost:8000"


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("install", "remove"):
        sys.exit(__doc__)
    install = sys.argv[1] == "install"
    system = platform.system()
    fn = {"Windows": windows, "Darwin": mac, "Linux": linux}.get(system)
    if not fn:
        sys.exit(f"Don't know how to autostart on {system}")
    print(fn(install))


if __name__ == "__main__":
    main()
