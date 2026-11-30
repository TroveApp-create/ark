"""Diagrams for content/medical/common-illnesses.md.  python3 tools/diagrams/illness.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, YELLOW, GREEN, BLUE, SKIN, CLOTH  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "medical"
OUT.mkdir(parents=True, exist_ok=True)


def thermometer():
    s = SVG(760, 600, "Reading a temperature")
    zones = [  # (from °C, to °C, color, label, advice)
        (34, 35, BLUE, "Below 35 °C (95 °F): TOO COLD", "Hypothermia — warm them now"),
        (35, 37.6, GREEN, "36.1–37.5 °C (97–99.5 °F): normal", "Healthy range"),
        (37.6, 38, YELLOW, "37.6–37.9 °C (99.7–100.2 °F): warm", "Watch, give fluids"),
        (38, 39.5, ORANGE, "38–39.4 °C (100.4–103 °F): FEVER", "Fluids, rest, fever medicine"),
        (39.5, 41, "#e4572e", "39.5–40.9 °C (103–105.6 °F): HIGH FEVER", "Cool them, get help if possible"),
        (41, 42, RED, "41 °C (105.8 °F) and up: DANGER", "Cool immediately, emergency"),
    ]
    top, bottom, tmin, tmax = 70, 470, 34, 42
    y = lambda t: bottom - (t - tmin) / (tmax - tmin) * (bottom - top)
    s.rect(90, top - 10, 44, bottom - top + 20, fill="#fff", stroke=INK, sw=3, rx=22)
    for lo, hi, color, label, advice in zones:
        s.rect(100, y(hi), 24, y(lo) - y(hi), fill=color)
        mid = (y(lo) + y(hi)) / 2
        s.line(134, mid, 175, mid, stroke=color, sw=3)
        s.text(185, mid - 2, label, size=17, weight="bold", fill=INK)
        s.text(185, mid + 18, advice, size=15, fill=MUTED)
    s.circle(112, bottom + 32, 30, fill=RED, stroke=INK, sw=3)
    for t in range(34, 43):
        s.line(84, y(t), 92, y(t), sw=2)
        s.text(78, y(t) + 5, f"{t}°", size=13, anchor="end", fill=MUTED)
    s.text(380, 585, "Under the tongue or armpit (add 0.5 °C / 1 °F to armpit readings). Babies: armpit or rectal.",
           size=14, anchor="middle", fill=MUTED)
    s.save(OUT / "fever-thermometer.svg")


def breathing():
    s = SVG(760, 420, "Is the breathing too fast?")
    s.text(380, 62, "Count breaths for a FULL minute while the person is calm (watch the belly or chest rise).",
           size=15, anchor="middle", fill=MUTED)
    rows = [("Baby under 2 months", "30–60", 60), ("Baby 2–12 months", "25–50", 50),
            ("Child 1–5 years", "20–40", 40), ("Child 6–12 years", "18–30", 30), ("Teen / adult", "12–20", 25)]
    s.text(40, 100, "Age", size=16, weight="bold")
    s.text(330, 100, "Normal (per minute)", size=16, weight="bold")
    s.text(560, 100, "FAST = danger sign", size=16, weight="bold", fill=RED)
    for i, (age, normal, fast) in enumerate(rows):
        yy = 140 + i * 52
        s.rect(30, yy - 30, 700, 44, fill="#fff" if i % 2 else "#f4f1ea", rx=8)
        s.text(40, yy, age, size=17)
        s.rect(330, yy - 22, 150, 30, fill=GREEN, rx=15)
        s.text(405, yy, normal, size=17, weight="bold", anchor="middle", fill="#fff")
        s.rect(560, yy - 22, 150, 30, fill=RED, rx=15)
        s.text(635, yy, f"{fast} or more", size=17, weight="bold", anchor="middle", fill="#fff")
    s.text(380, 405, "Also dangerous: ribs sucking in with each breath, grunting, nostrils flaring, blue lips.",
           size=15, anchor="middle", weight="bold", fill=RED)
    s.save(OUT / "breathing-rates.svg")


def ors():
    s = SVG(760, 330, "Oral rehydration drink (saves lives in diarrhea)")
    # jug
    s.path("M70,110 L190,110 L180,270 L80,270 Z", fill="#d6ecff", stroke=INK)
    s.path("M190,140 Q225,150 205,200 L185,210", stroke=INK)
    s.text(130, 200, "1 liter", size=20, weight="bold", anchor="middle")
    s.text(130, 222, "clean water", size=14, anchor="middle")
    s.text(130, 300, "boiled & cooled", size=14, anchor="middle", fill=MUTED)
    s.text(250, 200, "+", size=40, weight="bold", anchor="middle")
    for i in range(6):  # six teaspoons of sugar
        x = 300 + (i % 3) * 48
        yy = 150 + (i // 3) * 60
        s.ellipse(x, yy, 18, 11, fill="#fff", stroke=INK)
        s.ellipse(x, yy - 3, 14, 6, fill="#fafafa", stroke="#bbb", sw=1)
        s.line(x + 18, yy, x + 34, yy + 10, sw=4)
    s.text(348, 290, "6 level teaspoons SUGAR", size=15, weight="bold", anchor="middle")
    s.text(450, 200, "+", size=40, weight="bold", anchor="middle")
    s.ellipse(530, 175, 24, 14, fill="#fff", stroke=INK)
    s.path("M506,175 A24,14 0 0 1 530,161 L530,189 A24,14 0 0 1 506,175 Z", fill="#ddd", stroke="none")
    s.line(554, 175, 576, 188, sw=4)
    s.text(540, 290, "½ level teaspoon SALT", size=15, weight="bold", anchor="middle")
    s.text(620, 200, "=", size=40, weight="bold", anchor="middle")
    s.path("M660,130 L720,130 L712,250 L668,250 Z", fill="#e8f6ff", stroke=INK)
    s.text(690, 290, "Stir. Sip often.", size=15, weight="bold", anchor="middle")
    s.text(380, 70, "Taste: no saltier than tears. Too much salt is harmful — measure carefully.",
           size=15, anchor="middle", fill=RED)
    s.save(OUT / "ors-recipe.svg")


def dehydration():
    s = SVG(760, 470, "How dehydrated are they?")
    cols = [(40, GREEN, "Not dehydrated", ["Alert", "Normal eyes", "Drinks normally", "Pinched skin goes\nback at once", "Peeing normally"]),
            (290, ORANGE, "SOME dehydration", ["Restless, irritable", "Sunken eyes", "Thirsty, drinks\neagerly", "Skin goes back\nSLOWLY", "Dark, little pee"]),
            (540, RED, "SEVERE — emergency", ["Very sleepy, floppy", "Very sunken eyes", "Can't drink, or\ndrinks poorly", "Skin goes back VERY\nslowly (2+ seconds)", "Little or no pee"])]
    for x, color, head, lines in cols:
        s.rect(x, 60, 190, 290, fill="#fff", stroke=color, sw=4, rx=14)
        s.rect(x, 60, 190, 44, fill=color, rx=14)
        s.rect(x, 90, 190, 14, fill=color)
        s.text(x + 95, 89, head, size=16, weight="bold", anchor="middle", fill="#fff")
        yy = 136
        for t in lines:
            s.text(x + 14, yy, "•", size=15)
            s.text(x + 28, yy, t, size=15)
            yy += 30 + 19 * t.count("\n")
    s.text(40, 385, "Skin pinch test:", size=16, weight="bold")
    s.text(40, 408, "Pinch the skin of the belly (halfway between belly button and side) for one second, let go,",
           size=15, fill=MUTED)
    s.text(40, 428, "and watch how fast it flattens.", size=15, fill=MUTED)
    s.text(40, 455, "Some → oral rehydration drink.  Severe → drink in tiny sips nonstop, and get help.", size=15, weight="bold", fill=RED)
    s.save(OUT / "dehydration-signs.svg")


def top_figure(s, x, y, pose):
    """Person seen from above, head at (x,y), body pointing right."""
    if pose == "back":
        s.rect(x + 20, y - 26, 110, 52, fill=CLOTH, stroke=INK, rx=18)
        s.line(x + 130, y - 14, x + 230, y - 16, stroke="#3d3d3d", sw=14)
        s.line(x + 130, y + 14, x + 230, y + 16, stroke="#3d3d3d", sw=14)
        s.line(x + 40, y - 26, x + 120, y - 44, stroke=SKIN, sw=11)
        s.line(x + 40, y + 26, x + 120, y + 44, stroke=SKIN, sw=11)
    s.circle(x, y, 22, fill=SKIN, stroke=INK)


def recovery():
    s = SVG(780, 620, "Recovery position (unconscious but breathing)")
    s.text(390, 62, "Keeps the airway open and lets vomit drain out. Check breathing every minute.",
           size=15, anchor="middle", fill=MUTED)
    # Panel 1: near arm out at right angle, palm up
    s.badge(40, 110, 1)
    s.text(65, 116, "Kneel beside them. Put the arm nearest you out at a right angle, palm up.", size=15)
    x, y = 120, 200
    s.rect(x + 20, y - 26, 110, 52, fill=CLOTH, stroke=INK, rx=18)
    s.line(x + 130, y - 14, x + 230, y - 16, stroke="#3d3d3d", sw=14)
    s.line(x + 130, y + 14, x + 230, y + 16, stroke="#3d3d3d", sw=14)
    s.line(x + 40, y - 26, x + 110, y - 44, stroke=SKIN, sw=11)
    s.line(x + 45, y + 26, x + 45, y + 95, stroke=SKIN, sw=11)  # near arm out
    s.line(x + 45, y + 95, x + 15, y + 95, stroke=SKIN, sw=11)   # forearm up
    s.circle(x, y, 22, fill=SKIN, stroke=INK)
    s.text(x + 300, y + 100, "you are here (kneeling)", size=14, fill=MUTED, italic=True)
    # Panel 2: far arm across chest, hand to cheek; far knee up
    s.badge(40, 330, 2)
    s.text(65, 336, "Bring the far arm across the chest; hold the back of their hand against their near cheek.", size=15)
    s.text(65, 356, "With your other hand, pull the far knee up so the foot is flat on the ground.", size=15)
    x, y = 120, 430
    s.rect(x + 20, y - 26, 110, 52, fill=CLOTH, stroke=INK, rx=18)
    s.line(x + 130, y + 14, x + 230, y + 16, stroke="#3d3d3d", sw=14)
    s.path(f"M{x + 130},{y - 14} L{x + 185},{y - 60} L{x + 230},{y - 18}", stroke="#3d3d3d", sw=14)  # far knee up
    s.path(f"M{x + 40},{y - 26} L{x + 70},{y + 5} L{x + 12},{y + 18}", stroke=SKIN, sw=11)       # far hand to near cheek
    s.line(x + 45, y + 26, x + 45, y + 95, stroke=SKIN, sw=11)
    s.circle(x, y, 22, fill=SKIN, stroke=INK)
    s.arrow(x + 250, y - 70, x + 250, y + 40, stroke=ORANGE, sw=4)
    s.text(x + 262, y - 20, "3. Pull the knee toward you —", size=15, weight="bold", fill=ORANGE)
    s.text(x + 262, y, "   they roll onto their side.", size=15, weight="bold", fill=ORANGE)
    # Panel 4 (final pose, side view)
    s.badge(40, 545, 4)
    s.text(65, 551, "Tilt the head back so the airway stays open. Bend the top leg at a right angle so they can't roll.", size=15)
    s.text(65, 573, "Keep them warm. If breathing stops, roll them onto their back and start CPR.", size=15, weight="bold", fill=RED)
    # small side view
    hx, hy = 600, 470
    s.text(hx + 55, hy - 30, "Final position", size=14, weight="bold", anchor="middle")
    s.line(hx - 60, hy + 40, hx + 170, hy + 40, stroke=MUTED, sw=2)
    s.circle(hx, hy + 6, 16, fill=SKIN, stroke=INK)
    s.rect(hx + 14, hy - 4, 80, 34, fill=CLOTH, stroke=INK, rx=14)
    s.path(f"M{hx + 94},{hy + 6} L{hx + 140},{hy - 10} L{hx + 150},{hy + 30}", stroke="#3d3d3d", sw=11)
    s.line(hx + 94, hy + 24, hx + 165, hy + 34, stroke="#3d3d3d", sw=11)
    s.save(OUT / "recovery-position.svg")


def glass_test():
    s = SVG(760, 340, "The glass test for a rash with fever")
    s.text(380, 62, "Press the side of a clear glass firmly against the spots and look through it.",
           size=15, anchor="middle", fill=MUTED)
    for x, fade, color, head, sub in [(60, True, GREEN, "Spots FADE under the glass", "Usually a less serious viral rash"),
                                      (420, False, RED, "Spots DO NOT fade", "EMERGENCY: possible meningitis or blood\ninfection. Antibiotics now if you have them.")]:
        s.rect(x, 90, 280, 160, fill="#f7d9c4", stroke=INK, rx=12)
        import random
        r = random.Random(3)
        spots = [(x + r.randint(20, 260), 100 + r.randint(10, 140)) for _ in range(22)]
        for px, py in spots:
            s.circle(px, py, 6, fill="#a3172d")
        s.circle(x + 140, 170, 62, fill="#ffffffaa", stroke="#7aa7c7", sw=6)
        for px, py in spots:
            if (px - (x + 140)) ** 2 + (py - 170) ** 2 < 56 ** 2:
                s.circle(px, py, 6, fill="#f0d3c2" if fade else "#a3172d")
        s.text(x + 140, 280, head, size=17, weight="bold", anchor="middle", fill=color)
        s.text(x + 140, 302, sub, size=14, anchor="middle", fill=MUTED)
    s.save(OUT / "glass-test.svg")


def pulse():
    s = SVG(760, 330, "Taking a pulse at the wrist")
    # forearm, palm up
    s.path("M60,170 Q60,120 120,118 L470,110 Q520,110 560,95 L640,90 Q690,95 690,140 Q690,190 640,195 L560,200 Q520,190 470,190 L120,205 Q60,210 60,170 Z",
           fill=SKIN, stroke=INK)
    s.line(470, 115, 470, 188, stroke="#d9a77a", sw=2)
    s.circle(440, 132, 9, fill=RED)
    s.text(380, 80, "thumb side", size=14, anchor="middle", fill=MUTED)
    s.arrow(380, 86, 410, 116, stroke=MUTED, sw=2)
    # two fingers
    s.rect(400, 120, 26, 70, fill="#e0b48c", stroke=INK, rx=12)
    s.rect(430, 122, 26, 70, fill="#e0b48c", stroke=INK, rx=12)
    s.circle(428, 128, 7, fill=RED)
    s.path("M470,60 l12,0 l6,-12 l8,24 l6,-12 l14,0", stroke=RED, sw=3)
    s.text(530, 64, "feel the beat here", size=14, fill=RED)
    s.text(60, 250, "• Two fingertips (not your thumb — it has its own pulse) in the groove on the thumb side of the wrist.", size=15)
    s.text(60, 274, "• Count beats for 30 seconds and double it.  Adults at rest: 60–100.  Children: 70–120.  Babies: 100–160.", size=15)
    s.text(60, 298, "• Can't find it? Use the neck, beside the windpipe under the jaw — one side only.", size=15)
    s.save(OUT / "pulse-check.svg")


def cellulitis():
    s = SVG(760, 340, "Is a skin infection spreading?")
    for x, hours, grow in [(60, "Now", 0), (420, "4–6 hours later", 1)]:
        s.path("M%d,240 Q%d,90 %d,80 Q%d,90 %d,240 Z" % (x + 20, x + 20, x + 140, x + 260, x + 260), fill=SKIN, stroke=INK)
        s.ellipse(x + 140, 165, 60 + grow * 30, 40 + grow * 22, fill="#e8786a88")
        s.ellipse(x + 140, 165, 60, 40, stroke=INK, sw=3)
        s.text(x + 140, 280, hours, size=17, weight="bold", anchor="middle")
    s.text(200, 165, "pen line", size=14, anchor="middle", fill=INK)
    s.text(560, 312, "Red past the line = spreading: needs antibiotics.", size=16, weight="bold", anchor="middle", fill=RED)
    s.text(200, 312, "Draw around the red edge with a pen.", size=16, anchor="middle")
    s.save(OUT / "cellulitis-line.svg")


for fn in (thermometer, breathing, ors, dehydration, recovery, glass_test, pulse, cellulitis):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
