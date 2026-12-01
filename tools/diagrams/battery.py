"""Diagrams for content/utilities/batteries-and-power-banks.md.  python3 tools/diagrams/battery.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE, YELLOW  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "battery"
OUT.mkdir(parents=True, exist_ok=True)
CASE, BLACK = "#4a4f55", "#222"


def battery(s, x, y, label="12 V\n100 Ah", w=110, h=70):
    """Battery seen from the side; + terminal on the left, - on the right."""
    s.rect(x, y, w, h, fill=CASE, stroke=INK, rx=6)
    s.rect(x + 12, y - 12, 18, 12, fill=RED, stroke=INK)
    s.rect(x + w - 30, y - 12, 18, 12, fill=BLACK, stroke=INK)
    s.text(x + 21, y - 16, "+", size=16, weight="bold", anchor="middle", fill=RED)
    s.text(x + w - 21, y - 16, "–", size=16, weight="bold", anchor="middle")
    s.text(x + w / 2, y + 30, label, size=14, weight="bold", anchor="middle", fill="#fff")
    return (x + 21, y - 12), (x + w - 21, y - 12)


def series_parallel():
    s = SVG(800, 520, "Series adds volts. Parallel adds amp-hours.")
    # series
    s.text(200, 80, "SERIES", size=20, weight="bold", anchor="middle", fill=BLUE)
    p1, n1 = battery(s, 60, 170)
    p2, n2 = battery(s, 230, 170)
    s.path(f"M{n1[0]},{n1[1]} L{n1[0]},{n1[1] - 30} L{p2[0]},{p2[1] - 30} L{p2[0]},{p2[1]}", stroke=INK, sw=5)
    s.text((n1[0] + p2[0]) / 2, n1[1] - 38, "– to +", size=13, anchor="middle")
    s.path(f"M{p1[0]},{p1[1]} L{p1[0]},{p1[1] - 60}", stroke=RED, sw=5)
    s.path(f"M{n2[0]},{n2[1]} L{n2[0]},{n2[1] - 60}", stroke=BLACK, sw=5)
    s.text(p1[0], p1[1] - 66, "+ out", size=13, anchor="middle", fill=RED)
    s.text(n2[0], n2[1] - 66, "– out", size=13, anchor="middle")
    s.rect(60, 280, 280, 70, fill="#e8f1fb", stroke=BLUE, rx=10)
    s.text(200, 308, "= 24 V, 100 Ah", size=20, weight="bold", anchor="middle", fill=BLUE)
    s.text(200, 334, "(2,400 Wh)", size=15, anchor="middle")
    # parallel
    s.text(600, 80, "PARALLEL", size=20, weight="bold", anchor="middle", fill=GREEN)
    q1, m1 = battery(s, 460, 170)
    q2, m2 = battery(s, 630, 170)
    s.path(f"M{q1[0]},{q1[1]} L{q1[0]},{q1[1] - 30} L{q2[0]},{q2[1] - 30} L{q2[0]},{q2[1]}", stroke=RED, sw=5)
    s.path(f"M{m1[0]},{m1[1]} L{m1[0]},{m1[1] - 44} L{m2[0]},{m2[1] - 44} L{m2[0]},{m2[1]}", stroke=BLACK, sw=5)
    s.text(q1[0] - 6, q1[1] - 40, "+ to +", size=13, anchor="end", fill=RED)
    s.text(m2[0] + 6, m2[1] - 50, "– to –", size=13)
    s.path(f"M{q1[0]},{q1[1] - 30} L{q1[0] - 30},{q1[1] - 30} L{q1[0] - 30},{q1[1] - 80}", stroke=RED, sw=5)
    s.path(f"M{m2[0]},{m2[1] - 44} L{m2[0] + 30},{m2[1] - 44} L{m2[0] + 30},{m2[1] - 80}", stroke=BLACK, sw=5)
    s.text(q1[0] - 30, q1[1] - 86, "+ out (first)", size=13, anchor="middle", fill=RED)
    s.text(m2[0] + 30, m2[1] - 86, "– out (last)", size=13, anchor="middle")
    s.rect(460, 280, 280, 70, fill="#e9f7ef", stroke=GREEN, rx=10)
    s.text(600, 308, "= 12 V, 200 Ah", size=20, weight="bold", anchor="middle", fill=GREEN)
    s.text(600, 334, "(2,400 Wh)", size=15, anchor="middle")
    s.line(400, 60, 400, 360, stroke=MUTED, sw=1, dash="5,5")
    s.text(400, 400, "Same energy either way: watt-hours = volts × amp-hours.", size=16, anchor="middle", weight="bold")
    s.text(400, 428, "Only join batteries of the same type, size, age and charge.", size=15, anchor="middle")
    s.text(400, 452, "Parallel: take + from the first battery and – from the last so both work equally.", size=15, anchor="middle")
    s.text(400, 490, "Never connect + straight to – of the same battery (dead short: fire, burns, explosion).", size=14, anchor="middle", fill=RED, weight="bold")
    s.save(OUT / "series-parallel.svg")


def power_box():
    s = SVG(800, 500, "A 12-volt power box")
    s.rect(40, 60, 720, 410, fill="#f4efe6", stroke=INK, sw=3, rx=14)
    s.text(60, 88, "sturdy box with air holes (lead-acid: vent to outside)", size=13, fill=MUTED)
    p, n = battery(s, 70, 320, "12 V battery", w=170, h=100)
    # main fuse
    s.path(f"M{p[0]},{p[1]} L{p[0]},250", stroke=RED, sw=6)
    s.rect(p[0] - 16, 220, 32, 30, fill=YELLOW, stroke=INK, rx=4)
    s.text(p[0] + 24, 240, "main fuse, right at the battery", size=13, weight="bold", fill=RED)
    s.path(f"M{p[0]},220 L{p[0]},150 L560,150", stroke=RED, sw=6)
    s.circle(160, 150, 14, fill="#fff", stroke=INK, sw=3)
    s.line(152, 158, 168, 142, stroke=INK, sw=3)
    s.text(160, 130, "main switch", size=13, anchor="middle")
    s.path(f"M{n[0]},{n[1]} L{n[0]},300 L300,300 L560,300", stroke=BLACK, sw=6)
    # shunt / meter
    s.rect(250, 286, 60, 28, fill="#ddd", stroke=INK, rx=4)
    s.text(280, 334, "battery meter", size=12, anchor="middle")
    s.text(280, 349, "shunt (optional)", size=12, anchor="middle")
    # bus to devices
    devices = [("Charge controller", "← solar panel", 175), ("Fuse block", "→ lights, radio, fans", 220),
               ("USB charger", "12 V → 5 V phones", 265), ("Inverter", "→ 230/120 V AC", 395)]
    s.line(560, 150, 560, 260, stroke=RED, sw=6)
    s.line(590, 170, 590, 300, stroke=BLACK, sw=6)
    s.line(560, 260, 560, 385, stroke=RED, sw=6)
    s.line(590, 300, 590, 410, stroke=BLACK, sw=6)
    for a, b, y in devices:
        s.line(560, y, 610, y, stroke=RED, sw=3)
        s.line(590, y + 12, 610, y + 12, stroke=BLACK, sw=3)
        s.rect(610, y - 12, 140, 36, fill="#fff", stroke=INK, rx=6)
        s.text(680, y + 3, a, size=12, weight="bold", anchor="middle")
        s.text(680, y + 18, b, size=11, anchor="middle")
    s.text(470, 450, "Inverter: short, thick cables + its own fuse", size=12, anchor="middle", fill=RED)
    s.text(400, 490, "Every red (+) wire gets a fuse sized for that wire. Red = +, black = –.", size=14, anchor="middle", weight="bold")
    s.save(OUT / "power-box.svg")


def salvaged_pack():
    s = SVG(800, 470, "A 3S3P pack from salvaged 18650 cells (11.1 V nominal)")
    # three parallel groups of three cells, groups in series
    xs = [90, 300, 510]
    for g, x0 in enumerate(xs):
        s.rect(x0 - 15, 90, 190, 200, fill="none", stroke=MUTED, sw=1, rx=10, stroke_dasharray="5,5")
        s.text(x0 + 80, 82, f"group {g + 1}: 3 cells in parallel", size=12, anchor="middle", fill=MUTED)
        for c in range(3):
            cx = x0 + c * 55
            s.rect(cx, 120, 44, 140, fill=BLUE, stroke=INK, rx=8)
            s.rect(cx + 14, 112, 16, 8, fill="#ccc", stroke=INK)
            s.text(cx + 22, 196, "3.7 V", size=11, anchor="middle", fill="#fff", weight="bold")
            s.text(cx + 22, 140, "+", size=16, anchor="middle", fill="#fff", weight="bold")
            s.text(cx + 22, 252, "–", size=16, anchor="middle", fill="#fff", weight="bold")
        s.line(x0, 106, x0 + 154, 106, stroke="#b7b7b7", sw=8)
        s.line(x0, 268, x0 + 154, 268, stroke="#b7b7b7", sw=8)
    # series links: - of group1 (bottom) to + of group2 (top)
    for a, b in ((xs[0], xs[1]), (xs[1], xs[2])):
        s.path(f"M{a + 154},268 L{a + 180},268 L{a + 180},106 L{b},106", stroke="#8a8a8a", sw=6)
    s.text(400, 310, "nickel strip (spot welded)", size=13, anchor="middle", fill=MUTED)
    # BMS
    s.rect(220, 350, 360, 60, fill=GREEN, stroke=INK, rx=8)
    s.text(400, 376, "3S BMS (protection board)", size=16, weight="bold", anchor="middle", fill="#fff")
    s.text(400, 396, "balance wires to each group: B0, B1, B2, B3", size=12, anchor="middle", fill="#fff")
    s.path("M90,268 L60,268 L60,380 L220,380", stroke=BLACK, sw=3)
    s.text(55, 330, "B–", size=12, anchor="end")
    for k, x in enumerate((270, 480)):
        s.line(x, 290, x, 350, stroke=ORANGE, sw=2)
    s.text(270, 330, "B1", size=12, anchor="end")
    s.text(480, 330, "B2", size=12, anchor="end")
    s.path("M664,106 L720,106 L720,350", stroke=RED, sw=3)
    s.text(728, 230, "B+ / P+", size=12, fill=RED)
    s.text(400, 440, "Output from the BMS: 9–12.6 V. Match cells by capacity, all at the same voltage before joining.", size=13, anchor="middle")
    s.text(400, 460, "3S × 3P = 9 cells. Capacity = 3 × one cell's mAh (e.g. 3 × 2,000 = 6,000 mAh).", size=13, anchor="middle")
    s.save(OUT / "salvaged-pack.svg")


def charging():
    s = SVG(800, 420, "Charging a 12 V lead-acid battery: bulk, absorption, float")
    x0, y0, w, h = 90, 70, 640, 260
    s.line(x0, y0 + h, x0 + w, y0 + h, stroke=INK, sw=2)
    s.line(x0, y0, x0, y0 + h, stroke=INK, sw=2)
    s.text(x0 + w / 2, y0 + h + 40, "time →", size=14, anchor="middle")

    def vy(v):
        return y0 + h - (v - 11.5) / (15 - 11.5) * h
    for v in (12, 13, 14, 15):
        s.line(x0 - 6, vy(v), x0 + w, vy(v), stroke="#ddd", sw=1)
        s.text(x0 - 10, vy(v) + 5, f"{v} V", size=12, anchor="end")
    s.rect(x0, y0, 220, h, fill="#fdebd0aa")
    s.rect(x0 + 220, y0, 200, h, fill="#d6eaf8aa")
    s.rect(x0 + 420, y0, 220, h, fill="#d5f5e3aa")
    s.text(x0 + 110, y0 + 22, "1. BULK", size=15, weight="bold", anchor="middle")
    s.text(x0 + 110, y0 + 40, "full current, voltage rises", size=12, anchor="middle")
    s.text(x0 + 320, y0 + 22, "2. ABSORPTION", size=15, weight="bold", anchor="middle")
    s.text(x0 + 320, y0 + 40, "hold 14.4 V, current falls", size=12, anchor="middle")
    s.text(x0 + 530, y0 + 22, "3. FLOAT", size=15, weight="bold", anchor="middle")
    s.text(x0 + 530, y0 + 40, "13.5 V keeps it topped up", size=12, anchor="middle")
    s.path(f"M{x0},{vy(12.0)} C{x0 + 120},{vy(12.9)} {x0 + 180},{vy(13.8)} {x0 + 220},{vy(14.4)} L{x0 + 420},{vy(14.4)} L{x0 + 440},{vy(13.5)} L{x0 + w},{vy(13.5)}", stroke=RED, sw=4)
    s.text(x0 + 230, vy(14.4) - 10, "voltage", size=13, fill=RED, weight="bold")
    s.path(f"M{x0},{vy(13.2)} L{x0 + 220},{vy(13.2)} C{x0 + 280},{vy(12.2)} {x0 + 360},{vy(11.8)} {x0 + 420},{vy(11.7)} L{x0 + w},{vy(11.6)}", stroke=BLUE, sw=4, )
    s.text(x0 + 20, vy(13.2) - 10, "current (amps)", size=13, fill=BLUE, weight="bold")
    s.text(400, 400, "Lithium (LiFePO4): bulk to 14.2–14.6 V, short absorption, then stop or float at 13.5 V.", size=13, anchor="middle")
    s.save(OUT / "charging.svg")


for fn in (series_parallel, power_box, salvaged_pack, charging):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
