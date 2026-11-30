"""Offline maps: PMTiles files in data/maps, served to the MapLibre viewer."""
import json
import struct
from pathlib import Path

from . import config


def header(path):
    """Read the PMTiles v3 header (127 bytes): zoom range, bounds, centre."""
    with open(path, "rb") as f:
        h = f.read(127)
    if len(h) < 127 or h[:7] != b"PMTiles" or h[7] != 3:
        return None
    min_z, max_z = h[100], h[101]
    min_lon, min_lat, max_lon, max_lat = (v / 1e7 for v in struct.unpack_from("<iiii", h, 102))
    c_z = h[118]
    c_lon, c_lat = (v / 1e7 for v in struct.unpack_from("<ii", h, 119))
    return dict(min_zoom=min_z, max_zoom=max_z, bounds=[min_lon, min_lat, max_lon, max_lat],
                center=[c_lon, c_lat], center_zoom=c_z)


class Maps:
    def __init__(self, root=None):
        self.root = Path(root or config.DATA_DIR / "maps")

    def list(self):
        if not self.root.exists():
            return []
        meta_file = self.root / "maps.json"
        meta = json.loads(meta_file.read_text()) if meta_file.exists() else {}
        out = []
        for p in sorted(self.root.glob("*.pmtiles")):
            h = header(p)
            if h:
                out.append(dict(name=p.stem, title=meta.get(p.stem, {}).get("title", p.stem.replace("-", " ").title()),
                                size=p.stat().st_size, url=f"/mapdata/{p.name}", **h))
        # detailed regions first, the world overview last
        return sorted(out, key=lambda m: (m["max_zoom"] < 10, m["title"]))

    def path(self, name):
        p = (self.root / name).resolve()
        return p if p.suffix == ".pmtiles" and p.parent == self.root.resolve() and p.is_file() else None
