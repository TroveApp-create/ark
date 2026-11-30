"""Generate MapLibre glyph PBFs (signed distance fields) from a TrueType font.

    pip install freetype-py numpy scipy
    python3 tools/make_glyphs.py

Writes web/vendor/fonts/<font stack>/<start>-<end>.pbf for the font stacks the
Protomaps map style asks for. Uses Liberation Sans (SIL Open Font License).
"""
import sys
from pathlib import Path

import freetype
import numpy as np
from scipy.ndimage import distance_transform_edt

OUT = Path(__file__).resolve().parents[1] / "web" / "vendor" / "fonts"
FONTS = {
    "Noto Sans Regular": "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "Noto Sans Medium": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "Noto Sans Italic": "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
}
RANGES = [0, 256, 512, 768, 1024, 1280, 7680, 7936, 8192, 8448]   # Latin, Greek, Cyrillic, Vietnamese, punctuation
SIZE, BUFFER, RADIUS, CUTOFF = 24, 3, 8, 0.25


def varint(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        out.append(b | (0x80 if n else 0))
        if not n:
            return bytes(out)


def field(num, wire, payload):
    key = varint((num << 3) | wire)
    if wire == 0:
        return key + varint(payload)
    return key + varint(len(payload)) + payload


def zigzag(n):
    return (n << 1) ^ (n >> 31)


def sdf(bitmap):
    h, w = bitmap.shape
    padded = np.zeros((h + 2 * BUFFER, w + 2 * BUFFER), dtype=np.float64)
    padded[BUFFER:BUFFER + h, BUFFER:BUFFER + w] = bitmap / 255.0
    inside = padded > 0.5
    outer = distance_transform_edt(~inside)
    inner = distance_transform_edt(inside)
    d = outer - inner
    return np.clip(np.round(255 - 255 * (d / RADIUS + CUTOFF)), 0, 255).astype(np.uint8)


def glyph_pbf(face, cid):
    if face.get_char_index(cid) == 0:
        return None
    face.load_char(cid, freetype.FT_LOAD_RENDER)
    g = face.glyph
    bm = g.bitmap
    w, h = bm.width, bm.rows
    msg = field(1, 0, cid)
    if w and h:
        arr = np.array(bm.buffer, dtype=np.uint8).reshape(h, bm.pitch)[:, :w]
        msg += field(2, 2, sdf(arr).tobytes())
    msg += field(3, 0, w) + field(4, 0, h)
    msg += field(5, 0, zigzag(g.bitmap_left)) + field(6, 0, zigzag(g.bitmap_top - SIZE))
    msg += field(7, 0, int(round(g.advance.x / 64)))
    return msg


def main():
    for stack, path in FONTS.items():
        face = freetype.Face(path)
        face.set_char_size(SIZE * 64)
        for start in RANGES:
            end = start + 255
            glyphs = b"".join(field(3, 2, gp) for cid in range(start, end + 1) if (gp := glyph_pbf(face, cid)))
            fontstack = field(1, 2, stack.encode()) + field(2, 2, f"{start}-{end}".encode()) + glyphs
            d = OUT / stack
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{start}-{end}.pbf").write_bytes(field(1, 2, fontstack))
        print(stack, "done")
    total = sum(f.stat().st_size for f in OUT.rglob("*.pbf"))
    print(f"{total / 1e6:.1f} MB in {OUT}")


if __name__ == "__main__":
    sys.exit(main())
