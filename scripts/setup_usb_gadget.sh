#!/usr/bin/env bash
# Let a computer reach Ark over a single USB cable (the Pi shows up as a USB
# network adapter, and the cable also powers the Pi).
# Works on Pi Zero / Zero 2 W (data USB port) and Pi 4 / Pi 5 (USB-C power port).
# A Pi 4/5 may be underpowered by a laptop port; the Wi-Fi hotspot is the
# more reliable way to connect. Reboot after running.
set -euo pipefail
IP=10.55.0.1
[[ $EUID -eq 0 ]] || { echo "Run with sudo."; exit 1; }

BOOT=/boot/firmware; [[ -d $BOOT ]] || BOOT=/boot
grep -q '^dtoverlay=dwc2' "$BOOT/config.txt" || echo 'dtoverlay=dwc2,dr_mode=peripheral' >> "$BOOT/config.txt"
grep -q 'modules-load=dwc2,g_ether' "$BOOT/cmdline.txt" || \
  sed -i 's/rootwait/rootwait modules-load=dwc2,g_ether/' "$BOOT/cmdline.txt"

nmcli con delete ark-usb &>/dev/null || true
nmcli con add type ethernet ifname usb0 con-name ark-usb autoconnect yes \
  ipv4.method shared ipv4.addresses "$IP/24" ipv6.method disabled
echo "Done. Reboot, plug the Pi into a computer, then open http://$IP"
