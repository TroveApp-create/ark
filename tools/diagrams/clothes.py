"""Diagrams for content/home/making-clothes.md.  python3 tools/diagrams/clothes.py"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE, SKIN  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "clothes"
OUT.mkdir(parents=True, exist_ok=True)
WOOD, WOOL, CLOTH = "#c89b5e", "#f3ead7", "#9fb7d9"


def spindle():
    s = SVG(800, 470, "Spinning yarn with a drop spindle")
    # fiber cloud in hand
    s.ellipse(160, 120, 70, 40, fill=WOOL, stroke=MUTED)
    s.text(160, 70, "fiber (carded wool)", size=13, anchor="middle")
    s.path("M200,150 C205,180 200,190 198,205", stroke=MUTED, sw=6)
    s.text(215, 185, "drafting zone:", size=12, weight="bold")
    s.text(215, 201, "pull fibers thin here", size=12)
    s.path("M198,205 L198,300", stroke="#d8c7a0", sw=3)
    s.text(210, 260, "twist runs up", size=12)
    s.text(210, 276, "into the fibers", size=12)
    # spindle
    s.rect(194, 300, 8, 150, fill=WOOD, stroke=INK, sw=1)
    s.ellipse(198, 340, 55, 12, fill="#a87a3f", stroke=INK)
    s.ellipse(198, 380, 22, 14, fill="#e9dcc0", stroke=MUTED)
    s.text(270, 345, "whorl (weight)", size=12)
    s.text(270, 385, "spun yarn wound on", size=12)
    s.path("M150,300 a48,12 0 0 0 96,0", stroke=RED, sw=2)
    s.path("M240,298 l6,3 l-7,4", stroke=RED, sw=2)
    s.text(140, 296, "spin", size=13, anchor="end", fill=RED, weight="bold")
    lx = 430
    steps = ["1. Tie a starter yarn (leader) to the shaft above",
             "    the whorl, then over the top hook or notch.",
             "2. Overlap fiber with the end of the leader.",
             "3. Spin the spindle clockwise and let it hang.",
             "4. Pinch just below the fiber; pull a little fiber",
             "    out (drafting) and slide the pinch up so",
             "    the twist runs into it.",
             "5. When the spindle nears the floor, unhook,",
             "    wind the yarn on the shaft, hook again.",
             "6. Ply: twist two yarns together the opposite",
             "    way (counter-clockwise) for strong yarn."]
    for k, t in enumerate(steps):
        s.text(lx, 90 + k * 22, t, size=13, weight="bold" if t[0].isdigit() else "normal")
    s.text(lx, 370, "Make one: a 30 cm stick (pencil-thick)", size=13, fill=MUTED)
    s.text(lx, 390, "through a weight 5–8 cm wide: a wooden", size=13, fill=MUTED)
    s.text(lx, 410, "disk, potato, clay disk, or old CD.", size=13, fill=MUTED)
    s.save(OUT / "spindle.svg")


def loom():
    s = SVG(800, 450, "Weaving on a simple frame loom")
    x0, y0, w, h = 80, 70, 340, 330
    s.rect(x0, y0, w, h, fill="none", stroke=WOOD, sw=16)
    n = 15
    xs = [x0 + 30 + i * (w - 60) / (n - 1) for i in range(n)]
    for x in xs:
        s.line(x, y0 + 8, x, y0 + h - 8, stroke="#888", sw=2)
    rows = 9
    for r in range(rows):
        y = y0 + h - 30 - r * 14
        d = "M" + " L".join(f"{x:.0f},{y + (4 if (i + r) % 2 else -4)}" for i, x in enumerate(xs))
        s.path(d, stroke=[RED, ORANGE][r % 2] if r < 6 else BLUE, sw=7)
    # shed stick and shuttle
    s.rect(x0 + 20, y0 + 120, w - 40, 10, fill=WOOD, stroke=INK, sw=1)
    s.text(x0 + w / 2, y0 + 112, "shed stick lifts every other warp thread", size=12, anchor="middle", halo=True)
    s.rect(x0 + w - 10, y0 + h - 170, 70, 14, fill=WOOD, stroke=INK, sw=1, rx=6)
    s.text(x0 + w + 25, y0 + h - 140, "shuttle", size=12)
    lx = 520
    s.text(lx, 230, "WARP: threads stretched", size=14, weight="bold")
    s.text(lx, 248, "tight up and down the loom", size=12)
    s.text(lx, 280, "WEFT: thread woven over", size=14, weight="bold")
    s.text(lx, 298, "and under, carried by the shuttle", size=12)
    s.text(lx, 330, "Plain weave: over one, under", size=12)
    s.text(lx, 346, "one; next row the opposite.", size=12)
    s.text(lx, 362, "Beat each row down with a comb", size=12)
    s.text(lx, 378, "or fork. Don't pull the edges in:", size=12)
    s.text(lx, 394, "lay the weft in at an angle.", size=12)
    s.text(lx, 90, "Frame: 4 boards nailed square,", size=12, fill=MUTED)
    s.text(lx, 106, "nails every 1 cm along top and", size=12, fill=MUTED)
    s.text(lx, 122, "bottom to wind the warp around.", size=12, fill=MUTED)
    s.save(OUT / "loom.svg")


def stitches():
    s = SVG(800, 470, "Five hand stitches that make and mend everything")
    names = [("Running stitch", "quick seams, gathering, basting"), ("Backstitch", "strong seams, as strong as a machine"),
             ("Whipstitch", "joining edges, leather, hems"), ("Blanket stitch", "edges that won't fray, buttonholes"),
             ("Flat-felled seam", "the strongest seam: work clothes, no raw edges")]
    for k, (n, d) in enumerate(names):
        y = 80 + k * 80
        s.rect(40, y - 10, 340, 50, fill=CLOTH, stroke=MUTED, sw=1, rx=4)
        s.text(410, y + 8, n, size=15, weight="bold")
        s.text(410, y + 28, d, size=13, fill=MUTED)
        if k == 0:
            for i in range(9):
                s.line(60 + i * 36, y + 15, 80 + i * 36, y + 15, stroke=RED, sw=3)
        elif k == 1:
            for i in range(10):
                s.line(60 + i * 30, y + 15, 88 + i * 30, y + 15, stroke=RED, sw=3)
            s.text(60, y + 36, "each stitch goes back to the end of the last", size=10, fill=INK)
        elif k == 2:
            s.line(40, y + 15, 380, y + 15, stroke=MUTED, sw=1)
            for i in range(10):
                s.line(60 + i * 30, y + 30, 75 + i * 30, y, stroke=RED, sw=3)
        elif k == 3:
            s.line(60, y + 2, 360, y + 2, stroke=RED, sw=3)
            for i in range(11):
                s.line(60 + i * 30, y + 2, 60 + i * 30, y + 30, stroke=RED, sw=3)
        else:
            s.rect(60, y, 300, 12, fill="#7d9bc6", stroke=INK, sw=1)
            s.rect(60, y + 14, 300, 12, fill="#7d9bc6", stroke=INK, sw=1)
            for i in range(14):
                s.line(70 + i * 21, y + 6, 70 + i * 21, y + 20, stroke=RED, sw=2)
    s.text(400, 460, "Knot the thread end; take 3–4 small stitches over each other at the end to lock it.", size=13, anchor="middle")
    s.save(OUT / "stitches.svg")


def tunic():
    s = SVG(800, 500, "Clothes from rectangles: no pattern needed")
    # tunic layout
    s.text(210, 62, "TUNIC / SHIRT", size=16, weight="bold", anchor="middle")
    s.rect(130, 90, 160, 280, fill=CLOTH, stroke=INK, sw=2)
    s.line(130, 230, 290, 230, stroke=INK, sw=1, dash="6,4")
    s.ellipse(210, 230, 26, 12, fill="#fffdf8", stroke=INK, sw=2)
    s.text(210, 260, "fold at the shoulder", size=11, anchor="middle", halo=True)
    s.text(210, 150, "body: 1 long", size=12, anchor="middle")
    s.text(210, 166, "rectangle", size=12, anchor="middle")
    s.text(210, 360, "neck hole cut on the fold", size=11, anchor="middle")
    s.rect(40, 180, 80, 100, fill="#b7cbe6", stroke=INK, sw=2)
    s.rect(300, 180, 80, 100, fill="#b7cbe6", stroke=INK, sw=2)
    s.text(80, 300, "sleeve", size=12, anchor="middle")
    s.text(340, 300, "sleeve", size=12, anchor="middle")
    for x in (120, 290):
        s.rect(x - 12 if x == 120 else x + 2, 280, 10, 10, fill=ORANGE, stroke=INK, sw=1)
    s.text(210, 400, "orange squares = underarm gussets", size=12, anchor="middle", fill=ORANGE)
    s.text(210, 416, "(let you raise your arms without tearing)", size=11, anchor="middle")
    s.text(210, 446, "Body width = chest ÷ 2 + 5–10 cm ease", size=12, anchor="middle")
    s.text(210, 462, "Length = shoulder to hip × 2", size=12, anchor="middle")
    # pants
    s.text(590, 62, "PANTS / TROUSERS", size=16, weight="bold", anchor="middle")
    s.rect(470, 90, 100, 300, fill="#d9c49f", stroke=INK, sw=2)
    s.rect(610, 90, 100, 300, fill="#d9c49f", stroke=INK, sw=2)
    s.path("M580,90 l12,12 l-12,12 l-12,-12 z", fill=ORANGE, stroke=INK, sw=1)
    s.text(520, 240, "leg", size=13, anchor="middle")
    s.text(660, 240, "leg", size=13, anchor="middle")
    s.text(590, 140, "crotch", size=11, anchor="middle")
    s.text(590, 154, "gusset", size=11, anchor="middle")
    s.text(590, 410, "Sew each leg into a tube; set a diamond", size=12, anchor="middle")
    s.text(590, 426, "gusset between them at the crotch;", size=12, anchor="middle")
    s.text(590, 442, "fold the top over a drawstring.", size=12, anchor="middle")
    s.text(590, 462, "Leg width = thigh + 10 cm ease", size=12, anchor="middle")
    s.save(OUT / "rectangles.svg")


for fn in (spindle, loom, stitches, tunic):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
