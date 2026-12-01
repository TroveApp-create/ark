"""Diagrams for content/build/building-a-door.md.  python3 tools/diagrams/door.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "door"
OUT.mkdir(parents=True, exist_ok=True)
WOOD, WOOD2, DARK, METAL = "#e3c08d", "#d4a86a", "#a87a3f", "#7f8c8d"


def ledge_brace():
    s = SVG(800, 560, "Ledged-and-braced door (back side)")
    x0, y0, w, h = 90, 70, 260, 450
    for k in range(5):
        s.rect(x0 + k * w / 5, y0, w / 5, h, fill=WOOD if k % 2 else WOOD2, stroke=DARK, sw=1.5)
    for yy in (y0 + 30, y0 + h / 2 - 25, y0 + h - 80):
        s.rect(x0 + 10, yy, w - 20, 50, fill=DARK, stroke=INK, sw=2, rx=2)
    # braces from low hinge side up to high latch side
    for (ya, yb) in ((y0 + h / 2 + 25, y0 + 80), (y0 + h - 80, y0 + h / 2 + 25)):
        s.path(f"M{x0 + 20},{ya - 5} L{x0 + 45},{ya} L{x0 + w - 20},{yb + 5} L{x0 + w - 45},{yb} Z", fill="#b9884a", stroke=INK, sw=2)
    # hinges on the left (hinge side)
    for yy in (y0 + 55, y0 + h - 55):
        s.rect(x0 - 30, yy - 7, 120, 14, fill="#333", rx=6)
        s.circle(x0 - 22, yy, 8, fill="#555", stroke=INK)
    s.text(x0 - 40, y0 + h / 2, "HINGE\nSIDE", size=14, weight="bold", anchor="end", fill=BLUE)
    s.text(x0 + w + 12, y0 + h / 2, "LATCH\nSIDE", size=14, weight="bold", fill=GREEN)
    lx = 410
    s.text(lx, 110, "Boards: tongue-and-groove, vertical", size=15, weight="bold")
    s.text(lx, 130, "(1×6 in / 19×140 mm)", size=13)
    s.text(lx, 175, "Ledges: 3 horizontal boards, 1×6 or 1×8", size=15, weight="bold")
    s.text(lx, 195, "nailed through and clinched, or screwed", size=13)
    s.text(lx, 240, "Braces: diagonal, between the ledges", size=15, weight="bold")
    s.text(lx, 260, "LOW end on the HINGE side,", size=14, fill=RED, weight="bold")
    s.text(lx, 278, "HIGH end toward the latch side.", size=14, fill=RED, weight="bold")
    s.text(lx, 298, "The brace pushes the latch corner up", size=13)
    s.text(lx, 316, "so the door can't sag.", size=13)
    s.text(lx, 361, "Hinges: T-hinges or strap hinges,", size=15, weight="bold")
    s.text(lx, 381, "screwed through the ledges", size=13)
    s.text(lx, 426, "Wrong way round, the brace hangs", size=13, fill=MUTED)
    s.text(lx, 444, "uselessly and the door droops.", size=13, fill=MUTED)
    s.arrow(x0 + w - 40, y0 + 160, x0 + w - 25, y0 + 120, stroke=RED, sw=3)
    s.save(OUT / "ledge-brace.svg")


def frame_panel():
    s = SVG(800, 560, "Frame-and-panel door")
    x0, y0, w, h = 80, 60, 260, 470
    st, tr, lr, br = 45, 45, 70, 90
    s.rect(x0, y0, w, h, fill=WOOD, stroke=INK, sw=3)
    ly = y0 + h * 0.52
    for (a, b) in ((y0 + tr, ly - lr / 2), (ly + lr / 2, y0 + h - br)):
        s.rect(x0 + st + 8, a + 8, w - 2 * st - 16, b - a - 16, fill="#edd3a6", stroke=DARK, sw=2)
        s.rect(x0 + st + 22, a + 22, w - 2 * st - 44, b - a - 44, fill="none", stroke=DARK, sw=1)
    for yy in (y0 + tr, ly - lr / 2, ly + lr / 2, y0 + h - br):
        s.line(x0 + st, yy, x0 + w - st, yy, stroke=DARK, sw=2)
    s.line(x0 + st, y0, x0 + st, y0 + h, stroke=DARK, sw=2)
    s.line(x0 + w - st, y0, x0 + w - st, y0 + h, stroke=DARK, sw=2)
    labels = [("stile", x0 + st / 2, y0 + 140, 90), ("top rail", x0 + w / 2, y0 + tr / 2 + 5, 0),
              ("lock rail", x0 + w / 2, ly + 5, 0), ("bottom rail", x0 + w / 2, y0 + h - br / 2 + 5, 0),
              ("panel", x0 + w / 2, y0 + 140, 0), ("panel", x0 + w / 2, (ly + lr / 2 + y0 + h - br) / 2 + 5, 0)]
    for t, x, y, rot in labels:
        if rot:
            s.add(f"<text x='{x + 5}' y='{y}' font-family='Helvetica, Arial, sans-serif' font-size='14' font-weight='bold' text-anchor='middle' transform='rotate(-90 {x + 5} {y})'>{t}</text>")
        else:
            s.text(x, y, t, size=14, weight="bold", anchor="middle")
    # mortise and tenon detail
    dx, dy = 420, 90
    s.text(dx + 160, dy - 10, "Joint: mortise and tenon", size=16, weight="bold", anchor="middle")
    s.rect(dx, dy + 20, 70, 220, fill=WOOD2, stroke=INK)
    s.rect(dx + 22, dy + 90, 26, 80, fill="#5a3d1e", stroke=INK)
    s.text(dx + 35, dy + 260, "stile with", size=12, anchor="middle")
    s.text(dx + 35, dy + 275, "mortise (slot)", size=12, anchor="middle")
    s.rect(dx + 140, dy + 80, 180, 100, fill=WOOD, stroke=INK)
    s.rect(dx + 100, dy + 98, 40, 64, fill=WOOD, stroke=INK)
    s.text(dx + 230, dy + 135, "rail", size=13, anchor="middle")
    s.text(dx + 120, dy + 200, "tenon", size=12, anchor="middle")
    s.arrow(dx + 95, dy + 130, dx + 60, dy + 130, stroke=RED)
    s.text(dx + 10, dy + 330, "• Tenon = 1/3 of the board's thickness, 2/3 of", size=13)
    s.text(dx + 10, dy + 348, "  the rail's width, as long as possible", size=13)
    s.text(dx + 10, dy + 372, "• Glue + 2 wooden pegs through each joint", size=13)
    s.text(dx + 10, dy + 396, "• Panels sit LOOSE in a groove (no glue)", size=13, fill=RED)
    s.text(dx + 10, dy + 414, "  so they can swell and shrink", size=13, fill=RED)
    s.text(dx + 10, dy + 438, "• Simpler: dowels, or half-lap joints + screws", size=13)
    s.save(OUT / "frame-panel.svg")


def rough_opening():
    s = SVG(800, 590, "Door opening in a framed wall")
    s.add("<g transform='translate(0,30)'>")
    by = 520
    s.line(40, by, 760, by, stroke=INK, sw=4)
    s.text(50, by + 22, "floor", size=12, fill=MUTED)

    def stud(x, top, w=16, fill=WOOD):
        s.rect(x, top, w, by - top, fill=fill, stroke=INK, sw=1.5)
    stud(120, 70)  # common
    stud(230, 70)  # king
    stud(246, 170, fill=WOOD2)  # jack
    stud(534, 170, fill=WOOD2)
    stud(550, 70)
    stud(660, 70)
    s.rect(100, 54, 600, 16, fill=WOOD, stroke=INK, sw=1.5)
    s.rect(100, 38, 600, 16, fill=WOOD, stroke=INK, sw=1.5)
    s.rect(246, 130, 304, 40, fill=DARK, stroke=INK, sw=2)
    for x in (300, 400, 500):
        s.rect(x, 70, 16, 60, fill=WOOD, stroke=INK, sw=1.5)
    # jamb
    s.rect(262, 182, 12, by - 182, fill="#fff3dc", stroke=INK, sw=1)
    s.rect(522, 182, 12, by - 182, fill="#fff3dc", stroke=INK, sw=1)
    s.rect(262, 170, 272, 12, fill="#fff3dc", stroke=INK, sw=1)
    for yy in (230, 345, 470):
        s.path(f"M262,{yy} l0,24", stroke=ORANGE, sw=5)
        s.path(f"M534,{yy} l0,24", stroke=ORANGE, sw=5)
    s.text(400, 155, "HEADER (2 × 2×8 on edge + spacer)", size=13, weight="bold", anchor="middle", fill="#fff")
    s.text(400, 105, "cripples", size=12, anchor="middle")
    s.text(128, 320, "stud", size=12, anchor="middle", halo=True)
    s.text(238, 120, "king", size=12, anchor="middle", halo=True)
    s.text(255, 300, "jack", size=12, anchor="middle", halo=True)
    s.text(400, 50, "double top plate", size=12, anchor="middle")
    s.text(400, 300, "rough opening:", size=15, weight="bold", anchor="middle")
    s.text(400, 320, "door width + 2 in (50 mm)", size=14, anchor="middle")
    s.text(400, 340, "door height + 2½ in (65 mm)", size=14, anchor="middle")
    s.text(400, 360, "for a pre-hung door", size=12, anchor="middle", fill=MUTED)
    s.text(400, 400, "jamb (door frame) inside,", size=13, anchor="middle")
    s.text(400, 418, "shimmed plumb at hinges & latch", size=13, anchor="middle")
    s.text(400, 446, "orange = shims (pairs of wedges)", size=12, anchor="middle", fill=ORANGE)
    s.text(690, 300, "Headers:", size=13, weight="bold")
    s.text(690, 318, "up to 3 ft:", size=12)
    s.text(690, 334, "2×6", size=12)
    s.text(690, 352, "up to 5 ft:", size=12)
    s.text(690, 368, "2×8", size=12)
    s.text(690, 386, "up to 6 ft:", size=12)
    s.text(690, 402, "2×10", size=12)
    s.text(690, 420, "(single-story,", size=11, fill=MUTED)
    s.text(690, 434, "light roof)", size=11, fill=MUTED)
    s.add("</g>")
    s.save(OUT / "rough-opening.svg")


def hanging():
    s = SVG(800, 550, "Hanging the door: hinge positions and gaps")
    fx, fy, fw, fh = 240, 72, 230, 440
    s.rect(fx - 14, fy - 14, fw + 28, fh + 14, fill="#fff3dc", stroke=INK, sw=2)
    s.rect(fx, fy, fw, fh, fill="#fffdf8", stroke=INK, sw=1)
    s.rect(fx + 4, fy + 4, fw - 8, fh - 22, fill=WOOD, stroke=INK, sw=2)
    hinge_y = [fy + 4 + 60, fy + 4 + (fh - 22) / 2, fy + fh - 18 - 95]
    for yy in hinge_y:
        s.rect(fx - 10, yy - 22, 20, 44, fill=METAL, stroke=INK, sw=1.5)
    s.text(fx - 22, hinge_y[0] + 4, "7 in (180 mm) from top", size=12, anchor="end")
    s.text(fx - 22, hinge_y[1] + 4, "middle: halfway", size=12, anchor="end")
    s.text(fx - 22, hinge_y[2] + 4, "11 in (280 mm) from bottom", size=12, anchor="end")
    s.circle(fx + fw - 34, fy + 260, 14, fill="#c9a227", stroke=INK)
    s.text(fx + fw - 56, fy + 255, "knob/latch: 36 in", size=12, anchor="end")
    s.text(fx + fw - 56, fy + 271, "(915 mm) above floor", size=12, anchor="end")
    s.line(fx + fw - 34, fy + 278, fx + fw - 34, fy + fh - 20, stroke=INK, sw=1, dash="4,4")
    lx = 530
    s.text(lx, 110, "Gaps around the door:", size=16, weight="bold")
    s.text(lx, 136, "• hinge side: 1/8 in (3 mm)", size=14)
    s.text(lx, 158, "• latch side: 1/8 in (3 mm)", size=14)
    s.text(lx, 180, "• top: 1/8 in (3 mm)", size=14)
    s.text(lx, 202, "• bottom: 1/2–3/4 in", size=14)
    s.text(lx, 220, "  (12–19 mm) over floor,", size=14)
    s.text(lx, 238, "  or to the threshold", size=14)
    s.text(lx, 270, "A coin is a good gap gauge.", size=13, fill=MUTED)
    s.text(lx, 330, "Bevel the latch edge", size=14, weight="bold")
    s.text(lx, 348, "about 3° so it clears", size=13)
    s.text(lx, 366, "the frame as it swings.", size=13)
    s.text(lx, 420, "Hinge leaf sits flush:", size=14, weight="bold")
    s.text(lx, 438, "chisel a shallow mortise", size=13)
    s.text(lx, 456, "as deep as the leaf.", size=13)
    s.text(lx, 474, "Exterior: one screw per hinge", size=13, fill=RED)
    s.text(lx, 492, "3 in (75 mm) into the stud.", size=13, fill=RED)
    s.save(OUT / "hanging.svg")


for fn in (ledge_brace, frame_panel, rough_opening, hanging):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
