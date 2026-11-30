"""Diagrams for content/build/welding.md.  python3 tools/diagrams/welding.py"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE, YELLOW  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "welding"
OUT.mkdir(parents=True, exist_ok=True)
STEEL, BEAD, SLAG = "#9aa3ab", "#7d858c", "#5a4a3a"


def setup():
    s = SVG(800, 360, "Stick welding setup")
    s.rect(40, 120, 160, 120, fill="#c0392b", stroke=INK, rx=10)
    s.text(120, 170, "welder", size=16, weight="bold", anchor="middle", fill="#fff")
    s.text(120, 192, "AC or DC", size=12, anchor="middle", fill="#fff")
    s.path("M200,150 C300,120 330,90 420,90", stroke="#222", sw=6)
    s.rect(420, 80, 90, 22, fill="#333", rx=8)
    s.line(510, 91, 600, 200, stroke="#666", sw=4)
    s.text(470, 70, "electrode holder (stinger)", size=13, anchor="middle")
    s.rect(380, 220, 330, 24, fill=STEEL, stroke=INK)
    s.path("M598,212 l-6,-14 l10,8 l2,-14 l6,14 l6,-10 l-2,16 Z", fill=YELLOW)
    s.path("M200,210 C260,260 300,280 380,250", stroke="#222", sw=6)
    s.rect(368, 238, 30, 18, fill="#2e86de", rx=4)
    s.text(300, 300, "ground clamp on clean bare metal,", size=13, anchor="middle")
    s.text(300, 318, "close to the weld", size=13, anchor="middle")
    s.text(600, 290, "rod: 6011, 6013 or 7018", size=13, anchor="middle")
    s.save(OUT / "setup.svg")


def angles():
    s = SVG(800, 380, "Rod angle, arc length and travel")
    s.rect(80, 200, 640, 30, fill=STEEL, stroke=INK)
    for k in range(12):
        s.ellipse(120 + k * 22, 198, 14, 7, fill=BEAD, stroke=INK, sw=1)
    s.path("M120,194 L370,194", stroke=SLAG, sw=4)
    x, y = 420, 192
    s.line(x, y - 6, x + 45, y - 120, stroke="#666", sw=8)
    s.path(f"M{x - 4},{y} l-6,-12 l10,6 l2,-12 l6,12 l6,-8 l-2,14 Z", fill=YELLOW)
    s.text(x + 60, y - 90, "lean 10–20° toward the travel direction (\"drag\")", size=13, fill=RED)
    s.arrow(470, 255, 560, 255, stroke=BLUE, sw=3)
    s.text(515, 275, "travel direction", size=13, anchor="middle", fill=BLUE)
    s.text(120, 250, "finished bead, slag on top", size=13, fill=MUTED)
    s.text(40, 310, "• Arc length ≈ the rod's diameter (3 mm for a 3.2 mm rod) — a steady crackle like bacon frying", size=14)
    s.text(40, 334, "• Too long: spatter, hissing, weak weld. Too short: the rod sticks to the metal", size=14)
    s.text(40, 358, "• Move steadily so the bead is about 2–3 times the rod's width", size=14)
    s.save(OUT / "angles.svg")


def joints():
    s = SVG(800, 300, "The five basic joints")
    names = ["Butt", "Lap", "Tee (fillet)", "Corner", "Edge"]
    for i, n in enumerate(names):
        x = 30 + i * 152
        if i == 0:
            s.rect(x, 150, 60, 20, fill=STEEL, stroke=INK)
            s.rect(x + 66, 150, 60, 20, fill=STEEL, stroke=INK)
            s.ellipse(x + 63, 150, 8, 5, fill=BEAD)
        elif i == 1:
            s.rect(x, 160, 80, 16, fill=STEEL, stroke=INK)
            s.rect(x + 40, 144, 80, 16, fill=STEEL, stroke=INK)
            s.circle(x + 40, 158, 6, fill=BEAD)
        elif i == 2:
            s.rect(x, 170, 120, 16, fill=STEEL, stroke=INK)
            s.rect(x + 52, 110, 16, 60, fill=STEEL, stroke=INK)
            s.path(f"M{x + 52},170 L{x + 40},170 L{x + 52},158 Z", fill=BEAD)
            s.path(f"M{x + 68},170 L{x + 80},170 L{x + 68},158 Z", fill=BEAD)
        elif i == 3:
            s.rect(x + 20, 110, 16, 70, fill=STEEL, stroke=INK)
            s.rect(x + 20, 180, 80, 16, fill=STEEL, stroke=INK)
            s.circle(x + 22, 186, 7, fill=BEAD)
        else:
            s.rect(x + 20, 120, 80, 14, fill=STEEL, stroke=INK)
            s.rect(x + 20, 134, 80, 14, fill=STEEL, stroke=INK)
            s.ellipse(x + 100, 134, 6, 10, fill=BEAD)
        s.text(x + 60, 240, n, size=15, weight="bold", anchor="middle")
    s.text(400, 285, "Bevel the edges of butt joints thicker than 6 mm (¼ in) so the weld reaches all the way through.", size=13, anchor="middle", fill=MUTED)
    s.save(OUT / "joints.svg")


def beads():
    s = SVG(800, 380, "Reading your bead")
    rows = [("Good", "even ripples, flat, blends into both sides", GREEN, 14, 0),
            ("Too fast", "thin, stringy, ripples pointed", ORANGE, 8, 0),
            ("Too slow", "wide, heaped up, overlaps the edges", ORANGE, 22, 0),
            ("Too hot", "undercut grooves along the edges, lots of spatter", RED, 14, 1),
            ("Too cold / arc too long", "tall, lumpy, sits on top, pinholes", RED, 12, 2)]
    for i, (t, sub, col, w, kind) in enumerate(rows):
        y = 70 + i * 62
        s.rect(40, y - 18, 300, 36, fill=STEEL, stroke=INK, sw=1)
        for k in range(14):
            s.ellipse(60 + k * 19, y, w, w * 0.6, fill=BEAD, stroke=INK, sw=0.8)
        if kind == 1:
            s.line(50, y - 15, 330, y - 15, stroke="#444", sw=2)
            s.line(50, y + 15, 330, y + 15, stroke="#444", sw=2)
            for k in range(10):
                s.circle(70 + k * 27, y - 22 + (k % 2) * 44, 2, fill="#333")
        if kind == 2:
            for k in range(6):
                s.circle(80 + k * 40, y, 2, fill="#222")
        s.text(370, y - 2, t, size=15, weight="bold", fill=col)
        s.text(370, y + 16, sub, size=13, fill=MUTED)
    s.save(OUT / "beads.svg")


def oxy():
    s = SVG(800, 380, "Oxy-acetylene: setting the flame")
    s.rect(40, 80, 50, 220, fill=GREEN, stroke=INK, rx=20)
    s.rect(110, 120, 40, 180, fill=RED, stroke=INK, rx=16)
    s.text(65, 320, "oxygen", size=12, anchor="middle")
    s.text(130, 320, "acetylene", size=12, anchor="middle")
    s.text(100, 60, "chained upright", size=12, anchor="middle", fill=MUTED)
    flames = [("Carburizing", "too much acetylene: long feathery inner cone", "#f39c12", 3),
              ("NEUTRAL ✓", "small sharp inner cone: use for welding & heating", BLUE, 1),
              ("Oxidizing", "short pointed cone, hissing: burns steel", "#6c5ce7", 0)]
    for i, (t, sub, col, feather) in enumerate(flames):
        y = 90 + i * 95
        s.rect(200, y - 8, 120, 16, fill="#999", rx=4)
        s.path(f"M320,{y} L{460 + feather * 10},{y - 14} Q{560},{y} {460 + feather * 10},{y + 14} Z", fill="#cfe3ff", stroke=BLUE, sw=1)
        s.path(f"M320,{y} L{350 + feather * 30},{y - 7} Q{360 + feather * 32},{y} {350 + feather * 30},{y + 7} Z", fill="#fff", stroke=col, sw=2)
        s.text(560, y - 8, t, size=15, weight="bold", fill=col)
        first, _, rest = sub.partition(": ")
        s.text(560, y + 10, first + ":", size=12, fill=MUTED)
        s.text(560, y + 26, rest, size=12, fill=MUTED)
    s.text(200, 360, "Acetylene: NEVER above 15 psi (1 bar). Open acetylene ¼ turn, light it, then add oxygen.", size=13, weight="bold", fill=RED)
    s.save(OUT / "oxy-flames.svg")


def spark_test():
    s = SVG(800, 330, "Spark test: what metal is it?")
    tests = [("Mild steel", "long straight yellow streaks,\na few forks", "#f1c40f", 2), ("High-carbon / tool steel", "bright, many bursting\nstar-like forks", "#f39c12", 8),
             ("Cast iron", "short, dull red streaks,\nsmall bursts", "#c0392b", 4), ("Stainless", "short, orange-straw,\nfew forks", "#e67e22", 1)]
    for i, (t, sub, col, forks) in enumerate(tests):
        x = 30 + i * 192
        s.circle(x + 30, 150, 26, fill="#aaa", stroke=INK)
        L = 140 if i in (0,) else 120 if i == 1 else 70 if i in (2, 3) else 100
        for k in range(7):
            a = math.radians(-20 + k * 7)
            x2, y2 = x + 50 + L * math.cos(a), 150 + L * math.sin(a)
            s.line(x + 50, 150, x2, y2, stroke=col, sw=2)
            for f in range(forks // 2):
                fx, fy = x + 50 + (L * (0.5 + f * 0.15)) * math.cos(a), 150 + (L * (0.5 + f * 0.15)) * math.sin(a)
                s.line(fx, fy, fx + 10, fy - 8, stroke=col, sw=1.5)
                s.line(fx, fy, fx + 10, fy + 8, stroke=col, sw=1.5)
        s.text(x + 90, 260, t, size=14, weight="bold", anchor="middle")
        s.text(x + 90, 280, sub, size=12, anchor="middle", fill=MUTED)
    s.text(400, 60, "Touch the metal to a grinder and watch the sparks (wear eye protection). Aluminum, copper, brass: no sparks.", size=13, anchor="middle")
    s.save(OUT / "spark-test.svg")


def battery_welder():
    s = SVG(800, 320, "Emergency welder: three car batteries in series (36 V)")
    for k in range(3):
        x = 60 + k * 170
        s.rect(x, 120, 130, 90, fill="#333", stroke=INK, rx=6)
        s.rect(x + 14, 106, 22, 14, fill=RED)
        s.rect(x + 94, 106, 22, 14, fill="#111")
        s.text(x + 25, 100, "+", size=18, weight="bold", anchor="middle", fill=RED)
        s.text(x + 105, 100, "−", size=18, weight="bold", anchor="middle")
        if k < 2:
            s.path(f"M{x + 105},106 Q{x + 160},70 {x + 195},106", stroke="#555", sw=5)
    s.path("M85,106 Q60,40 40,90 L40,250 L300,250", stroke=RED, sw=5)
    s.text(320, 255, "→ electrode holder", size=13)
    s.path("M505,106 Q560,60 600,90 L620,250 L560,250", stroke="#111", sw=5)
    s.text(500, 280, "→ ground clamp", size=13)
    s.text(40, 300, "Jumper cables link + of one to − of the next. Short welds, 6013 or 6011 rods, rest the batteries often.", size=13)
    s.text(420, 60, "Batteries give off hydrogen — no sparks near the tops.", size=12, fill=RED, weight="bold")
    s.save(OUT / "battery-welder.svg")


for fn in (setup, angles, joints, beads, oxy, spark_test, battery_welder):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
