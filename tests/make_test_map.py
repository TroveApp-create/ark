"""Write a small PMTiles map in the Protomaps schema for tests and demos.

    python3 tests/make_test_map.py out.pmtiles
Needs: pip install mapbox-vector-tile pmtiles
"""
import gzip
import math
import sys

import mapbox_vector_tile
from pmtiles.tile import Compression, TileType, zxy_to_tileid
from pmtiles.writer import Writer

LON0, LAT0, LON1, LAT1 = -97.9, 30.1, -97.5, 30.5      # a made-up area


def merc(lon, lat):
    x = lon * 20037508.34 / 180
    y = math.log(math.tan((90 + lat) * math.pi / 360)) * 20037508.34 / math.pi
    return x, y


def tile_bounds(z, x, y):
    n = 2 ** z
    def lonlat(px, py):
        lon = px / n * 360 - 180
        lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * py / n))))
        return lon, lat
    w, nlat = lonlat(x, y)
    e, slat = lonlat(x + 1, y + 1)
    return (*merc(w, slat), *merc(e, nlat))


def wkt_poly(pts):
    return "POLYGON((" + ", ".join(f"{x} {y}" for x, y in pts + pts[:1]) + "))"


def wkt_line(pts):
    return "LINESTRING(" + ", ".join(f"{x} {y}" for x, y in pts) + ")"


def features(bounds):
    bx0, by0, bx1, by1 = bounds
    earth = [dict(geometry=wkt_poly([(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)]), properties={"kind": "earth"})]
    lake = [merc(-97.75 + 0.05 * math.cos(a / 10), 30.33 + 0.03 * math.sin(a / 10)) for a in range(63)]
    water = [dict(geometry=wkt_poly(lake), properties={"kind": "water"})]
    roads = [
        dict(geometry=wkt_line([merc(-97.88, 30.15), merc(-97.7, 30.3), merc(-97.52, 30.48)]), properties={"kind": "highway", "name": "Route 1"}),
        dict(geometry=wkt_line([merc(-97.88, 30.42), merc(-97.6, 30.25)]), properties={"kind": "major_road", "name": "River Road"}),
        dict(geometry=wkt_line([merc(-97.65, 30.12), merc(-97.66, 30.48)]), properties={"kind": "minor_road", "name": "Mill Lane"}),
    ]
    places = [
        dict(geometry="POINT(%f %f)" % merc(-97.70, 30.28), properties={"kind": "locality", "name": "Arkton", "min_zoom": 4, "population_rank": 14}),
        dict(geometry="POINT(%f %f)" % merc(-97.82, 30.44), properties={"kind": "locality", "name": "Cedar Falls", "min_zoom": 6, "population_rank": 9}),
        dict(geometry="POINT(%f %f)" % merc(-97.56, 30.16), properties={"kind": "locality", "name": "Willow Creek", "min_zoom": 6, "population_rank": 8}),
    ]
    return [dict(name="earth", features=earth), dict(name="water", features=water),
            dict(name="roads", features=roads), dict(name="places", features=places)]


def make(path, maxzoom=12):
    with open(path, "wb") as f:
        w = Writer(f)
        for z in range(0, maxzoom + 1):
            n = 2 ** z
            x0, x1 = int((LON0 + 180) / 360 * n), int((LON1 + 180) / 360 * n)
            ty = lambda lat: int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
            y0, y1 = ty(LAT1), ty(LAT0)
            for x in range(x0, x1 + 1):
                for y in range(y0, y1 + 1):
                    b = tile_bounds(z, x, y)
                    data = mapbox_vector_tile.encode(features(b), default_options={"quantize_bounds": b, "extents": 4096})
                    w.write_tile(zxy_to_tileid(z, x, y), gzip.compress(data))
        w.finalize({
            "tile_type": TileType.MVT, "tile_compression": Compression.GZIP,
            "min_zoom": 0, "max_zoom": maxzoom,
            "min_lon_e7": int(LON0 * 1e7), "min_lat_e7": int(LAT0 * 1e7), "max_lon_e7": int(LON1 * 1e7), "max_lat_e7": int(LAT1 * 1e7),
            "center_zoom": 10, "center_lon_e7": int(-97.7 * 1e7), "center_lat_e7": int(30.3 * 1e7),
        }, {"name": "Test town", "attribution": "test data",
            "vector_layers": [{"id": n, "fields": {}} for n in ("earth", "water", "roads", "places")]})


if __name__ == "__main__":
    make(sys.argv[1])
