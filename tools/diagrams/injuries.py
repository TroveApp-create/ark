"""Diagrams for content/medical/wounds-and-injuries.md.  python3 tools/diagrams/injuries.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE, SKIN, CLOTH  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "injuries"
OUT.mkdir(parents=True, exist_ok=True)
GAUZE, TAPE, WATER = "#fbfbf6", "#f3e3b3", "#9ccff2"


def skin_patch(s, x, y, w, h):
    s.rect(x, y, w, h, fill=SKIN, stroke=INK, rx=18)


def cut(s, x1, y, x2, gap=6):
    s.path(f"M{x1},{y} Q{(x1 + x2) / 2},{y - gap} {x2},{y} Q{(x1 + x2) / 2},{y + gap} {x1},{y} Z", fill="#b0303a", stroke="#7a1d25", sw=2)


def irrigation():
    s = SVG(780, 400, "Cleaning a wound: wash it out under pressure")
    skin_patch(s, 40, 230, 330, 120)
    cut(s, 110, 290, 300, 14)
    # bag with pin hole squeezed
    s.path("M170,70 L290,70 L300,180 Q235,200 160,180 Z", fill=WATER, stroke=INK)
    s.text(232, 130, "clean water", size=14, anchor="middle")
    s.path("M225,190 Q230,230 228,272", stroke=BLUE, sw=4)
    s.path("M235,190 Q246,232 250,272", stroke=BLUE, sw=3)
    s.ellipse(140, 120, 24, 14, fill=SKIN, stroke=INK)
    s.ellipse(320, 120, 24, 14, fill=SKIN, stroke=INK)
    s.text(232, 60, "squeeze", size=14, anchor="middle", fill=MUTED)
    s.text(400, 90, "1. Use drinkable water (boiled & cooled, or clean tap).", size=16)
    s.text(400, 118, "2. Make a jet: poke a pin hole in a plastic bag or bottle", size=16)
    s.text(400, 140, "    cap, or use a syringe.", size=16)
    s.text(400, 168, "3. Hold 5–10 cm away and spray INTO the wound,", size=16)
    s.text(400, 190, "    flushing dirt out. Use at least 1 liter", size=16)
    s.text(400, 212, "    (more for big or dirty wounds).", size=16)
    s.text(400, 240, "4. Pick out remaining dirt with boiled tweezers.", size=16)
    s.text(400, 268, "5. Wash the skin AROUND it with soap.", size=16)
    s.text(400, 310, "Washing out is the single most important", size=16, weight="bold", fill=GREEN)
    s.text(400, 332, "thing you can do to prevent infection.", size=16, weight="bold", fill=GREEN)
    s.save(OUT / "wound-irrigation.svg")


def butterfly():
    s = SVG(780, 420, "Closing a cut with butterfly strips")
    # making a strip
    s.text(40, 72, "Make one from tape:", size=16, weight="bold")
    for i, (x, label) in enumerate([(40, "1. Cut a strip 5–8 cm long"), (280, "2. Fold in half, snip 2 small\n    notches at the middle"), (530, "3. Unfold, fold the notched\n    flaps sticky-side in")]):
        s.rect(x, 95, 200, 34, fill=TAPE, stroke=INK, rx=4)
        if i >= 1:
            s.path(f"M{x + 92},95 L{x + 100},108 L{x + 108},95 M{x + 92},129 L{x + 100},116 L{x + 108},129", stroke=INK, sw=2)
        if i == 2:
            s.rect(x + 88, 104, 24, 16, fill="#fff", stroke=INK, sw=1.5)
        s.text(x, 152, label, size=14)
    # placing
    s.text(40, 222, "Place them:", size=16, weight="bold")
    skin_patch(s, 40, 240, 380, 150)
    s.line(80, 315, 380, 315, stroke="#7a1d25", sw=4)
    for x in (120, 175, 230, 285, 340):
        s.rect(x - 9, 265, 18, 100, fill=TAPE, stroke=INK, sw=1.5, rx=3)
        s.rect(x - 4, 308, 8, 14, fill="#fff", stroke="none")
    s.text(450, 262, "• Clean and DRY the skin first.", size=15)
    s.text(450, 288, "• First strip in the MIDDLE: stick one side,", size=15)
    s.text(450, 308, "  push the edges together, stick the other side.", size=15)
    s.text(450, 334, "• Then work out to the ends, about 3 mm apart.", size=15)
    s.text(450, 360, "• Edges should just touch — not overlap.", size=15)
    s.text(450, 386, "• Leave on 5–10 days; let them fall off.", size=15)
    s.save(OUT / "butterfly-strips.svg")


def sutures():
    s = SVG(780, 470, "Simple stitches (interrupted sutures)")
    skin_patch(s, 40, 70, 330, 220)
    s.line(70, 180, 340, 180, stroke="#7a1d25", sw=4)
    for x in (95, 145, 195, 245, 295):
        s.line(x, 150, x, 210, stroke="#1a1a8a", sw=3)
        s.circle(x + 7, 150, 4, fill="#1a1a8a")
        s.line(x + 7, 150, x + 16, 140, stroke="#1a1a8a", sw=2)
        s.line(x + 7, 150, x + 18, 156, stroke="#1a1a8a", sw=2)
    s.text(205, 245, "5 mm from the edge · 5–10 mm apart", size=14, anchor="middle", fill=MUTED)
    s.text(205, 265, "knots to one side, not on the cut", size=14, anchor="middle", fill=MUTED)
    # cross-section
    s.text(205, 315, "Cross-section of one stitch:", size=15, weight="bold", anchor="middle")
    s.rect(50, 335, 310, 70, fill=SKIN, stroke=INK)
    s.rect(50, 395, 310, 40, fill="#f6dfc5", stroke=INK)
    s.path("M190,335 L198,395 L212,395 L220,335", fill="#b0303a", stroke="none")
    s.path("M150,330 Q148,400 205,410 Q262,400 260,330", stroke="#1a1a8a", sw=3)
    s.text(205, 455, "Go in at a right angle, equal depth both sides", size=14, anchor="middle", fill=MUTED)
    steps = ["1. Clean the wound well. Numb it if you can", "    (lidocaine injection, or ice for 10 min).",
             "2. Boil needle holder/forceps 10 min, or", "    use sterile packs. Clean hands, gloves.",
             "3. Start in the middle of the cut.",
             "4. Push the needle in 5 mm from the edge at a", "    right angle; follow its curve; come out the",
             "    same distance on the other side.",
             "5. Tie: wrap the thread twice around the holder,", "    grab the short end, pull snug. Then 1 wrap the",
             "    other way, twice more (3–4 throws total).",
             "6. Edges should just meet and turn slightly OUT,", "    not be squeezed white. Cut ends 1 cm long.",
             "7. Halve the gaps until closed."]
    for i, t in enumerate(steps):
        s.text(400, 92 + i * 25, t, size=15)
    s.text(400, 455, "Never stitch bites, punctures or dirty/old wounds.", size=15, weight="bold", fill=RED)
    s.save(OUT / "sutures.svg")


def packing():
    s = SVG(780, 380, "Packing a deep bleeding wound")
    s.path("M40,120 Q200,90 360,120 L360,330 L40,330 Z", fill=SKIN, stroke=INK)
    s.path("M150,108 Q170,260 200,300 Q230,260 250,106", fill="#7a1d25", stroke=INK)
    s.path("M185,110 Q190,200 200,280 M205,110 Q215,190 210,270 M195,112 Q200,230 205,290", stroke=GAUZE, sw=11)
    s.path("M200,30 L200,95", stroke=INK, sw=4)
    s.path("M180,30 L220,30 L215,60 L185,60 Z", fill=SKIN, stroke=INK)
    s.text(232, 50, "finger pushes gauze to the bottom", size=14, fill=MUTED)
    lines = ["1. Find where it's bleeding from — deep in the wound.",
             "2. Push gauze (or any clean cloth) in with a finger,",
             "    right down onto the bleeding spot.",
             "3. Keep feeding it in, packing it tight, until the",
             "    wound is full and gauze sticks out a little.",
             "4. Press down HARD with both hands for at least",
             "    3 minutes (10 if plain cloth). Don't peek.",
             "5. Wrap tightly to keep pressure on. Don't pull",
             "    the packing out — add more on top if it soaks."]
    for i, t in enumerate(lines):
        s.text(390, 110 + i * 25, t, size=15)
    s.text(390, 350, "For the groin, armpit and neck, where a tourniquet can't go.", size=14, weight="bold", fill=RED)
    s.save(OUT / "wound-packing.svg")


def tourniquet():
    s = SVG(780, 520, "Tourniquet for arm or leg bleeding")
    s.path("M60,140 L470,120 Q520,120 520,170 L520,200 Q520,240 470,240 L60,250 Z", fill=SKIN, stroke=INK)
    cut(s, 360, 186, 430, 10)
    s.rect(250, 112, 34, 145, fill=CLOTH, stroke=INK, rx=6)
    s.line(267, 100, 267, 270, stroke="#6b4b2a", sw=9)
    s.text(267, 90, "stick (windlass)", size=14, anchor="middle", fill=MUTED)
    s.arrow(320, 290, 285, 290, stroke=INK, sw=2)
    s.arrow(320, 290, 355, 290, stroke=INK, sw=2)
    s.text(320, 315, "5–7 cm (2–3 in) above the wound", size=14, anchor="middle")
    s.text(80, 200, "← toward the body", size=14, fill=MUTED)
    s.text(560, 140, "Use it when:", size=15, weight="bold")
    s.text(560, 165, "• blood spurts or pours", size=15)
    s.text(560, 187, "   and pressure doesn't", size=15)
    s.text(560, 209, "   stop it", size=15)
    s.text(560, 231, "• a limb is cut off", size=15)
    steps = ["1. Wide band, 4–5 cm (belt, folded cloth, triangle bandage) — never wire, cord or string.",
             "2. Above the wound, not on a joint. If you can't tell where: high and tight on the limb.",
             "3. Tie it, put a stick in the knot, and twist until the bleeding STOPS.",
             "4. Tie the stick down so it can't unwind. It will hurt a lot — that is normal.",
             "5. Still bleeding? Put a second tourniquet just above the first.",
             "6. Don't loosen it to \"check\". Write the time on them: TK 14:20."]
    for i, t in enumerate(steps):
        s.text(40, 360 + i * 26, t, size=15, weight="bold" if i == 5 else "normal", fill=RED if i == 5 else INK)
    s.save(OUT / "tourniquet.svg")


def splints():
    s = SVG(780, 520, "Splints and slings")
    # forearm splint
    s.text(40, 72, "Forearm / wrist: pad, then rigid board both sides", size=16, weight="bold")
    s.path("M60,110 L330,104 Q350,104 380,96 L430,96 Q460,100 460,125 Q460,150 430,152 L380,150 Q350,145 330,145 L60,150 Z", fill=SKIN, stroke=INK)
    s.rect(70, 92, 330, 12, fill="#c79a5b", stroke=INK, sw=1.5)
    s.rect(70, 150, 330, 12, fill="#c79a5b", stroke=INK, sw=1.5)
    for x in (100, 200, 300):
        s.rect(x, 86, 16, 82, fill=GAUZE, stroke=INK, sw=1.5)
    s.text(490, 110, "• Reaches past the elbow AND past the wrist", size=14)
    s.text(490, 132, "  (the joints above and below the break).", size=14)
    s.text(490, 154, "• Hand curled as if holding a can.", size=14)
    # sling
    s.text(40, 222, "Sling (arm, collarbone, shoulder)", size=16, weight="bold")
    s.circle(140, 270, 28, fill=SKIN, stroke=INK)
    s.rect(100, 298, 80, 120, fill=CLOTH, stroke=INK, rx=12)
    s.path("M120,300 L240,370 L120,400 Z", fill="#f0ead8", stroke=INK)
    s.path("M118,300 L240,368", stroke=INK, sw=2)
    s.line(160, 300, 230, 380, stroke=SKIN, sw=14)
    s.text(270, 300, "• Triangle of cloth (fold a square diagonally).", size=14)
    s.text(270, 322, "• Forearm level or hand slightly up; knot at", size=14)
    s.text(270, 344, "  the side of the neck, not on the spine.", size=14)
    s.text(270, 366, "• Add a band around the body (swathe) to stop", size=14)
    s.text(270, 388, "  the arm swinging.", size=14)
    # legs
    s.text(40, 448, "Leg: tie the injured leg to the good one, padding between", size=16, weight="bold")
    s.line(60, 480, 420, 478, stroke="#3d3d3d", sw=16)
    s.line(60, 500, 420, 502, stroke="#3d3d3d", sw=16)
    for x in (110, 210, 300, 390):
        s.rect(x, 466, 14, 48, fill=CLOTH, stroke=INK, sw=1.5)
    s.text(450, 486, "Tie above & below the break, never on it.", size=14)
    s.text(450, 506, "Check toes stay warm and pink after tying.", size=14, fill=RED)
    s.save(OUT / "splints-slings.svg")


def shoulder():
    s = SVG(780, 400, "Putting a dislocated shoulder back (external rotation)")
    # person lying on their back, seen from above: head left, feet right
    s.circle(90, 170, 30, fill=SKIN, stroke=INK)
    s.rect(120, 125, 230, 90, fill=CLOTH, stroke=INK, rx=20)
    s.line(160, 228, 250, 228, stroke=SKIN, sw=16)                  # upper arm along the side
    s.line(250, 228, 250, 150, stroke=SKIN, sw=14, dash="2,10")      # start: forearm across the belly
    s.line(250, 228, 250, 305, stroke=SKIN, sw=14)                   # end: forearm out to the side
    s.circle(250, 228, 9, fill=SKIN, stroke=INK)
    s.path("M262,152 A78,78 0 0 1 262,302", stroke=ORANGE, sw=4)
    s.arrow(270, 290, 262, 302, stroke=ORANGE, sw=4)
    s.text(335, 260, "slowly", size=15, fill=ORANGE, weight="bold")
    s.text(335, 280, "rotate out", size=15, fill=ORANGE, weight="bold")
    s.text(140, 120, "start: forearm across the belly", size=13, fill=MUTED)
    s.text(150, 335, "end: forearm points out to the side", size=13, fill=MUTED)
    s.text(150, 355, "(elbow stays against the body)", size=13, fill=MUTED)
    steps = ["Signs: shoulder looks squared off, arm held away",
             "from the body, can't move it, after a fall or twist.",
             "",
             "1. Lie them on their back, relaxed. Give pain medicine.",
             "2. Elbow against their side, bent at a right angle.",
             "3. Hold the elbow and wrist. VERY slowly turn the",
             "    forearm outward, like opening a door — over",
             "    5–10 minutes. Stop whenever it hurts; wait, go on.",
             "4. It often slips back in with a clunk by the time the",
             "    forearm points out to the side.",
             "5. Then bring the forearm across the belly; put on a",
             "    sling for 2–3 weeks. Check feeling in the arm."]
    for i, t in enumerate(steps):
        s.text(390, 90 + i * 24, t, size=15)
    s.text(390, 385, "Never yank or use force. Don't try if a fracture is likely.", size=14, weight="bold", fill=RED)
    s.save(OUT / "shoulder-reduction.svg")


def chest_seal():
    s = SVG(780, 360, "Sucking chest wound: seal on three sides")
    s.path("M80,320 L80,120 Q80,70 140,64 L340,64 Q400,70 400,120 L400,320 Z", fill=SKIN, stroke=INK)
    s.circle(240, 190, 12, fill="#7a1d25")
    s.rect(180, 130, 120, 120, fill="#d8ecff99", stroke="#4b7aa8", sw=2)
    for x1, y1, x2, y2 in ((180, 130, 300, 130), (180, 130, 180, 250), (300, 130, 300, 250)):
        s.line(x1, y1, x2, y2, stroke="#c9a227", sw=10, cap="butt")
    s.text(240, 275, "bottom side left OPEN", size=14, anchor="middle", fill=RED, weight="bold")
    s.text(240, 115, "tape on 3 sides", size=14, anchor="middle")
    steps = ["A chest wound that bubbles or sucks air as they breathe.",
             "",
             "1. Cover it at once with your gloved hand.",
             "2. Cut plastic (bag, wrapper) at least 5 cm bigger than",
             "    the hole on every side.",
             "3. Tape three sides; leave the bottom side open so",
             "    air can escape but not get in.",
             "4. Sit them up or lay them on the injured side.",
             "5. If breathing gets worse: lift the seal for a",
             "    moment to let air out, then re-seal."]
    for i, t in enumerate(steps):
        s.text(430, 92 + i * 24, t, size=15)
    s.save(OUT / "chest-seal.svg")


def stretcher():
    s = SVG(780, 360, "Improvised stretcher: two poles and a blanket")
    for i, (x, label) in enumerate([(40, "1. Blanket flat, a pole\n    one-third across"), (290, "2. Fold over the pole,\n    second pole on top"), (540, "3. Fold the rest over.\n    Body weight holds it")]):
        s.rect(x, 100, 200, 150, fill="#9fb9d9", stroke=INK, rx=4)
        s.line(x + 66, 80, x + 66, 270, stroke="#6b4b2a", sw=10)
        if i >= 1:
            s.rect(x + 66, 100, 134, 150, fill="#7f9fc6", stroke=INK)
            s.line(x + 150, 80, x + 150, 270, stroke="#6b4b2a", sw=10)
        if i == 2:
            s.rect(x, 100, 150, 150, fill="#6d8fba", stroke=INK)
            s.line(x + 66, 80, x + 66, 270, stroke="#6b4b2a", sw=10)
            s.line(x + 150, 80, x + 150, 270, stroke="#6b4b2a", sw=10)
        s.text(x, 298, label, size=14)
    s.text(40, 352, "Also: two poles through the sleeves of 2–3 buttoned jackets. Test it with a healthy person first.",
           size=14, fill=MUTED)
    s.save(OUT / "stretcher.svg")


for fn in (irrigation, butterfly, sutures, packing, tourniquet, splints, shoulder, chest_seal, stretcher):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
