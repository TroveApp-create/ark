"""Diagrams for content/build/building-a-basement.md and digging-holes.md.  python3 tools/diagrams/basement.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "basement"
OUT.mkdir(parents=True, exist_ok=True)
SOIL, SOIL2, GRAVEL, CONC, WOOD = "#b08a5a", "#c9a678", "#bdb6a8", "#c4c4c4", "#e3c08d"


def gravel(s, x, y, w, h):
    s.rect(x, y, w, h, fill=GRAVEL, stroke="none")
    import random
    r = random.Random(int(x * 7 + y))
    for _ in range(int(w * h / 90)):
        s.circle(round(x + 3 + r.random() * (w - 6), 1), round(y + 3 + r.random() * (h - 6), 1), 2.2, fill="#8d877b")


def section():
    s = SVG(800, 580, "Basement wall cross-section: keep the water out")
    gy = 120  # ground level
    s.rect(30, gy + 14, 740, 416, fill=SOIL)
    s.path(f"M30,{gy + 15} L410,{gy - 6} L410,{gy + 15} Z", fill=SOIL, stroke=SOIL, sw=1)
    s.path(f"M30,{gy + 14} L410,{gy - 6}", stroke=GREEN, sw=8)
    # backfill zone
    s.rect(330, gy + 6, 80, 354, fill=SOIL2)
    gravel(s, 350, gy + 60, 60, 300)
    # wall
    s.rect(410, gy - 40, 40, 400, fill=CONC, stroke=INK, sw=2)
    s.line(408, gy + 10, 408, gy + 360, stroke="#222", sw=4)
    # footing
    s.rect(380, gy + 360, 120, 40, fill=CONC, stroke=INK, sw=2)
    # drain pipe
    gravel(s, 300, gy + 340, 80, 60)
    s.circle(340, gy + 375, 14, fill="#333", stroke=INK)
    for k in range(4):
        s.circle(334 + k * 4, gy + 375, 1.6, fill="#fff")
    # slab
    gravel(s, 450, gy + 330, 300, 30)
    s.rect(450, gy + 300, 300, 30, fill=CONC, stroke=INK, sw=2)
    s.rect(450, gy + 330, 300, 3, fill="#2e86de")
    # floor joists on top
    s.rect(410, gy - 50, 340, 10, fill=WOOD, stroke=INK, sw=1)
    s.rect(410, gy - 58, 30, 8, fill=WOOD, stroke=INK, sw=1)
    # inside air
    s.rect(450, gy - 40, 320, 340, fill="#fffdf8")
    s.text(600, gy + 140, "BASEMENT", size=22, weight="bold", anchor="middle", fill=MUTED)
    # labels
    L = [(60, 90, "1. Ground slopes AWAY: 6 in drop in the first 10 ft", GREEN),
         (40, gy + 40, "2. Gutters + downspouts carry", INK), (40, gy + 58, "   roof water 10 ft away", INK),
         (40, gy + 110, "3. Clay cap on top of backfill", INK), (40, gy + 128, "   sheds surface water", INK),
         (40, gy + 190, "4. Free-draining gravel against", INK), (40, gy + 208, "   the wall (no clay)", INK),
         (40, gy + 260, "5. Waterproofing on the outside", INK), (40, gy + 278, "   of the wall (tar, membrane)", INK),
         (40, gy + 410, "6. Perforated drain pipe in gravel,", BLUE), (40, gy + 428, "   beside the footing, sloped to", BLUE),
         (40, gy + 446, "   daylight or a sump pit", BLUE)]
    for x, y, t, c in L:
        s.text(x, y, t, size=13, fill=c, weight="bold" if t[0].isdigit() else "normal", halo=True)
    s.text(520, gy + 393, "footing: twice the wall", size=12, halo=True)
    s.text(520, gy + 409, "width, below frost line", size=12, halo=True)
    s.text(470, gy + 290, "concrete floor slab", size=12)
    s.text(470, gy + 350, "plastic vapor barrier on gravel", size=12, fill="#fff")
    s.text(560, gy - 64, "house floor sits on the wall", size=12)
    s.save(OUT / "section.svg")


def excavation():
    s = SVG(800, 420, "Digging safely: never stand in a deep vertical-sided hole")
    # left: unsafe
    s.text(200, 70, "DANGER", size=20, weight="bold", anchor="middle", fill=RED)
    gy = 130
    s.rect(40, gy, 320, 190, fill=SOIL)
    s.rect(150, gy, 100, 170, fill="#fffdf8")
    s.path(f"M250,{gy} q30,50 0,110 l-30,0 z", fill=SOIL2, stroke=RED, sw=2)
    s.circle(185, gy + 115, 11, fill="#f2c9a0", stroke=INK)
    s.rect(176, gy + 126, 18, 44, fill="#5b7db1", stroke=INK, rx=4)
    s.text(200, gy + 220, "vertical walls deeper than", size=13, anchor="middle")
    s.text(200, gy + 238, "1.2–1.5 m (4–5 ft) can collapse", size=13, anchor="middle")
    s.text(200, gy + 256, "without warning. 1 m³ of soil", size=13, anchor="middle")
    s.text(200, gy + 274, "weighs about 1.5 tonnes.", size=13, anchor="middle", weight="bold", fill=RED)
    # right: safe slope
    s.text(600, 70, "SAFE: slope or bench the sides", size=18, weight="bold", anchor="middle", fill=GREEN)
    s.rect(410, gy, 360, 190, fill=SOIL)
    s.path(f"M415,{gy} L555,{gy + 140} L625,{gy + 140} L765,{gy} Z", fill="#fffdf8")
    s.path(f"M555,{gy + 140} L415,{gy} M625,{gy + 140} L765,{gy}", stroke=GREEN, sw=3)
    s.circle(590, gy + 100, 11, fill="#f2c9a0", stroke=INK)
    s.rect(581, gy + 111, 18, 29, fill="#5b7db1", stroke=INK, rx=4)
    s.text(520, gy + 40, "45°: 1 across", size=12, anchor="end", halo=True)
    s.text(520, gy + 56, "for every 1 down", size=12, anchor="end", halo=True)
    s.text(590, gy + 172, "sand, wet or loose soil: flatter (1.5 across : 1 down)", size=12, anchor="middle", fill="#fff")
    s.rect(410, gy - 22, 50, 20, fill=SOIL2, stroke=INK, sw=1)
    s.text(435, gy - 28, "spoil pile", size=11, anchor="middle")
    s.text(500, gy - 8, "≥ 0.6 m (2 ft) back from edge", size=11)
    s.text(590, gy + 220, "or: timber shoring, or a trench box", size=13, anchor="middle")
    s.text(590, gy + 238, "A ladder within reach. Never dig alone.", size=13, anchor="middle", weight="bold")
    s.text(590, gy + 256, "Stay out after rain, thaw, or if cracks appear.", size=13, anchor="middle")
    s.save(OUT / "excavation.svg")


def layout():
    s = SVG(800, 470, "Laying out square corners: batter boards and 3-4-5")
    for (x, y) in ((110, 90), (630, 90), (110, 330), (630, 330)):
        s.rect(x - 30, y - 6, 80, 12, fill=WOOD, stroke=INK, sw=1)
        s.rect(x - 30, y - 20, 8, 40, fill=WOOD, stroke=INK, sw=1)
        s.rect(x + 42, y - 20, 8, 40, fill=WOOD, stroke=INK, sw=1)
    s.line(60, 120, 740, 120, stroke=BLUE, sw=2)
    s.line(60, 300, 740, 300, stroke=BLUE, sw=2)
    s.line(140, 60, 140, 380, stroke=BLUE, sw=2)
    s.line(660, 60, 660, 380, stroke=BLUE, sw=2)
    s.text(400, 112, "string line = outside face of the wall", size=13, anchor="middle", fill=BLUE)
    s.line(140, 300, 660, 120, stroke=RED, sw=1.5, dash="6,5")
    s.line(140, 120, 660, 300, stroke=RED, sw=1.5, dash="6,5")
    s.text(400, 225, "diagonals equal = square", size=14, anchor="middle", fill=RED, weight="bold", halo=True)
    # 3-4-5 triangle at bottom-left corner
    s.path("M140,300 L140,240 L220,300", stroke=GREEN, sw=3)
    s.text(130, 275, "3", size=16, anchor="end", weight="bold", fill=GREEN)
    s.text(180, 318, "4", size=16, anchor="middle", weight="bold", fill=GREEN)
    s.text(188, 262, "5", size=16, weight="bold", fill=GREEN)
    s.text(400, 430, "Measure 3 along one string and 4 along the other: the distance between the marks is exactly 5", size=13, anchor="middle")
    s.text(400, 450, "when the corner is square. Use 6-8-10 or 9-12-15 (feet or meters) for more accuracy.", size=13, anchor="middle")
    s.text(400, 400, "Batter boards sit 1–2 m outside the dig, so the strings can be taken down and put back.", size=12, anchor="middle", fill=MUTED)
    s.save(OUT / "layout.svg")


def block_wall():
    s = SVG(800, 470, "Concrete block basement wall: reinforce and fill the cores")
    x0, y0, bw, bh = 120, 70, 100, 40
    for r in range(8):
        off = 0 if r % 2 == 0 else bw / 2
        for c in range(-1, 6):
            x = x0 + off + c * bw
            if x < x0 - 1 or x + bw > x0 + 5 * bw + 1:
                xa, xb = max(x, x0), min(x + bw, x0 + 5 * bw)
                if xb > xa:
                    s.rect(xa, y0 + r * bh, xb - xa, bh, fill=CONC, stroke=INK, sw=1.5)
                continue
            s.rect(x, y0 + r * bh, bw, bh, fill=CONC, stroke=INK, sw=1.5)
    for cx in (x0 + 25, x0 + 225, x0 + 425):
        s.rect(cx - 8, y0 - 20, 16, 8 * bh + 20, fill="#9aa3ab88")
        s.line(cx, y0 - 30, cx, y0 + 8 * bh + 30, stroke=RED, sw=4)
    s.rect(x0 - 30, y0 + 8 * bh, 5 * bw + 60, 40, fill="#aaa", stroke=INK, sw=2)
    s.line(x0 - 20, y0 + 8 * bh + 25, x0 + 5 * bw + 20, y0 + 8 * bh + 25, stroke=RED, sw=3)
    s.text(x0 + 250, y0 + 8 * bh + 58, "footing with 2 horizontal bars; vertical bars hook into it", size=12, anchor="middle")
    for r in (3, 7):
        s.line(x0, y0 + r * bh + 2, x0 + 5 * bw, y0 + r * bh + 2, stroke=ORANGE, sw=3, dash="8,4")
    lx = 660
    s.text(lx, 90, "Vertical steel", size=14, weight="bold", fill=RED)
    s.text(lx, 108, "(rebar, 12–16 mm)", size=12)
    s.text(lx, 124, "every 0.6–1.2 m", size=12)
    s.text(lx, 140, "and at corners;", size=12)
    s.text(lx, 156, "fill those cores", size=12)
    s.text(lx, 172, "with concrete", size=12)
    s.text(lx, 210, "Ladder wire", size=14, weight="bold", fill=ORANGE)
    s.text(lx, 228, "in the mortar", size=12)
    s.text(lx, 244, "every 2nd–3rd", size=12)
    s.text(lx, 260, "course", size=12)
    s.text(lx, 300, "Stagger joints", size=14, weight="bold")
    s.text(lx, 318, "(running bond)", size=12)
    s.text(lx, 356, "Anchor bolts in", size=14, weight="bold")
    s.text(lx, 374, "the top cores to", size=12)
    s.text(lx, 390, "hold the sill plate", size=12)
    s.save(OUT / "block-wall.svg")


for fn in (section, excavation, layout, block_wall):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
