#!/usr/bin/env python3
"""Measure search latency of a running Ark server.  python3 scripts/bench.py [http://10.42.0.1]"""
import json
import statistics
import sys
import time
import urllib.parse
import urllib.request

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000").rstrip("/")
QUERIES = [
    "how to purify water", "start a fire without matches", "stop bleeding", "frame a wall",
    "solar panel wiring", "plumbing vent", "fractions", "photosynthesis", "roman empire",
    "treat a burn", "build a shelter", "knots", "canning vegetables", "hypothermia",
    "ohm's law", "world war 2", "dysentery", "rafter span", "how to sharpen an axe", "north star",
]
times = []
for q in QUERIES:
    t = time.monotonic()
    with urllib.request.urlopen(f"{BASE}/api/search?q={urllib.parse.quote(q)}&nocache={t}") as r:
        res = json.load(r)
    ms = (time.monotonic() - t) * 1000
    times.append(ms)
    print(f"{ms:7.0f} ms  {len(res['handbook']):2d} handbook  {len(res['library']):3d} library  {q}"
          + (f"  (skipped: {', '.join(res['timed_out'])})" if res["timed_out"] else ""))
times.sort()
print(f"\nmedian {statistics.median(times):.0f} ms · p95 {times[int(len(times) * .95) - 1]:.0f} ms · "
      f"max {times[-1]:.0f} ms · target < 2000 ms")
