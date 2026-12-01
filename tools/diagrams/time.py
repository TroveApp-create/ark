"""Diagrams for content/home/telling-time.md.  python3 tools/diagrams/time.py"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE, YELLOW, SKIN  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "time"
OUT.mkdir(parents=True, exist_ok=True)


def clock_face(s, cx, cy, r, hour, minute, labels=True):
    s.circle(cx, cy, r, fill="#fff", stroke=INK, sw=4)
    for m in range(60):
        a = math.radians(m * 6 - 90)
        r1 = r - (14 if m % 5 == 0 else 7)
        s.line(cx + r1 * math.cos(a), cy + r1 * math.sin(a), cx + (r - 3) * math.cos(a), cy + (r - 3) * math.sin(a),
               stroke=INK, sw=3 if m % 5 == 0 else 1)
    if labels:
        for h in range(1, 13):
            a = math.radians(h * 30 - 90)
            s.text(cx + (r - 32) * math.cos(a), cy + (r - 32) * math.sin(a) + 7, str(h), size=20, weight="bold", anchor="middle")
    ah = math.radians((hour % 12 + minute / 60) * 30 - 90)
    am = math.radians(minute * 6 - 90)
    s.line(cx, cy, cx + r * 0.5 * math.cos(ah), cy + r * 0.5 * math.sin(ah), stroke=RED, sw=9)
    s.line(cx, cy, cx + r * 0.82 * math.cos(am), cy + r * 0.82 * math.sin(am), stroke=BLUE, sw=5)
    s.circle(cx, cy, 7, fill=INK)


def analog():
    s = SVG(800, 470, "Reading a clock with hands")
    clock_face(s, 220, 250, 170, 3, 40)
    for m in (0, 15, 30, 45):
        a = math.radians(m * 6 - 90)
        s.text(220 + 196 * math.cos(a), 250 + 196 * math.sin(a) + 5, f":{m:02d}", size=13, anchor="middle", fill=BLUE, weight="bold")
    lx = 450
    s.text(lx, 100, "SHORT hand = HOUR", size=18, weight="bold", fill=RED)
    s.text(lx, 122, "Read the number it has just passed:", size=13)
    s.text(lx, 140, "here it is past 3, so the hour is 3.", size=13)
    s.text(lx, 185, "LONG hand = MINUTES", size=18, weight="bold", fill=BLUE)
    s.text(lx, 207, "Each number = 5 minutes.", size=13)
    s.text(lx, 225, "Pointing at 8 → 8 × 5 = 40 minutes.", size=13)
    s.text(lx, 275, "Time: 3:40", size=26, weight="bold")
    s.text(lx, 300, "(\"twenty to four\")", size=14, fill=MUTED)
    s.text(lx, 345, "Long hand at 12 → o'clock (3:00)", size=13)
    s.text(lx, 365, "at 3 → quarter past (3:15)", size=13)
    s.text(lx, 385, "at 6 → half past (3:30)", size=13)
    s.text(lx, 405, "at 9 → quarter to the next hour (3:45)", size=13)
    s.text(lx, 440, "A thin third hand counts seconds.", size=13, fill=MUTED)
    s.save(OUT / "analog.svg")


def sundial():
    s = SVG(800, 470, "Shadow stick and a simple equatorial sundial")
    # shadow stick
    gy = 330
    s.ellipse(190, gy, 160, 40, fill="#d9c49f")
    s.line(190, gy, 190, gy - 120, stroke="#8b5a2b", sw=6)
    pts = [(80, gy + 6), (120, gy - 10), (170, gy - 18), (215, gy - 18), (262, gy - 10), (300, gy + 6)]
    for k, (x, y) in enumerate(pts):
        s.line(190, gy, x, y, stroke=MUTED, sw=2, dash="4,3")
        s.circle(x, y, 5, fill=ORANGE if k != 2 else RED)
    s.text(190, 90, "SHADOW STICK", size=16, weight="bold", anchor="middle")
    s.text(190, 112, "Mark the shadow tip every 30–60 min.", size=12, anchor="middle")
    s.text(190, 128, "The SHORTEST shadow = local noon,", size=12, anchor="middle", weight="bold")
    s.text(190, 144, "and it points north (northern", size=12, anchor="middle")
    s.text(190, 160, "hemisphere, outside the tropics).", size=12, anchor="middle")
    s.text(190, gy + 70, "first and last marks: a west–east line", size=12, anchor="middle")
    # equatorial dial
    cx, cy = 590, 270
    s.text(cx, 90, "EQUATORIAL SUNDIAL", size=16, weight="bold", anchor="middle")
    s.ellipse(cx, cy, 130, 62, fill="#fff", stroke=INK, sw=3, rot=0)
    for h in range(6, 19):
        a = math.radians((h - 12) * 15 + 90)
        x, y = cx - 120 * math.cos(a), cy + 56 * math.sin(a)
        s.line(cx, cy, x, y, stroke=MUTED, sw=1)
        if h % 2 == 0:
            s.text(cx - 140 * math.cos(a), cy + 68 * math.sin(a) + 5, str(h), size=12, anchor="middle")
    s.line(cx + 30, cy + 110, cx - 30, cy - 110, stroke=RED, sw=5)
    s.text(cx + 40, cy - 100, "rod points at the North Star", size=12, fill=RED)
    s.text(cx + 40, cy - 84, "(rod angle to ground = latitude)", size=12, fill=RED)
    s.text(cx, cy + 135, "Dial plate square to the rod; hour lines", size=12, anchor="middle")
    s.text(cx, cy + 151, "every 15° (equal spacing). Shadow of the rod", size=12, anchor="middle")
    s.text(cx, cy + 167, "falls on the top in summer, underneath in winter.", size=12, anchor="middle")
    s.save(OUT / "sundial.svg")


def hand():
    s = SVG(800, 400, "How long until sunset? Count finger widths")
    gy = 320
    s.rect(30, gy, 740, 60, fill="#cfe3c0")
    s.line(30, gy, 770, gy, stroke=INK, sw=2)
    s.circle(560, gy - 150, 24, fill=YELLOW, stroke=ORANGE, sw=3)
    for k in range(4):
        y = gy - 22 - k * 34
        s.rect(500, y - 14, 120, 30, fill=SKIN, stroke=INK, rx=14)
    s.rect(610, gy - 150, 40, 150, fill=SKIN, stroke=INK, rx=16)
    s.text(470, gy - 70, "4 fingers", size=14, anchor="end", weight="bold")
    s.text(470, gy - 50, "≈ 1 hour", size=14, anchor="end", weight="bold")
    lx = 40
    s.text(lx, 90, "Hold your arm straight out, hand flat,", size=14)
    s.text(lx, 110, "bottom finger on the horizon.", size=14)
    s.text(lx, 140, "Each finger ≈ 15 minutes of sun left.", size=15, weight="bold", fill=ORANGE)
    s.text(lx, 160, "Stack hands to the sun's bottom edge.", size=14)
    s.text(lx, 200, "Works the same in the morning (time since sunrise).", size=13, fill=MUTED)
    s.text(lx, 218, "Least accurate far north or south, where the sun", size=13, fill=MUTED)
    s.text(lx, 236, "sets at a slant: treat it as a rough guide.", size=13, fill=MUTED)
    s.save(OUT / "hand.svg")


def star_clock():
    s = SVG(800, 470, "Night clock: the Big Dipper turns around the North Star")
    cx, cy, r = 250, 265, 150
    s.rect(40, 50, 420, 410, fill="#13233f", rx=12)
    s.circle(cx, cy, r, fill="none", stroke="#556", sw=1)
    for h in range(1, 13):
        a = math.radians(h * 30 - 90)
        s.text(cx + (r + 14) * math.cos(a), cy + (r + 14) * math.sin(a) + 5, str(h), size=13, anchor="middle", fill="#9ab")
    s.circle(cx, cy, 6, fill="#fff")
    s.text(cx + 12, cy + 22, "Polaris", size=12, fill="#fff")
    # Dipper with pointers at H≈2 (60° clockwise from top)
    a = math.radians(60 - 90)
    d1 = (cx + 80 * math.cos(a), cy + 80 * math.sin(a))
    d2 = (cx + 112 * math.cos(a + 0.05), cy + 112 * math.sin(a + 0.05))
    s.line(cx, cy, d1[0], d1[1], stroke="#f1c40f", sw=2, dash="5,4")
    stars = [d1, d2, (d2[0] + 25, d2[1] + 22), (d1[0] + 27, d1[1] + 25), (d1[0] + 50, d1[1] + 45), (d1[0] + 72, d1[1] + 52), (d1[0] + 94, d1[1] + 70)]
    for k, (x, y) in enumerate(stars):
        s.circle(x, y, 5 if k < 2 else 4, fill="#fff")
    s.path(" ".join(f"{'M' if k == 0 else 'L'}{x:.0f},{y:.0f}" for k, (x, y) in enumerate([stars[0], stars[1], stars[2], stars[3], stars[0]])), stroke="#89a", sw=1)
    s.path(f"M{stars[3][0]:.0f},{stars[3][1]:.0f} L{stars[4][0]:.0f},{stars[4][1]:.0f} L{stars[5][0]:.0f},{stars[5][1]:.0f} L{stars[6][0]:.0f},{stars[6][1]:.0f}", stroke="#89a", sw=1)
    s.text(cx, 76, "facing north; hour hand = Polaris → pointer stars", size=12, anchor="middle", fill="#fff")
    s.text(cx + 120, 452, "Here the 'hand' reads about 2", size=13, anchor="middle", fill="#f1c40f", weight="bold")
    lx = 490
    s.text(lx, 100, "1. Read the 'hour' H (with", size=14)
    s.text(lx, 120, "    fractions) on an imaginary", size=14)
    s.text(lx, 140, "    clock centered on Polaris.", size=14)
    s.text(lx, 170, "2. M = months since Jan 1", size=14)
    s.text(lx, 190, "    (e.g. mid-April = 3.5).", size=14)
    s.text(lx, 225, "3. Time = 28.4 − 2 × (H + M)", size=15, weight="bold", fill=BLUE)
    s.text(lx, 247, "    If over 24, subtract 24;", size=14)
    s.text(lx, 267, "    if below 0, add 24.", size=14)
    s.text(lx, 300, "Example: late January (M = 1.7),", size=13, fill=MUTED)
    s.text(lx, 318, "H = 2: 28.4 − 2 × 3.7 = 21.0", size=13, fill=MUTED)
    s.text(lx, 336, "→ about 9 pm", size=13, fill=MUTED)
    s.text(lx, 370, "Gives standard time (± 30 min).", size=13)
    s.text(lx, 390, "Add 1 hour for daylight saving.", size=13)
    s.save(OUT / "star-clock.svg")


for fn in (analog, sundial, hand, star_clock):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
