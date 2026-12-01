#!/bin/bash
# Ark OS first boot. Runs once as root from the SD card's boot partition, with
# no internet needed: installs Ark from the bundle on the card, sets up the
# "Ark Library" hotspot and the full-screen display, then reboots into Ark.
#
# For testing on any Linux machine:  ARK_ROOT=/tmp/fakeroot ARK_DRY=1 ./firstboot.sh
set -u
ROOT="${ARK_ROOT:-}"                      # install prefix ("" on a real Pi)
BOOT="${ARK_BOOT:-$(cd "$(dirname "$0")/.." && pwd)}"   # the boot partition (/boot/firmware)
SRC="$BOOT/ark"
LOG="$SRC/firstboot.log"
DRY="${ARK_DRY:-}"
exec > >(tee -a "$LOG") 2>&1
echo "=== Ark OS first boot $(date) ==="

run() { if [ -n "$DRY" ]; then echo "[dry] $*"; else "$@"; fi; }

# shellcheck disable=SC1091
source "$SRC/ark-os.conf"   # ARK_VERSION ARK_USER ARK_PASSWORD_HASH ARK_SSID ARK_WIFI_PASSWORD ARK_LIBRARY ARK_KIOSK ARK_GITHUB_TOKEN

# 1. user with automatic login ---------------------------------------------------
if ! id "$ARK_USER" &>/dev/null && [ -z "$DRY" ]; then
  useradd -m -s /bin/bash -G sudo,video,audio,plugdev,netdev,input,render "$ARK_USER" || useradd -m -s /bin/bash "$ARK_USER"
  echo "$ARK_USER:$ARK_PASSWORD_HASH" | chpasswd -e
fi
HOME_DIR="$ROOT/home/$ARK_USER"
mkdir -p "$HOME_DIR"
run hostnamectl set-hostname ark 2>/dev/null || echo ark > "$ROOT/etc/hostname"

# 2. Ark itself --------------------------------------------------------------------
DEST="$ROOT/opt/ark"
mkdir -p "$DEST"
tar -xzf "$SRC/ark-bundle.tar.gz" -C "$DEST"
# libzim (Wikipedia library support) from the bundled wheel — no pip or internet needed.
mkdir -p "$DEST/pylib"
for whl in "$SRC"/wheels/*.whl; do
  [ -e "$whl" ] && python3 -m zipfile -e "$whl" "$DEST/pylib" && echo "installed $(basename "$whl")"
done
mkdir -p "$DEST/data/zim" "$DEST/data/vault" "$DEST/data/models"
mkdir -p "$ROOT/etc" "$DEST/os"
echo "$ARK_VERSION" > "$DEST/os/VERSION"
cat > "$ROOT/etc/ark-release" <<REL
NAME="Ark OS"
VERSION="$ARK_VERSION"
BUILT_FROM="Raspberry Pi OS"
REL

# 3. services: Ark on port 80, weekly integrity check ------------------------------
mkdir -p "$ROOT/etc/systemd/system" "$ROOT/etc/ark"
cat > "$ROOT/etc/ark/ark.env" <<ENV
ARK_PORT=80
ARK_OS_MODE=1
ARK_AUTO_UPDATE=on
ARK_AUTO_LIBRARY=${ARK_LIBRARY:-auto}
ARK_LANGUAGES=${ARK_LANGUAGES:-all}
ARK_GITHUB_TOKEN=$ARK_GITHUB_TOKEN
PYTHONPATH=/opt/ark/pylib
ENV
chmod 600 "$ROOT/etc/ark/ark.env"
# Ark's data lives on the big data drive when one is plugged in (checked at every boot).
cat > "$ROOT/etc/systemd/system/ark-storage.service" <<UNIT
[Unit]
Description=Put Ark's data on the data drive (finds, mounts and links it)
After=local-fs.target systemd-udev-settle.service
Before=ark.service

[Service]
Type=oneshot
Environment=ARK_USER=$ARK_USER
ExecStart=/bin/bash /opt/ark/scripts/setup_storage.sh
RemainAfterExit=yes
TimeoutStartSec=600

[Install]
WantedBy=multi-user.target
UNIT
cat > "$ROOT/etc/systemd/system/ark.service" <<UNIT
[Unit]
Description=Ark offline knowledge library
After=network.target ark-storage.service
Wants=ark-storage.service

[Service]
User=$ARK_USER
WorkingDirectory=/opt/ark
EnvironmentFile=/etc/ark/ark.env
ExecStart=/usr/bin/python3 -m ark
AmbientCapabilities=CAP_NET_BIND_SERVICE
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
UNIT
sed -e "s#/opt/ark/venv/bin/python#/usr/bin/python3#" -e "s#^User=ark#User=$ARK_USER#" \
  "$DEST/systemd/ark-verify.service" > "$ROOT/etc/systemd/system/ark-verify.service"
sed -i "/^WorkingDirectory/a EnvironmentFile=/etc/ark/ark.env" "$ROOT/etc/systemd/system/ark-verify.service"
cp "$DEST/systemd/ark-verify.timer" "$ROOT/etc/systemd/system/"
# The on-screen Ark may restart/shut down the Pi and change the hotspot (local screen only).
mkdir -p "$ROOT/etc/sudoers.d"
cat > "$ROOT/etc/sudoers.d/ark" <<SUDO
$ARK_USER ALL=(root) NOPASSWD: /usr/bin/systemctl reboot, /usr/bin/systemctl poweroff, /usr/bin/nmcli
SUDO
chmod 440 "$ROOT/etc/sudoers.d/ark"
chown -R "$ARK_USER:" "$DEST" 2>/dev/null || true
# Noah (the AI) installs itself when online. llama.cpp has no ready-made build for every Pi system,
# so make sure the compiler tools are there to build it: once the Pi has internet, install them once.
cat > "$ROOT/etc/systemd/system/ark-build-tools.service" <<'UNIT'
[Unit]
Description=Install compiler tools for building Noah's AI server (one time, needs internet)
Wants=network-online.target
After=network-online.target
ConditionPathExists=!/var/lib/ark/build-tools.done

[Service]
Type=oneshot
ExecStart=/bin/sh -c 'apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends cmake g++ make && mkdir -p /var/lib/ark && touch /var/lib/ark/build-tools.done'
TimeoutStartSec=1800

[Install]
WantedBy=multi-user.target
UNIT
cat > "$ROOT/etc/systemd/system/ark-build-tools.timer" <<'UNIT'
[Unit]
Description=Retry installing compiler tools for Noah every few hours until it works

[Timer]
OnBootSec=5min
OnUnitInactiveSec=3h

[Install]
WantedBy=timers.target
UNIT
run systemctl daemon-reload
run systemctl enable ark-storage.service ark.service ark-verify.timer ark-build-tools.timer

# 4. Wi-Fi hotspot + "open any address → Ark" --------------------------------------
if command -v nmcli >/dev/null || [ -n "$DRY" ]; then
  run nmcli con delete ark-hotspot 2>/dev/null
  run nmcli con add type wifi ifname wlan0 con-name ark-hotspot autoconnect yes ssid "$ARK_SSID" \
    802-11-wireless.mode ap 802-11-wireless.band bg ipv4.method shared ipv4.addresses 10.42.0.1/24 ipv6.method disabled
  [ -n "$ARK_WIFI_PASSWORD" ] && run nmcli con modify ark-hotspot wifi-sec.key-mgmt wpa-psk wifi-sec.psk "$ARK_WIFI_PASSWORD"
  run nmcli con modify ark-hotspot connection.autoconnect-priority 100
  mkdir -p "$ROOT/etc/NetworkManager/dnsmasq-shared.d"
  echo "address=/#/10.42.0.1" > "$ROOT/etc/NetworkManager/dnsmasq-shared.d/ark.conf"
fi
run rfkill unblock wifi 2>/dev/null
run raspi-config nonint do_wifi_country "${ARK_COUNTRY:-US}" 2>/dev/null   # the hotspot needs a Wi-Fi country set

# 5. full-screen Ark on the attached screen ------------------------------------------
if [ "$ARK_KIOSK" = "1" ]; then
  mkdir -p "$ROOT/usr/local/bin"
  cat > "$ROOT/usr/local/bin/ark-kiosk" <<'KIOSK'
#!/bin/bash
# Wait for Ark to answer, then show it full-screen.
for i in $(seq 1 90); do curl -s -o /dev/null http://localhost/ && break; sleep 1; done
B=$(command -v chromium || command -v chromium-browser || command -v firefox)
exec "$B" --kiosk --noerrdialogs --disable-infobars --no-first-run --password-store=basic \
  --check-for-update-interval=31536000 http://localhost/
KIOSK
  chmod +x "$ROOT/usr/local/bin/ark-kiosk"
  # labwc (current Raspberry Pi desktop), wayfire (Bookworm), LXDE/X11 (older)
  mkdir -p "$HOME_DIR/.config/labwc" "$HOME_DIR/.config/lxsession/LXDE-pi" "$HOME_DIR/.config/autostart"
  echo "/usr/local/bin/ark-kiosk &" >> "$HOME_DIR/.config/labwc/autostart"
  printf '[autostart]\nark = /usr/local/bin/ark-kiosk\n' >> "$HOME_DIR/.config/wayfire.ini"
  echo "@/usr/local/bin/ark-kiosk" >> "$HOME_DIR/.config/lxsession/LXDE-pi/autostart"
  printf '[Desktop Entry]\nType=Application\nName=Ark\nExec=/usr/local/bin/ark-kiosk\n' > "$HOME_DIR/.config/autostart/ark.desktop"
  chown -R "$ARK_USER:" "$HOME_DIR" 2>/dev/null || true
  run raspi-config nonint do_boot_behaviour B4 2>/dev/null   # desktop, logged in automatically
fi

# 6. don't run again --------------------------------------------------------------
if [ -z "$DRY" ]; then
  sed -i 's| systemd.run=[^ ]*||g; s| systemd.run_success_action=[^ ]*||g; s| systemd.unit=kernel-command-line.target||g' "$BOOT/cmdline.txt"
fi
# the token now lives only in /etc/ark/ark.env (root-only); wipe it from the readable boot partition
sed -i "s|^ARK_GITHUB_TOKEN=.*|ARK_GITHUB_TOKEN=''|" "$SRC/ark-os.conf"
touch "$SRC/firstboot.done"
echo "=== Ark OS $ARK_VERSION installed. Rebooting into Ark. ==="
exit 0
