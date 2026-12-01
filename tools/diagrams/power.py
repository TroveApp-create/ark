"""Diagrams for content/utilities/power-generation.md.  python3 tools/diagrams/power.py"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE, YELLOW  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "power"
OUT.mkdir(parents=True, exist_ok=True)
COPPER, STEEL, WATER, SOIL = "#c87533", "#9aa3ab", "#9ecff2", "#b08a5a"


def generator():
    s = SVG(800, 440, "How every generator works: move a magnet past a coil")
    cx, cy = 230, 240
    s.circle(cx, cy, 130, fill="#eee", stroke=INK, sw=3)
    for k in range(4):
        a = math.radians(k * 90 + 45)
        x, y = cx + 112 * math.cos(a), cy + 112 * math.sin(a)
        s.add(f"<rect x='{x - 18:.0f}' y='{y - 14:.0f}' width='36' height='28' fill='{COPPER}' stroke='{INK}' transform='rotate({k * 90 + 135} {x:.0f} {y:.0f})'/>")
    s.rect(cx - 70, cy - 22, 140, 44, fill=RED, stroke=INK, rx=6)
    s.rect(cx, cy - 22, 70, 44, fill=BLUE, stroke=INK, rx=6)
    s.text(cx - 35, cy + 6, "N", size=20, weight="bold", anchor="middle", fill="#fff")
    s.text(cx + 35, cy + 6, "S", size=20, weight="bold", anchor="middle", fill="#fff")
    s.circle(cx, cy, 8, fill=INK)
    s.path(f"M{cx - 40},{cy - 60} A70,70 0 0 1 {cx + 40},{cy - 60}", stroke=GREEN, sw=4)
    s.path(f"M{cx + 30},{cy - 68} l12,6 l-4,12", stroke=GREEN, sw=4)
    s.text(cx, cy - 80, "spin the magnet", size=13, anchor="middle", fill=GREEN, weight="bold")
    s.text(cx, cy + 160, "copper coils (stator)", size=13, anchor="middle", fill=COPPER, weight="bold")
    lx = 420
    lines = [("Turning it", True), ("water, wind, an engine, a bicycle or steam turns", False),
             ("the shaft; the moving magnetic field pushes", False), ("electrons through the coils.", False),
             ("", False),
             ("More power from:", True), ("• faster spinning (more volts)", False), ("• stronger magnets, more turns of wire", False),
             ("", False),
             ("Ready-made generators to salvage:", True), ("• car/truck alternators (12 V/24 V, need", False),
              ("  ~1,000+ rpm and a battery to excite them)", False),
             ("• permanent-magnet DC motors: treadmill,", False), ("  scooter, power-tool, cordless drill motors", False),
             ("• washing-machine direct-drive motors", False), ("• bicycle hub dynamos (3–6 W)", False)]
    for k, (t, b) in enumerate(lines):
        s.text(lx, 80 + k * 20, t, size=14 if b else 13, weight="bold" if b else "normal")
    s.save(OUT / "generator.svg")


def hydro():
    s = SVG(800, 470, "Micro-hydro: water falling through a pipe turns a turbine")
    s.path("M40,140 L250,140 L620,380 L760,380 L760,440 L40,440 Z", fill=SOIL)
    s.path("M40,120 L200,120 L200,140 L40,140 Z", fill=WATER)
    s.text(110, 110, "stream / pond", size=13, anchor="middle", fill=BLUE)
    s.rect(190, 112, 40, 30, fill=STEEL, stroke=INK)
    s.text(210, 98, "intake with screen", size=12, anchor="middle")
    s.path("M230,128 L560,340", stroke="#555", sw=12)
    s.text(380, 210, "penstock (pipe)", size=13, weight="bold", fill="#333", halo=True)
    s.rect(550, 330, 70, 50, fill="#ddd", stroke=INK, rx=6)
    s.text(585, 360, "turbine", size=12, anchor="middle")
    s.rect(620, 340, 60, 30, fill=ORANGE, stroke=INK, rx=4)
    s.text(650, 360, "gen.", size=12, anchor="middle")
    s.path("M585,380 Q640,420 760,410", stroke=BLUE, sw=6)
    s.text(700, 400, "tail water", size=12, fill=BLUE)
    s.line(140, 140, 140, 380, stroke=RED, sw=2, dash="6,4")
    s.line(130, 380, 560, 380, stroke=RED, sw=2, dash="6,4")
    s.text(150, 270, "HEAD", size=18, weight="bold", fill=RED)
    s.text(150, 290, "(vertical drop)", size=12, fill=RED)
    s.rect(440, 70, 330, 110, fill="#fff", stroke=INK, rx=10)
    s.text(605, 100, "Power (watts) ≈", size=15, weight="bold", anchor="middle")
    s.text(605, 125, "5 × head (m) × flow (L/s)", size=17, weight="bold", anchor="middle", fill=BLUE)
    s.text(605, 150, "e.g. 10 m head × 5 L/s ≈ 250 W", size=13, anchor="middle")
    s.text(605, 168, "— all day and night: 6 kWh/day", size=13, anchor="middle")
    s.save(OUT / "hydro.svg")


def wind():
    s = SVG(800, 470, "Small wind turbine: height matters most")
    gy = 430
    s.line(40, gy, 760, gy, stroke=INK, sw=3)
    # house and tree
    s.path(f"M80,{gy} L80,{gy - 70} L130,{gy - 110} L180,{gy - 70} L180,{gy} Z", fill="#ddd", stroke=INK)
    s.circle(250, gy - 100, 40, fill=GREEN)
    s.rect(244, gy - 60, 12, 60, fill="#8b5a2b")
    # turbulence
    for k in range(4):
        s.path(f"M{190 + k * 30},{gy - 130 + k * 4} q15,-15 30,0 q15,15 30,0", stroke=MUTED, sw=2)
    s.text(240, gy - 160, "turbulent air", size=12, anchor="middle", fill=MUTED)
    # tower
    tx = 480
    s.line(tx, gy, tx, 150, stroke=STEEL, sw=8)
    for side in (-1, 1):
        s.line(tx, 200, tx + side * 110, gy, stroke=MUTED, sw=1.5)
        s.line(tx, 310, tx + side * 70, gy, stroke=MUTED, sw=1.5)
    s.rect(tx - 20, 135, 50, 26, fill="#555", stroke=INK, rx=6)
    s.path(f"M{tx + 30},148 L{tx + 90},140 L{tx + 90},156 Z", fill=STEEL, stroke=INK)
    s.path(f"M{tx - 22},148 L{tx - 30},80 L{tx - 14},80 Z", fill="#fff", stroke=INK)
    s.path(f"M{tx - 22},148 L{tx - 80},180 L{tx - 72},192 Z", fill="#fff", stroke=INK)
    s.path(f"M{tx - 22},148 L{tx + 30},190 L{tx + 18},198 Z", fill="#fff", stroke=INK)
    s.text(tx + 100, 152, "tail vane keeps it", size=12)
    s.text(tx + 100, 168, "facing the wind", size=12)
    s.text(tx + 12, 260, "guyed tower", size=12, halo=True)
    s.text(600, 230, "Rule: the blades at least", size=14, weight="bold")
    s.text(600, 250, "9 m (30 ft) above anything", size=14, weight="bold")
    s.text(600, 270, "within 150 m (500 ft)", size=14, weight="bold")
    s.text(600, 305, "Power grows with the CUBE", size=13, fill=RED, weight="bold")
    s.text(600, 323, "of wind speed: twice the", size=13, fill=RED)
    s.text(600, 341, "wind = 8 times the power.", size=13, fill=RED)
    s.text(600, 375, "Needs a charge controller", size=13)
    s.text(600, 393, "with a DUMP LOAD (heater)", size=13)
    s.text(600, 411, "and a brake switch.", size=13)
    s.save(OUT / "wind.svg")


def outputs():
    s = SVG(800, 440, "What each power source typically gives (small home systems)")
    items = [("Bicycle generator", 75, "50–100 W while pedaling"),
             ("Solar panel (1 × 400 W)", 400, "≈ 1.6 kWh/day in good sun"),
             ("Small wind (1 kW turbine)", 1000, "≈ 0.5–3 kWh/day: wind dependent"),
             ("Micro-hydro (10 m × 5 L/s)", 250, "≈ 6 kWh/day: 24 h a day"),
             ("Wood-gas / gasoline generator", 2500, "2–5 kW while fuel lasts"),
             ("Thermoelectric stove fan/charger", 10, "5–15 W from a hot stove")]
    maxw = 2500
    for k, (name, w, note) in enumerate(items):
        y = 80 + k * 56
        s.text(260, y + 22, name, size=14, weight="bold", anchor="end")
        bw = max(4, 420 * math.log10(w + 1) / math.log10(maxw + 1))
        s.rect(270, y + 4, bw, 28, fill=[GREEN, YELLOW, BLUE, BLUE, ORANGE, RED][k], rx=4)
        s.text(278 + bw, y + 23, f"{w:,} W", size=13, weight="bold")
        s.text(270, y + 48, note, size=12, fill=MUTED)
    s.text(400, 430, "Bars on a log scale. What matters for a battery bank is energy per DAY (kWh), not peak watts.", size=12, anchor="middle")
    s.save(OUT / "outputs.svg")


for fn in (generator, hydro, wind, outputs):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
