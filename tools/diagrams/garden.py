"""Diagrams for content/survival/growing-food.md.  python3 tools/diagrams/garden.py"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE, YELLOW  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "garden"
OUT.mkdir(parents=True, exist_ok=True)
SOIL, SOIL_D, WOOD, LEAF, LEAF_D = "#7a5534", "#5c3d22", "#c99a5b", "#5f9e4a", "#3f7a33"


def plant(s, x, y, h=30, kind="leafy"):
    s.line(x, y, x, y - h, stroke=LEAF_D, sw=3)
    if kind == "leafy":
        for k, side in enumerate((-1, 1, -1, 1)):
            s.ellipse(x + side * 9, y - h * (0.3 + k * 0.18), 10, 5, fill=LEAF, stroke=LEAF_D, sw=1, rot=side * -30)
    elif kind == "corn":
        s.line(x, y, x, y - h, stroke=LEAF_D, sw=4)
        for k in range(4):
            side = -1 if k % 2 else 1
            s.path(f"M{x},{y - h * (0.2 + k * 0.2)} q{side * 18},-6 {side * 26},6", stroke=LEAF, sw=4)
        s.ellipse(x + 6, y - h * 0.55, 4, 10, fill=YELLOW, stroke="#b8960c", sw=1)
    else:  # sprout
        s.ellipse(x - 5, y - h, 6, 3, fill=LEAF, rot=-20)
        s.ellipse(x + 5, y - h, 6, 3, fill=LEAF, rot=20)


def raised_bed():
    s = SVG(780, 420, "Raised bed: the easiest way to grow a lot in a small space")
    s.path("M120,250 L520,250 L620,180 L220,180 Z", fill=SOIL, stroke=INK)
    s.path("M120,250 L520,250 L520,300 L120,300 Z", fill=WOOD, stroke=INK)
    s.path("M520,250 L620,180 L620,230 L520,300 Z", fill="#b5874d", stroke=INK)
    for x, y in ((180, 235), (260, 225), (340, 215), (420, 205), (500, 195), (230, 205), (310, 195), (390, 188), (470, 182)):
        plant(s, x, y, 26)
    s.text(320, 330, "1.2 m (4 ft) wide — reach the middle from either side", size=14, anchor="middle")
    s.text(600, 270, "any length", size=14)
    s.text(40, 60, "• Boards, logs, stones or bricks, 20–30 cm (8–12 in) high", size=15)
    s.text(40, 84, "• Fill: half topsoil, half compost (or layers: cardboard, branches, leaves, manure, soil)", size=15)
    s.text(40, 108, "• Never walk on the bed — the soil stays loose and roots grow deep", size=15)
    s.text(40, 132, "• Paths between beds 45–60 cm (18–24 in); mulch them", size=15)
    s.text(40, 380, "No wood? Just dig 'double-dug' beds: loosen the soil two spade-depths deep, mix in compost,", size=14, fill=MUTED)
    s.text(40, 400, "and mound it into a bed with a flat top. Same rules: don't step on it.", size=14, fill=MUTED)
    s.save(OUT / "raised-bed.svg")


def frost_calendar():
    s = SVG(800, 440, "When to plant: count weeks from your last spring frost")
    x0, x1, y = 60, 760, 80
    weeks = list(range(-10, 15, 2))
    xs = lambda w: x0 + (w + 10) / 24 * (x1 - x0)
    s.line(x0, y, x1, y, stroke=INK, sw=2)
    for w in weeks:
        s.line(xs(w), y - 6, xs(w), y + 6, stroke=INK, sw=2)
        s.text(xs(w), y - 12, f"{w:+d}" if w else "0", size=12, anchor="middle")
    s.line(xs(0), y - 25, xs(0), 410, stroke=BLUE, sw=2, dash="6,5")
    s.text(xs(0), y + 30, "LAST FROST", size=13, anchor="middle", weight="bold", fill=BLUE, halo=True)
    s.text(x0, y - 30, "weeks before ←", size=12, fill=MUTED)
    s.text(x1, y - 30, "→ weeks after", size=12, fill=MUTED, anchor="end")
    rows = [("Start indoors: tomatoes, peppers, eggplant", -10, -6, ORANGE),
            ("Start indoors: cabbage, broccoli, onions", -8, -4, ORANGE),
            ("Sow outside: peas, spinach, lettuce, radish, onion sets", -6, -1, GREEN),
            ("Plant outside: potatoes, carrots, beets, cabbage plants", -4, 1, GREEN),
            ("After frost: beans, corn, squash, cucumbers", 1, 6, RED),
            ("Transplant: tomatoes, peppers (soil warm)", 2, 6, RED),
            ("Sow again for autumn: carrots, beets, kale, lettuce", 8, 14, GREEN)]
    for i, (label, a, b, col) in enumerate(rows):
        yy = 140 + i * 38
        s.rect(xs(a), yy - 14, xs(b) - xs(a), 20, fill=col, rx=10)
        tx = xs(b) + 8 if xs(b) < 520 else xs(a) - 8
        s.text(tx, yy + 1, label, size=13, anchor="start" if xs(b) < 520 else "end", halo=True)
    s.text(400, 428, "Don't know your frost date? Plant warm crops when oak leaves are the size of a squirrel's ear and nights stay above 10 °C (50 °F).",
           size=12, anchor="middle", fill=MUTED)
    s.save(OUT / "frost-calendar.svg")


def seed_starting():
    s = SVG(780, 330, "Starting seeds")
    steps = [("Fill", "trays or cups with\nmoist seed mix\n(holes in bottom)"), ("Sow", "2–3 seeds per cup,\ndepth = 2–3× seed size"),
             ("Cover & warm", "plastic over the top,\nwarm spot, keep moist"), ("Light", "uncover at sprouting;\nvery bright window\nor lamp 5 cm above"),
             ("Harden off", "1–2 weeks: outside a\nfew hours more each\nday before planting")]
    for i, (t, sub) in enumerate(steps):
        x = 30 + i * 150
        s.badge(x + 60, 70, i + 1, fill=GREEN)
        s.path(f"M{x + 25},140 L{x + 95},140 L{x + 88},190 L{x + 32},190 Z", fill="#c46d3b", stroke=INK)
        s.rect(x + 28, 140, 64, 10, fill=SOIL)
        if i >= 1:
            for k in range(3):
                s.circle(x + 42 + k * 18, 144, 2.5, fill="#f4e3a1")
        if i == 2:
            s.path(f"M{x + 20},140 Q{x + 60},95 {x + 100},140", fill="#cfe9f799", stroke="#7aa7c7")
        if i >= 3:
            plant(s, x + 60, 140, 26 if i == 3 else 40)
        if i == 3:
            s.rect(x + 30, 90, 60, 8, fill=YELLOW, stroke=INK, rx=3)
        if i == 4:
            s.circle(x + 105, 100, 12, fill=YELLOW)
        s.text(x + 60, 220, t, size=15, weight="bold", anchor="middle")
        s.text(x + 60, 242, sub, size=12, anchor="middle", fill=MUTED)
    s.save(OUT / "seed-starting.svg")


def square_foot():
    s = SVG(780, 400, "How many plants per square: 30 cm (1 ft) grid")
    cells = [("1", "tomato, pepper,\ncabbage, broccoli"), ("4", "lettuce, chard,\nmarigold, basil"), ("9", "bush beans,\nspinach, beets"),
             ("16", "carrots, radish,\nonions"), ("½", "squash, melon: 1 plant\nper 2–3 squares"), ("8", "peas, pole beans\n(along a trellis)")]
    for i, (n, label) in enumerate(cells):
        col, row = i % 3, i // 3
        x, y = 40 + col * 245, 60 + row * 170
        s.rect(x, y, 120, 120, fill=SOIL, stroke=INK)
        try:
            k = int(n)
        except ValueError:
            k = 1
        g = int(math.sqrt(k)) if k in (1, 4, 9, 16) else (2 if k == 8 else 1)
        if k == 8:
            for j in range(8):
                plant(s, x + 15 + (j % 4) * 30, y + 50 + (j // 4) * 55, 22, "sprout")
        else:
            for a in range(g):
                for b in range(g):
                    plant(s, x + (a + 0.5) * 120 / g, y + (b + 0.5) * 120 / g + 10, 16 if g > 2 else 28, "sprout" if g > 2 else "leafy")
        s.text(x + 130, y + 30, n, size=26, weight="bold", fill=GREEN)  # count per square
        s.text(x + 130, y + 55, label, size=13)
    s.save(OUT / "square-foot.svg")


def compost():
    s = SVG(780, 400, "Building a compost pile")
    layers = [("brown: dry leaves, straw, cardboard", "#b89566"), ("green: kitchen scraps, grass, manure", "#6a9e3f"),
              ("brown", "#b89566"), ("thin layer of soil", SOIL), ("green", "#6a9e3f"), ("brown", "#b89566"),
              ("coarse twigs at the bottom for air", "#8a6a3a")][::-1]
    for i, (label, col) in enumerate(layers):
        y = 330 - i * 38
        s.path(f"M{100 + i * 14},{y} L{380 - i * 14},{y} L{368 - i * 14},{y - 38} L{112 + i * 14},{y - 38} Z", fill=col, stroke=INK, sw=1)
        s.text(410, y - 14, label, size=13)
    s.text(40, 60, "About 3 parts brown to 1 part green. Moist like a wrung-out sponge.", size=15, weight="bold")
    s.text(40, 360, "Turn it every 1–2 weeks: hot compost is ready in 2–3 months, an untouched pile in about a year.", size=14)
    s.text(40, 382, "Don't add meat, fat, bones, sick plants, or dog/cat waste.", size=14, fill=RED)
    s.save(OUT / "compost.svg")


def three_sisters():
    s = SVG(780, 360, "Three sisters: corn, beans and squash together")
    s.ellipse(300, 290, 230, 40, fill=SOIL, stroke=INK)
    for x in (230, 300, 370):
        plant(s, x, 285, 170, "corn")
        s.path(f"M{x + 6},280 Q{x - 14},230 {x + 4},200 Q{x - 14},160 {x + 4},130", stroke="#2f7a2a", sw=2.5)
        for k in range(3):
            s.ellipse(x - 6, 250 - k * 45, 7, 3, fill="#4c8c3a", rot=40)
    for x, y in ((120, 300), (480, 300)):
        s.ellipse(x, y - 10, 40, 18, fill="#4c8c3a", stroke=LEAF_D)
        s.circle(x + 20, y, 14, fill=ORANGE, stroke="#a0520f")
    s.text(560, 120, "Corn: a pole for the beans", size=14, weight="bold")
    s.text(560, 160, "Beans: climb the corn and", size=14, weight="bold")
    s.text(560, 178, "add nitrogen to the soil", size=14)
    s.text(560, 218, "Squash: big leaves shade out", size=14, weight="bold")
    s.text(560, 236, "weeds and keep soil moist", size=14)
    s.text(40, 345, "Plant corn first (4 seeds per mound); when it's 15 cm tall add 4 bean seeds around it; squash between mounds.", size=13, fill=MUTED)
    s.save(OUT / "three-sisters.svg")


def seed_saving():
    s = SVG(780, 330, "Saving seeds for next year")
    cols = [("Dry seeds", "beans, peas, corn, lettuce,\nonions, herbs", ["Let pods/heads dry on the", "plant until brown and rattly.", "Shell, dry 1–2 more weeks."]),
            ("Wet seeds", "tomatoes, cucumbers,\nmelons, squash", ["Scoop seeds from fully ripe", "fruit. Tomatoes: ferment in a", "jar of water 3 days, rinse, dry."]),
            ("Storage", "every seed", ["Bone dry, in paper then a jar,", "cool and dark. Label with name", "and year. Most last 3–5 years."])]
    for i, (t, sub, lines) in enumerate(cols):
        x = 30 + i * 250
        s.rect(x, 60, 230, 240, fill="#fff", stroke=GREEN, sw=2, rx=12)
        s.text(x + 115, 90, t, size=17, weight="bold", anchor="middle", fill=GREEN)
        s.text(x + 115, 112, sub, size=12, anchor="middle", fill=MUTED)
        for k, l in enumerate(lines):
            s.text(x + 14, 190 + k * 22, l, size=13)
        if i == 0:
            s.path(f"M{x + 80},150 q35,-20 70,0 q-35,20 -70,0 Z", fill="#c9b27a", stroke=INK)
        elif i == 1:
            s.circle(x + 115, 150, 22, fill="#d6361f", stroke=INK)
        else:
            s.rect(x + 95, 130, 40, 40, fill="#d8ecff", stroke=INK, rx=6)
    s.text(390, 320, "Save seed only from open-pollinated (heirloom) plants — hybrid (F1) seeds don't grow true.", size=13, anchor="middle", weight="bold")
    s.save(OUT / "seed-saving.svg")


def olla():
    s = SVG(780, 330, "Watering with less water: mulch and buried clay pots (ollas)")
    s.rect(40, 170, 700, 140, fill=SOIL, stroke="none")
    s.rect(40, 160, 700, 14, fill="#c9a86a")
    s.text(600, 155, "mulch 5–10 cm", size=13)
    s.path("M300,175 Q260,230 300,290 Q350,320 400,290 Q440,230 400,175 Z", fill="#c46d3b", stroke=INK)
    s.rect(330, 150, 40, 28, fill="#c46d3b", stroke=INK)
    s.rect(326, 146, 48, 8, fill="#8a4a25", stroke=INK)
    for k in range(10):
        a = k / 10 * 2 * math.pi
        s.circle(350 + 70 * math.cos(a), 235 + 50 * math.sin(a), 3, fill=BLUE)
    for x in (220, 480, 260, 440):
        plant(s, x, 160, 40)
    s.text(40, 60, "An unglazed clay pot buried to its neck and filled with water seeps it slowly to the roots:", size=14)
    s.text(40, 82, "uses up to 70% less water than watering on top. Refill every few days. Plant within 30–45 cm.", size=14)
    s.text(40, 110, "Mulch (straw, leaves, wood chips) keeps soil moist, cool, and weed-free.", size=14, weight="bold")
    s.save(OUT / "olla.svg")


for fn in (raised_bed, frost_calendar, seed_starting, square_foot, compost, three_sisters, seed_saving, olla):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
