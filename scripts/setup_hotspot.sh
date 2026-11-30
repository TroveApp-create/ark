#!/usr/bin/env bash
# Turn the Pi's Wi-Fi into an "Ark Library" hotspot. Any phone or laptop that
# joins is sent to the library automatically (captive portal).
#   sudo ./scripts/setup_hotspot.sh                    # open network
#   sudo ./scripts/setup_hotspot.sh "Ark Library" mypassword
# Note: while the hotspot is on, the Pi's Wi-Fi can't also connect to the internet
# (use Ethernet for downloads, or: sudo nmcli con down ark-hotspot).
set -euo pipefail
SSID="${1:-Ark Library}"
PASS="${2:-}"
IP=10.42.0.1

[[ $EUID -eq 0 ]] || { echo "Run with sudo."; exit 1; }
command -v nmcli >/dev/null || { echo "NetworkManager (nmcli) is required (default on Raspberry Pi OS Bookworm)."; exit 1; }

nmcli con delete ark-hotspot &>/dev/null || true
nmcli con add type wifi ifname wlan0 con-name ark-hotspot autoconnect yes ssid "$SSID" \
  802-11-wireless.mode ap 802-11-wireless.band bg \
  ipv4.method shared ipv4.addresses "$IP/24" ipv6.method disabled
if [[ -n "$PASS" ]]; then
  nmcli con modify ark-hotspot wifi-sec.key-mgmt wpa-psk wifi-sec.psk "$PASS"
fi
nmcli con modify ark-hotspot connection.autoconnect-priority 100

# Answer every DNS name with the Pi's address, so typing anything opens Ark
# and phones show the "sign in to network" pop-up that leads to the library.
mkdir -p /etc/NetworkManager/dnsmasq-shared.d
cat > /etc/NetworkManager/dnsmasq-shared.d/ark.conf <<CONF
address=/#/$IP
CONF

nmcli con up ark-hotspot
echo "Hotspot \"$SSID\" is up. Join it and open http://$IP (or any web address)."
