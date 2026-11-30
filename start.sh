#!/usr/bin/env bash
# Start Ark on a Mac or Linux laptop. First run sets things up (needs internet
# once, unless a wheels/ folder is present); after that it works offline.
#   ./start.sh                 just this computer
#   ARK_HOST=0.0.0.0 ./start.sh   let other devices on the same network connect
set -e
cd "$(dirname "$0")"
PY="$(command -v python3 || command -v python || true)"
if [ -z "$PY" ]; then
  echo "Python 3 is needed. Install it from python.org (or from the Software Vault), then run this again."
  read -r -p "Press Enter to close." _ ; exit 1
fi
if [ ! -x venv/bin/python ]; then
  echo "First run: setting up (one time)..."
  "$PY" -m venv venv
fi
if ! venv/bin/python -c "import libzim" 2>/dev/null; then
  [ -d wheels ] && venv/bin/python -m pip install -q --no-index --find-links wheels libzim || true
  venv/bin/python -c "import libzim" 2>/dev/null || venv/bin/python -m pip install -q libzim || \
    echo "NOTE: could not install libzim; the Handbook, School, Books and Software work, the Wikipedia library won't."
fi
OPEN="--open"; [ -n "$ARK_NO_BROWSER" ] && OPEN=""
while true; do
  set +e
  venv/bin/python -m ark --host "${ARK_HOST:-127.0.0.1}" --port "${ARK_PORT:-8000}" $OPEN
  code=$?
  set -e
  [ "$code" = "3" ] || exit "$code"   # 3 = Ark updated itself: start the new version
  echo "Restarting Ark after an update..."
  OPEN=""
done
