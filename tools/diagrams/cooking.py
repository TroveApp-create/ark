"""Diagrams for content/survival/cooking.md.  python3 tools/diagrams/cooking.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, YELLOW, GREEN, BLUE  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "cooking"
OUT.mkdir(parents=True, exist_ok=True)
BRICK, METAL, FLAME, ASH, WOOD = "#b5563b", "#9aa3ab", "#f39c12", "#d9d4cc", "#8a5a2b"


def rocket_stove():
    s = SVG(780, 500, "Rocket stove: cooks with a handful of sticks")
    # cut-away: L-shaped chamber inside an insulated can
    s.rect(120, 110, 220, 300, fill=METAL, stroke=INK, rx=6)               # outer can
    s.rect(132, 122, 196, 276, fill=ASH, stroke="none")                    # insulation
    for i in range(40):
        s.circle(140 + (i * 37) % 180, 130 + (i * 53) % 260, 2.5, fill="#b9b2a6")
    s.rect(195, 110, 70, 230, fill="#2b2b2b", stroke=INK)                   # chimney
    s.rect(60, 300, 205, 70, fill="#2b2b2b", stroke=INK)                    # feed tunnel
    s.rect(60, 330, 120, 8, fill=METAL, stroke=INK, sw=1)                   # shelf
    for y in (318, 344):
        s.line(30, y, 190, y, stroke=WOOD, sw=8)
    s.path("M200,330 Q215,280 210,250 Q232,280 225,220 Q250,270 255,320 Z", fill=FLAME, stroke="none")
    s.path("M215,310 Q225,280 222,262 Q238,290 240,315 Z", fill=YELLOW, stroke="none")
    s.rect(160, 70, 140, 40, fill="#555", stroke=INK, rx=6)                 # pot
    s.line(140, 108, 320, 108, stroke=INK, sw=4)                            # pot stand
    for x in (180, 230, 280):
        s.arrow(x, 96, x, 60, stroke="#bbb", sw=2)
    s.arrow(110, 322, 150, 322, stroke=BLUE, sw=3)
    s.text(40, 395, "air in under the shelf", size=13, fill=BLUE)
    s.text(40, 290, "sticks in", size=13, fill=WOOD)
    s.text(350, 160, "← 2–3 cm gap under the pot", size=13, fill=MUTED)
    s.text(350, 255, "← insulation (ash, sand, perlite)", size=13, fill=MUTED)
    lines = ["How it works: the fire burns at the bottom of an",
             "insulated chimney, so it burns hot and clean, and",
             "all the heat goes straight up into the pot.",
             "",
             "Build: a big can (or bricks) with an L-shaped tube",
             "inside — stovepipe, smaller cans, or bricks. Fill",
             "around the tube with ash, sand or dry soil.",
             "Feed sticks in sideways; push them in as they burn.",
             "Uses about a quarter of the wood of an open fire."]
    for i, t in enumerate(lines):
        s.text(420, 310 + i * 20, t, size=14)
    s.save(OUT / "rocket-stove.svg")


def haybox():
    s = SVG(780, 380, "Hay-box (retained heat) cooker: saves most of your fuel")
    for i, (x, title) in enumerate([(40, "1. Boil 5–10 min"), (290, "2. Into the box, lid on"), (540, "3. Wait 2–4 hours")]):
        if i == 0:
            s.path("M80,250 Q120,210 100,180 Q140,210 130,160 Q170,220 160,250 Z", fill=FLAME)
            s.rect(70, 130, 110, 60, fill="#555", stroke=INK, rx=6)
            for xx in (95, 125, 155):
                s.arrow(xx, 125, xx, 95, stroke="#bbb", sw=2)
        else:
            s.rect(x, 110, 210, 170, fill="#e3c77a", stroke=INK, rx=8)
            for k in range(30):
                s.line(x + 10 + (k * 23) % 190, 118 + (k * 31) % 150, x + 22 + (k * 23) % 190, 124 + (k * 31) % 150, stroke="#b8963f", sw=2)
            s.rect(x + 55, 160, 100, 60, fill="#555", stroke=INK, rx=6)
            if i == 2:
                s.rect(x, 95, 210, 22, fill="#c9a84f", stroke=INK, rx=6)
                s.text(x + 105, 250, "still cooking", size=14, anchor="middle", weight="bold")
        s.text(x + 105, 315, title, size=16, weight="bold", anchor="middle")
    s.text(390, 350, "Box packed with hay, straw, blankets, sleeping bag or crumpled paper — no air gaps. Rice, beans, stews, porridge.",
           size=13, anchor="middle", fill=MUTED)
    s.save(OUT / "haybox.svg")


def solar_oven():
    s = SVG(780, 380, "Solar box oven: cooks with sunshine only")
    s.circle(700, 80, 34, fill=YELLOW, stroke=ORANGE)
    for k in range(5):
        s.line(640 - k * 40, 100 + k * 20, 430 - k * 40, 200 + k * 10, stroke=YELLOW, sw=3)
    s.path("M120,200 L420,200 L420,320 L120,320 Z", fill="#cfa36a", stroke=INK)
    s.path("M140,210 L400,210 L400,310 L140,310 Z", fill="#222", stroke=INK)
    s.rect(220, 255, 90, 45, fill="#111", stroke="#666", rx=5)
    s.path("M120,200 L420,200", stroke="#9fd3f0", sw=6)
    s.path("M120,200 L170,70 L470,70 L420,200 Z", fill="#e6e6e6", stroke=INK)
    s.text(300, 140, "foil reflector lid", size=14, anchor="middle")
    s.text(270, 345, "black inside · glass or clear plastic on top · dark pot with lid", size=14, anchor="middle", fill=MUTED)
    s.text(470, 230, "• Box inside a bigger box, newspaper between", size=14)
    s.text(470, 252, "• Reaches 90–150 °C (200–300 °F) in full sun", size=14)
    s.text(470, 274, "• Point at the sun; turn it every hour", size=14)
    s.text(470, 296, "• Rice 2 h, soaked beans 4–5 h, bread 2–3 h", size=14)
    s.save(OUT / "solar-oven.svg")


def dutch_oven():
    s = SVG(780, 340, "Dutch oven baking with coals (about 180 °C / 350 °F)")
    s.ellipse(240, 240, 150, 30, fill="#2b2b2b", stroke=INK)
    s.rect(90, 150, 300, 90, fill="#2b2b2b", stroke=INK)
    s.ellipse(240, 150, 160, 30, fill="#3d3d3d", stroke=INK)
    for k in range(16):
        s.circle(110 + (k % 8) * 37 + (k // 8) * 18, 140 + (k // 8) * 14, 9, fill="#e4572e", stroke="#7a2a1a")
    for k in range(8):
        s.circle(115 + k * 36, 285, 9, fill="#e4572e", stroke="#7a2a1a")
    s.text(240, 112, "2/3 of the coals on the lid", size=15, anchor="middle", weight="bold")
    s.text(240, 318, "1/3 underneath, in a ring (not in the middle)", size=15, anchor="middle", weight="bold")
    s.text(440, 160, "Count: double the oven's width in inches.", size=15)
    s.text(440, 184, "12-inch oven → 24 coals: 16 on top, 8 below.", size=15)
    s.text(440, 214, "Each extra 2 coals ≈ +15 °C (25 °F).", size=15)
    s.text(440, 244, "Turn the oven a quarter turn and the lid", size=15)
    s.text(440, 266, "the other way every 15 minutes.", size=15)
    s.save(OUT / "dutch-oven.svg")


def meat_temps():
    s = SVG(780, 400, "Cook meat until the inside reaches")
    rows = [("Chicken, turkey, any bird", "74 °C", "165 °F", RED),
            ("Ground or minced meat, sausages", "71 °C", "160 °F", ORANGE),
            ("Bear, wild boar, other wild pig, any meat-eater", "71 °C", "160 °F", ORANGE),
            ("Beef, pork, lamb, venison (whole pieces) + rest 3 min", "63 °C", "145 °F", "#c98a1a"),
            ("Fish", "63 °C", "145 °F", "#c98a1a"),
            ("Leftovers, reheated", "74 °C", "165 °F", RED)]
    for i, (what, c, f, col) in enumerate(rows):
        y = 85 + i * 46
        s.rect(30, y - 28, 720, 40, fill="#fff" if i % 2 else "#f4f1ea", rx=8)
        s.text(45, y, what, size=16)
        s.rect(560, y - 24, 85, 32, fill=col, rx=16)
        s.text(602, y - 2, c, size=16, weight="bold", anchor="middle", fill="#fff")
        s.text(690, y - 2, f, size=16, weight="bold", anchor="middle")
    s.text(40, 365, "No thermometer? Juices run clear (not pink), meat pulls easily from the bone, and fish flakes", size=14, fill=MUTED)
    s.text(40, 385, "and is opaque all the way through. Wild pig and bear: always cook well done (trichinella worms).", size=14, fill=MUTED)
    s.save(OUT / "meat-temperatures.svg")


def bread_steps():
    s = SVG(780, 330, "Bread in six steps")
    steps = [("Mix", "flour, water,\nsalt, yeast"), ("Knead", "10 min until\nsmooth & stretchy"), ("Rise", "covered, warm,\n1–2 h: doubles"),
             ("Shape", "punch down,\nform a loaf"), ("Rise again", "30–60 min"), ("Bake", "220 °C / 425 °F\n30–40 min")]
    for i, (t, sub) in enumerate(steps):
        x = 40 + i * 122
        s.badge(x + 50, 80, i + 1, fill=ORANGE)
        if i == 0:
            s.ellipse(x + 50, 170, 46, 22, fill="#e8d9b8", stroke=INK)
        elif i == 1:
            s.ellipse(x + 50, 175, 40, 26, fill="#f1e4c5", stroke=INK)
            s.path(f"M{x + 20},150 L{x + 45},165 M{x + 80},150 L{x + 55},165", stroke=INK, sw=6)
        elif i == 2:
            s.ellipse(x + 50, 168, 50, 36, fill="#f5ead0", stroke=INK)
        elif i == 3:
            s.rect(x + 12, 160, 76, 34, fill="#f1e4c5", stroke=INK, rx=17)
        elif i == 4:
            s.rect(x + 8, 150, 84, 46, fill="#f5ead0", stroke=INK, rx=23)
        else:
            s.rect(x + 8, 150, 84, 46, fill="#c98a4b", stroke=INK, rx=23)
            s.path(f"M{x + 25},160 l12,14 M{x + 45},158 l12,14 M{x + 65},160 l12,14", stroke="#8a5a2b", sw=3)
        s.text(x + 50, 235, t, size=16, weight="bold", anchor="middle")
        s.text(x + 50, 258, sub, size=13, anchor="middle", fill=MUTED)
        if i < 5:
            s.arrow(x + 98, 172, x + 118, 172, stroke=MUTED, sw=2)
    s.text(390, 318, "Done when the bottom sounds hollow when tapped.", size=15, anchor="middle", weight="bold")
    s.save(OUT / "bread-steps.svg")


def danger_zone():
    s = SVG(780, 300, "The food danger zone")
    s.rect(60, 70, 60, 200, fill="#fff", stroke=INK, rx=30)
    s.rect(70, 80, 40, 60, fill=RED)
    s.rect(70, 140, 40, 80, fill=ORANGE)
    s.rect(70, 220, 40, 40, fill=BLUE)
    s.text(140, 105, "Above 60 °C (140 °F): hot holding is safe", size=16, weight="bold", fill=RED)
    s.text(140, 175, "5–60 °C (40–140 °F): DANGER ZONE", size=17, weight="bold", fill=ORANGE)
    s.text(140, 198, "Germs double every 20 minutes. Max 2 hours (1 hour above 32 °C / 90 °F),", size=14)
    s.text(140, 218, "then eat it, chill it, or throw it out.", size=14)
    s.text(140, 250, "Below 5 °C (40 °F): cold storage slows germs", size=16, weight="bold", fill=BLUE)
    s.save(OUT / "danger-zone.svg")


for fn in (rocket_stove, haybox, solar_oven, dutch_oven, meat_temps, bread_steps, danger_zone):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
