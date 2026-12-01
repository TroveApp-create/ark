#!/usr/bin/env bash
# Install Ark on Raspberry Pi OS (Bookworm or newer, 64-bit). Run with sudo:
#   sudo ./scripts/install_pi.sh            # library + AI helper
#   sudo ./scripts/install_pi.sh --no-ai    # library only (Pi 3/4 with little RAM)
# Needs internet once. Afterwards everything runs offline.
set -euo pipefail

WITH_AI=1
[[ "${1:-}" == "--no-ai" ]] && WITH_AI=0
SRC="$(cd "$(dirname "$0")/.." && pwd)"
DEST=/opt/ark

[[ $EUID -eq 0 ]] || { echo "Run with sudo."; exit 1; }

echo "==> Installing system packages"
apt-get update
apt-get install -y python3 python3-venv python3-pip git aria2 rsync par2
[[ $WITH_AI == 1 ]] && apt-get install -y build-essential cmake

echo "==> Copying Ark to $DEST"
id ark &>/dev/null || useradd --system --home "$DEST" --shell /usr/sbin/nologin ark
mkdir -p "$DEST/data/zim" "$DEST/data/models"
rsync -a --exclude data --exclude venv --exclude wheels "$SRC/" "$DEST/"   # keeps .git so Ark can update itself
git config --system --add safe.directory "$DEST" 2>/dev/null || true

echo "==> Python environment"
python3 -m venv "$DEST/venv"
"$DEST/venv/bin/pip" install --quiet --upgrade pip
"$DEST/venv/bin/pip" install --quiet libzim
"$DEST/venv/bin/python" -c "import sys; sys.path.insert(0,'$DEST'); from ark.handbook import build_index; print('Handbook: %d guides, %d sections' % build_index())"

LLM_CMD=""
if [[ $WITH_AI == 1 ]]; then
  echo "==> Building llama.cpp (takes 10-20 minutes on a Pi)"
  if [[ ! -d "$DEST/llama.cpp" ]]; then
    git clone --depth 1 https://github.com/ggml-org/llama.cpp "$DEST/llama.cpp"
  fi
  cmake -S "$DEST/llama.cpp" -B "$DEST/llama.cpp/build" -DCMAKE_BUILD_TYPE=Release -DLLAMA_CURL=OFF
  cmake --build "$DEST/llama.cpp/build" --config Release -j"$(nproc)" --target llama-server
  THREADS=$(nproc)
  LLM_CMD="$DEST/llama.cpp/build/bin/llama-server -m $DEST/data/models/model.gguf --host 127.0.0.1 --port 8081 -c 2048 -t $THREADS --parallel 1"
fi

echo "==> Installing service"
sed -e "s#@LLM_COMMAND@#${LLM_CMD}#" "$SRC/systemd/ark.service" > /etc/systemd/system/ark.service
chown -R ark:ark "$DEST"
cp "$SRC/systemd/ark-verify.service" "$SRC/systemd/ark-verify.timer" "$SRC/systemd/ark-storage.service" /etc/systemd/system/
systemctl daemon-reload
systemctl enable ark-storage.service
systemctl start ark-storage.service || true   # uses a plugged-in data drive
systemctl enable --now ark
systemctl enable --now ark-verify.timer

cat <<MSG

Ark is installed and running on port 80.

Next steps:
  1. Download the library (needs internet; pick a profile that fits your drive):
       sudo -u ark $DEST/venv/bin/python $DEST/scripts/download_content.py --list
       sudo -u ark $DEST/venv/bin/python $DEST/scripts/download_content.py --profile standard
     Then: sudo systemctl restart ark
  2. Fill the Books & Software Vault (see README "Books & Software Vault"):
       sudo -u ark $DEST/venv/bin/python $DEST/scripts/vault.py books
       sudo -u ark $DEST/venv/bin/python $DEST/scripts/vault.py software
       sudo -u ark $DEST/venv/bin/python $DEST/scripts/vault.py preset survival-manuals
       sudo -u ark $DEST/venv/bin/python $DEST/scripts/vault.py protect
  3. Turn on the Wi-Fi hotspot so phones and laptops can connect:
       sudo $DEST/scripts/setup_hotspot.sh
  4. Optional, plug-in over USB cable:  sudo $DEST/scripts/setup_usb_gadget.sh
MSG
