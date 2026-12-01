"""Diagrams for content/home/making-shoes.md.  python3 tools/diagrams/shoes.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "shoes"
OUT.mkdir(parents=True, exist_ok=True)
LEATHER, LEATHER2, RUBBER = "#c8925a", "#a8703c", "#3b3b3b"


def foot(s, cx, cy, k=1.0, fill="none", stroke=INK, dash=None):
    d = (f"M{cx},{cy - 150 * k} C{cx + 55 * k},{cy - 150 * k} {cx + 62 * k},{cy - 80 * k} {cx + 55 * k},{cy - 30 * k} "
         f"C{cx + 48 * k},{cy + 30 * k} {cx + 50 * k},{cy + 90 * k} {cx + 30 * k},{cy + 130 * k} "
         f"C{cx + 10 * k},{cy + 160 * k} {cx - 30 * k},{cy + 160 * k} {cx - 40 * k},{cy + 120 * k} "
         f"C{cx - 50 * k},{cy + 80 * k} {cx - 30 * k},{cy + 20 * k} {cx - 45 * k},{cy - 40 * k} "
         f"C{cx - 60 * k},{cy - 110 * k} {cx - 45 * k},{cy - 150 * k} {cx},{cy - 150 * k} Z")
    s.add(f"<path d='{d}' fill='{fill}' stroke='{stroke}' stroke-width='2'" + (f" stroke-dasharray='{dash}'" if dash else "") + "/>")


def moccasin():
    s = SVG(800, 520, "Two-piece moccasin pattern")
    # sole/upper wrap piece
    cx, cy = 220, 290
    s.add(f"<path d='M{cx},{cy - 200} C{cx + 110},{cy - 200} {cx + 120},{cy - 60} {cx + 110},{cy + 60} "
          f"C{cx + 100},{cy + 170} {cx + 60},{cy + 205} {cx},{cy + 205} C{cx - 60},{cy + 205} {cx - 100},{cy + 170} {cx - 110},{cy + 60} "
          f"C{cx - 120},{cy - 60} {cx - 110},{cy - 200} {cx},{cy - 200} Z' fill='{LEATHER}' stroke='{INK}' stroke-width='2'/>")
    foot(s, cx, cy, 1.0, dash="6,5")
    s.text(cx, cy + 10, "trace foot", size=13, anchor="middle", halo=True)
    s.text(cx, 72, "1. SOLE + SIDES (one piece)", size=15, weight="bold", anchor="middle")
    s.text(cx, 508, "foot outline + 5–6 cm all round", size=13, anchor="middle")
    # heel slit
    s.line(cx - 30, cy + 205, cx - 20, cy + 160, stroke=RED, sw=2)
    s.line(cx + 30, cy + 205, cx + 20, cy + 160, stroke=RED, sw=2)
    s.text(cx + 100, cy + 150, "cut out a heel V,", size=11, fill=RED)
    s.text(cx + 100, cy + 164, "sew it closed", size=11, fill=RED)
    # vamp
    vx, vy = 560, 210
    s.add(f"<path d='M{vx - 60},{vy + 110} L{vx - 60},{vy - 30} C{vx - 60},{vy - 110} {vx + 60},{vy - 110} {vx + 60},{vy - 30} L{vx + 60},{vy + 110} Z' fill='{LEATHER2}' stroke='{INK}' stroke-width='2'/>")
    s.text(vx, 72, "2. VAMP (top piece)", size=15, weight="bold", anchor="middle")
    s.text(vx, vy + 20, "U-shape over", size=12, anchor="middle", fill="#fff")
    s.text(vx, vy + 36, "the top of the foot", size=12, anchor="middle", fill="#fff")
    lx = 440
    steps = ["3. Soak the leather; stand on the sole piece.",
             "4. Gather (pucker) the edge around the toes and",
             "    sew it to the vamp with small, tight stitches.",
             "5. Sew the heel seam; add a strip (cuff) around",
             "    the ankle with a drawstring or tie.",
             "6. Wear them damp so they shape to your feet.",
             "Add a second sole of thick leather or tire rubber",
             "for rough ground; wear felt or wool insoles."]
    for k, t in enumerate(steps):
        s.text(lx, 370 + k * 18, t, size=12, weight="bold" if t[0].isdigit() else "normal", fill=INK if k < 6 else MUTED)
    s.save(OUT / "moccasin.svg")


def tire_sandal():
    s = SVG(800, 460, "Sandal from an old tire")
    cx, cy = 200, 250
    foot(s, cx, cy, 1.0, fill=RUBBER, stroke=INK)
    for k in range(-5, 6):
        s.line(cx - 38, cy + k * 25, cx + 38, cy + k * 25, stroke="#555", sw=4)
    foot(s, cx, cy, 0.86, stroke="#ddd", dash="5,5")
    for (x, y) in ((cx - 8, cy - 110), (cx - 38, cy + 10), (cx + 40, cy + 10), (cx - 30, cy + 95), (cx + 26, cy + 95)):
        s.circle(x, y, 5, fill="#fffdf8", stroke="#fff")
    s.text(cx, 64, "tread cut to the foot outline + 5 mm", size=13, anchor="middle")
    s.text(cx, 440, "holes: toe, both sides of the arch, both sides of the heel", size=12, anchor="middle")
    # lacing diagram
    lx, ly = 470, 120
    s.text(600, 64, "Huarache lacing", size=16, weight="bold", anchor="middle")
    foot(s, 600, 250, 0.75, fill=RUBBER, stroke=INK)
    pts = {"toe": (594, 150), "la": (568, 245), "ra": (632, 245), "lh": (575, 312), "rh": (620, 312)}
    for p in pts.values():
        s.circle(p[0], p[1], 4, fill="#fffdf8")
    s.path(f"M{pts['toe'][0]},{pts['toe'][1]} Q600,210 {pts['la'][0]},{pts['la'][1]}", stroke=ORANGE, sw=5)
    s.path(f"M{pts['toe'][0]},{pts['toe'][1]} Q620,210 {pts['ra'][0]},{pts['ra'][1]}", stroke=ORANGE, sw=5)
    s.path(f"M{pts['la'][0]},{pts['la'][1]} Q545,330 600,365 Q655,330 {pts['ra'][0]},{pts['ra'][1]}", stroke=ORANGE, sw=5)
    s.text(665, 160, "cord through the toe", size=12)
    s.text(665, 176, "hole, knot below", size=12)
    s.text(665, 240, "across the top of", size=12)
    s.text(665, 256, "the foot, through", size=12)
    s.text(665, 272, "the side holes", size=12)
    s.text(665, 360, "around the back", size=12)
    s.text(665, 376, "of the ankle and", size=12)
    s.text(665, 392, "tie in front", size=12)
    s.text(600, 440, "Cut a groove under the sole for the knot so it doesn't wear through.", size=12, anchor="middle")
    s.save(OUT / "tire-sandal.svg")


def saddle_stitch():
    s = SVG(800, 420, "Saddle stitch: the strongest hand stitch for leather")
    s.rect(60, 120, 500, 40, fill=LEATHER, stroke=INK, sw=2)
    s.rect(60, 160, 500, 40, fill=LEATHER2, stroke=INK, sw=2)
    for i in range(10):
        x = 90 + i * 48
        s.circle(x, 140, 4, fill=INK)
        if i < 9:
            s.line(x + 4, 136, x + 44, 136, stroke=BLUE, sw=4)
            s.line(x + 4, 146, x + 44, 146, stroke=RED, sw=4, dash="2,0")
    s.text(310, 110, "top layer", size=12, anchor="middle")
    s.text(310, 225, "both needles pass through every hole from opposite sides", size=13, anchor="middle")
    lx = 590
    s.text(lx, 110, "One thread,", size=14, weight="bold")
    s.text(lx, 128, "a needle on each end", size=13)
    s.text(lx, 146, "(waxed linen or", size=13)
    s.text(lx, 164, "nylon, 4× the seam", size=13)
    s.text(lx, 182, "length)", size=13)
    steps = ["1. Mark a line 4–6 mm from the edge; mark holes every 3–5 mm (a fork pressed in works).",
             "2. Punch or awl the holes through both layers, glued or clamped together.",
             "3. Pull the thread halfway through the first hole.",
             "4. Push needle A through the next hole; then needle B through the SAME hole from the other side.",
             "5. Pull both tight. Repeat. If the thread breaks, the other side still holds the seam.",
             "6. Finish by going back 2–3 holes, then cut the ends and melt or glue them."]
    for k, t in enumerate(steps):
        s.text(60, 270 + k * 22, t, size=13)
    s.save(OUT / "saddle-stitch.svg")


for fn in (moccasin, tire_sandal, saddle_stitch):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
