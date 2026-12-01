"""Diagrams for content/build/digging-holes.md.  python3 tools/diagrams/digging.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "digging"
OUT.mkdir(parents=True, exist_ok=True)
SOIL, SOIL2, WOOD, STEEL, CONC = "#b08a5a", "#c9a678", "#c89b5e", "#7f8c8d", "#c4c4c4"


def handle(s, x, top, bottom, w=8):
    s.rect(x - w / 2, top, w, bottom - top, fill=WOOD, stroke=INK, sw=1.5, rx=3)


def tools():
    s = SVG(800, 470, "Digging tools and what each is for")
    cols = [110, 250, 390, 530, 670]
    top, bot = 70, 330
    # round-point shovel
    x = cols[0]
    handle(s, x, top, bot - 70)
    s.rect(x - 14, top - 4, 28, 10, fill=WOOD, stroke=INK, sw=1.5, rx=4)
    s.path(f"M{x - 26},{bot - 75} L{x + 26},{bot - 75} L{x + 24},{bot - 20} Q{x},{bot + 12} {x - 24},{bot - 20} Z", fill=STEEL, stroke=INK)
    # square spade
    x = cols[1]
    handle(s, x, top, bot - 70)
    s.path(f"M{x - 14},{top} L{x + 14},{top} L{x + 10},{top + 14} L{x - 10},{top + 14} Z", fill=WOOD, stroke=INK, sw=1.5)
    s.rect(x - 24, bot - 75, 48, 70, fill=STEEL, stroke=INK)
    # pick / mattock
    x = cols[2]
    handle(s, x, top + 40, bot)
    s.path(f"M{x - 60},{top + 52} Q{x},{top + 22} {x + 60},{top + 46} L{x + 60},{top + 60} L{x},{top + 50} L{x - 60},{top + 62} Z", fill=STEEL, stroke=INK)
    # digging bar
    x = cols[3]
    s.rect(x - 5, top - 10, 10, bot - top + 20, fill=STEEL, stroke=INK, sw=1.5)
    s.path(f"M{x - 5},{bot + 10} L{x},{bot + 28} L{x + 5},{bot + 10}", fill=STEEL, stroke=INK)
    # post hole digger
    x = cols[4]
    handle(s, x - 14, top, bot - 60)
    handle(s, x + 14, top, bot - 60)
    s.path(f"M{x - 24},{bot - 60} Q{x - 30},{bot - 10} {x - 4},{bot + 5} L{x - 4},{bot - 60} Z", fill=STEEL, stroke=INK)
    s.path(f"M{x + 24},{bot - 60} Q{x + 30},{bot - 10} {x + 4},{bot + 5} L{x + 4},{bot - 60} Z", fill=STEEL, stroke=INK)
    names = [("Round-point", "shovel", "digging, lifting"), ("Square spade", "", "straight edges,\nsod, scraping"),
             ("Pick / mattock", "", "breaking hard soil,\nclay, roots"), ("Digging bar", "", "prying rocks,\nbreaking hardpan"),
             ("Post-hole digger", "", "narrow deep holes")]
    for x, (a, b, c) in zip(cols, names):
        s.text(x, 375, a, size=14, weight="bold", anchor="middle")
        if b:
            s.text(x, 393, b, size=14, weight="bold", anchor="middle")
        s.text(x, 418, c, size=12, anchor="middle", fill=MUTED)
    s.text(400, 460, "Keep edges sharp with a file (about 45°). A sharp shovel cuts roots and clay with half the effort.", size=13, anchor="middle")
    s.save(OUT / "tools.svg")


def post_hole():
    s = SVG(800, 490, "Setting a post: depth, width and backfill")
    gy = 150
    s.rect(40, gy, 720, 270, fill=SOIL)
    s.rect(40, gy - 6, 720, 6, fill=GREEN)
    for (cx, kind) in ((220, "tamped"), (560, "concrete")):
        s.rect(cx - 60, gy, 120, 220, fill=SOIL2 if kind == "tamped" else CONC, stroke=INK, sw=1)
        s.rect(cx - 60, gy + 190, 120, 30, fill="#bdb6a8", stroke=INK, sw=1)
        if kind == "tamped":
            for k in range(1, 6):
                s.line(cx - 60, gy + k * 32, cx + 60, gy + k * 32, stroke=INK, sw=1, dash="5,4")
        else:
            s.path(f"M{cx - 60},{gy} L{cx},{gy - 14} L{cx + 60},{gy}", fill=CONC, stroke=INK, sw=1)
        s.rect(cx - 22, gy - 50, 44, 240, fill=WOOD, stroke=INK, sw=2)
    s.text(220, 62, "A. Tamped soil or gravel", size=16, weight="bold", anchor="middle")
    s.text(220, 80, "fences, gates: drains well, posts last longer", size=12, anchor="middle")
    s.text(560, 62, "B. Concrete collar", size=16, weight="bold", anchor="middle")
    s.text(560, 80, "heavy gates, sign posts, decks", size=12, anchor="middle")
    s.text(300, gy + 100, "tamp every", size=12, halo=True)
    s.text(300, gy + 116, "10–15 cm layer", size=12, halo=True)
    s.text(640, gy + 100, "slope the top", size=12, halo=True)
    s.text(640, gy + 116, "so water runs off", size=12, halo=True)
    s.text(400, gy + 210, "10–15 cm gravel at the bottom", size=12, anchor="middle", halo=True)
    s.text(400, 448, "Depth: 1/3 of the post's total length (at least 60 cm / 2 ft), and below the frost line.", size=13, anchor="middle")
    s.text(400, 470, "Width: about 3 times the post's width (a 10 cm post → 30 cm hole).", size=13, anchor="middle")
    s.save(OUT / "post-hole.svg")


def shoring():
    s = SVG(800, 460, "Shoring a deep trench or well with timber")
    gy = 90
    s.rect(40, gy, 720, 330, fill=SOIL)
    s.rect(300, gy, 200, 320, fill="#fffdf8")
    for x in (300, 484):
        s.rect(x, gy - 10, 16, 320, fill=WOOD, stroke=INK, sw=1.5)
    for yy in (gy + 40, gy + 150, gy + 260):
        s.rect(316, yy, 168, 16, fill="#a87a3f", stroke=INK, sw=1.5)
        s.path(f"M470,{yy} l14,0 l0,16 l-14,0", fill="#a87a3f", stroke=INK, sw=1)
    s.text(400, gy + 30, "cross-braces (struts)", size=12, anchor="middle")
    s.text(290, gy + 200, "planks", size=12, anchor="end", fill="#fff")
    s.text(290, gy + 216, "against", size=12, anchor="end", fill="#fff")
    s.text(290, gy + 232, "both walls", size=12, anchor="end", fill="#fff")
    s.text(400, gy + 345, "Brace from the top down, as you dig. Take it out from the bottom up, from outside the hole.", size=13, anchor="middle")
    s.text(560, gy + 60, "Hand-dug well:", size=15, weight="bold")
    s.text(560, gy + 80, "line it as you go with", size=12)
    s.text(560, gy + 96, "concrete rings, brick,", size=12)
    s.text(560, gy + 112, "stone or a timber crib.", size=12)
    s.text(560, gy + 140, "Bad air collects at the", size=12, fill=RED, weight="bold")
    s.text(560, gy + 156, "bottom: blow fresh air", size=12, fill=RED, weight="bold")
    s.text(560, gy + 172, "down before going in,", size=12, fill=RED, weight="bold")
    s.text(560, gy + 188, "wear a rope harness,", size=12, fill=RED, weight="bold")
    s.text(560, gy + 204, "helper at the top.", size=12, fill=RED, weight="bold")
    s.text(60, gy + 60, "Shore any trench", size=15, weight="bold", fill="#fff")
    s.text(60, gy + 80, "deeper than 1.2 m", size=12, fill="#fff")
    s.text(60, gy + 96, "(4 ft) unless the", size=12, fill="#fff")
    s.text(60, gy + 112, "sides are sloped.", size=12, fill="#fff")
    s.save(OUT / "shoring.svg")


for fn in (tools, post_hole, shoring):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
