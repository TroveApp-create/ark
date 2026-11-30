#!/usr/bin/env bash
# Save the libzim package for Windows, Mac and Linux into wheels/ so Ark can be
# set up on a laptop with no internet at all. Run once while online.
set -e
cd "$(dirname "$0")/.."
for plat in win_amd64 macosx_14_0_arm64 macosx_13_0_x86_64 macosx_11_0_arm64 macosx_10_9_x86_64 manylinux_2_28_x86_64 manylinux_2_28_aarch64; do
  python3 -m pip download libzim --only-binary=:all: --python-version 3.11 --platform "$plat" -d wheels -q \
    || echo "  (no libzim build for $plat)"
done
ls wheels
