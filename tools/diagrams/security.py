"""Diagrams for content/build/perimeter-and-walls.md.  python3 tools/diagrams/security.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE, YELLOW  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "security"
OUT.mkdir(parents=True, exist_ok=True)
BLOCK, MORTAR, STONE, EARTH, WOOD, CONC = "#b9b4aa", "#e6e1d6", "#9b958a", "#a07a4f", "#a8763f", "#c8c4bb"


def layers():
    s = SVG(780, 600, "Layered defense: slow them down, see them coming")
    rings = [(250, "#e8f1e0", "1. Outer: observation, warning", GREEN), (195, "#f4ecd5", "2. Fence, ditch, hedge, gate", ORANGE),
             (140, "#f3dcd2", "3. Wall / yard, lighting, dogs", RED), (80, "#e9e5f2", "4. Hardened house", BLUE)]
    for r, fill, label, col in rings:
        s.ellipse(390, 300, r * 1.4, r, fill=fill, stroke=col, sw=3)
    s.rect(355, 275, 70, 50, fill="#d9cdb8", stroke=INK)
    s.path("M350,277 L390,248 L430,277 Z", fill="#8a5a2b", stroke=INK)
    s.text(390, 345, "safe room", size=11, anchor="middle", fill=MUTED)
    for (r, fill, label, col), y in zip(rings, (82, 137, 195, 372)):
        s.text(390, y, label, size=15, anchor="middle", weight="bold", fill=col, halo=True)
    s.text(40, 585, "Each layer buys time and warning. Most trouble is deterred by the first two: people choose easier targets.", size=14)
    s.save(OUT / "layers.svg")


def block_wall():
    s = SVG(780, 460, "Concrete block wall: footing, reinforcing, running bond")
    s.rect(60, 330, 380, 50, fill="#8d8a84", stroke=INK)
    s.text(250, 362, "concrete footing: twice the wall's width, below frost depth", size=12, anchor="middle", fill="#fff")
    s.rect(40, 380, 420, 60, fill=EARTH)
    for row in range(6):
        y = 330 - (row + 1) * 40
        off = 0 if row % 2 == 0 else -40
        for k in range(-1, 6):
            x = 60 + off + k * 80
            x0, x1 = max(x, 60), min(x + 78, 440)
            if x1 > x0:
                s.rect(x0, y, x1 - x0, 38, fill=BLOCK, stroke=INK, sw=1.5)
    for x in (100, 260, 420):
        s.line(x, 382, x, 95, stroke=RED, sw=4)
    s.rect(60, 82, 380, 14, fill=CONC, stroke=INK)
    s.text(480, 110, "Cap: solid block or concrete", size=14)
    s.text(480, 150, "Rebar (red) every 80–120 cm", size=14, fill=RED, weight="bold")
    s.text(480, 170, "from the footing up; fill those", size=14)
    s.text(480, 190, "cells solid with concrete", size=14)
    s.text(480, 230, "Running bond: each block", size=14)
    s.text(480, 250, "centered over the joint below", size=14)
    s.text(480, 290, "Mortar joints 1 cm; check every", size=14)
    s.text(480, 310, "course with level and string line", size=14)
    s.save(OUT / "block-wall.svg")


def dry_stone():
    s = SVG(780, 420, "Dry stone wall (no mortar): batter, through-stones, hearting")
    s.path("M120,360 L200,100 L320,100 L400,360 Z", fill="#efe9de", stroke=INK)
    import random
    r = random.Random(4)
    for row in range(9):
        y = 340 - row * 28
        half = 140 - row * 9
        x = 260 - half
        while x < 260 + half - 10:
            w = r.randint(30, 55)
            w = min(w, 260 + half - x)
            if row % 3 == 2 and x < 260 - half + 5:
                s.rect(x - 10, y - 24, 2 * half + 20, 20, fill="#7d776c", stroke=INK, sw=1.5)
                break
            s.rect(x, y - 24, w - 3, 22, fill=STONE, stroke=INK, sw=1.2, rx=4)
            x += w
    for k in range(25):
        s.circle(225 + r.randint(0, 70), 120 + r.randint(0, 220), 3, fill="#6b665d")
    s.rect(180, 76, 160, 24, fill="#7d776c", stroke=INK, rx=4)
    s.text(430, 90, "Cope stones on top", size=14)
    s.text(430, 140, "Through-stones span the whole", size=14, weight="bold")
    s.text(430, 160, "width every 50–60 cm of height", size=14)
    s.text(430, 200, "Hearting: pack small stones", size=14, weight="bold")
    s.text(430, 220, "tightly in the middle", size=14)
    s.text(430, 260, "Batter: lean both faces in about", size=14, weight="bold")
    s.text(430, 280, "1 cm per 6 cm of height", size=14)
    s.text(430, 320, "Base twice as wide as the top;", size=14)
    s.text(430, 340, "biggest stones at the bottom", size=14)
    s.save(OUT / "dry-stone.svg")


def earthbag():
    s = SVG(780, 380, "Earthbag wall: soil in bags, barbed wire between rows")
    for row in range(6):
        y = 320 - row * 42
        off = 0 if row % 2 == 0 else 45
        for k in range(5):
            x = 80 + off + k * 90
            if x + 88 > 560:
                continue
            s.rect(x, y - 38, 86, 38, fill="#d8c79a", stroke=INK, rx=14)
        s.path(f"M80,{y - 39} " + " ".join(f"l8,-3 l8,3" for _ in range(28)), stroke="#555", sw=1.5)
    s.rect(70, 320, 500, 30, fill="#8d8a84", stroke=INK)
    s.text(320, 340, "gravel-bag base in a trench", size=12, anchor="middle", fill="#fff")
    s.text(600, 100, "• Fill bags with damp soil", size=13)
    s.text(600, 120, "  (some clay helps)", size=13)
    s.text(600, 145, "• Tamp each bag flat", size=13)
    s.text(600, 170, "• Stagger joints", size=13)
    s.text(600, 195, "• 2 strands of barbed", size=13)
    s.text(600, 215, "  wire between rows", size=13)
    s.text(600, 240, "• Plaster with lime/earth", size=13)
    s.text(600, 260, "  — bags rot in sunlight", size=13)
    s.text(600, 285, "• Very bullet-resistant", size=13)
    s.save(OUT / "earthbag.svg")


def palisade():
    s = SVG(780, 380, "Log palisade: posts set deep, rails, points up")
    s.rect(40, 290, 700, 70, fill=EARTH)
    for k in range(14):
        x = 70 + k * 36
        s.rect(x, 90, 30, 250, fill=WOOD, stroke=INK, sw=1.5)
        s.path(f"M{x},90 L{x + 15},70 L{x + 30},90 Z", fill=WOOD, stroke=INK, sw=1.5)
    for y in (130, 240):
        s.rect(60, y, 520, 14, fill="#7a5530", stroke=INK)
    s.line(40, 290, 740, 290, stroke="#5c3d22", sw=2)
    s.text(600, 120, "Posts 15–25 cm thick,", size=14)
    s.text(600, 140, "touching, ⅓ of length buried", size=14)
    s.text(600, 180, "Two rails, spiked or", size=14)
    s.text(600, 200, "lashed to every post", size=14)
    s.text(600, 240, "Char or tar the buried", size=14)
    s.text(600, 260, "part to slow rot", size=14)
    s.text(600, 320, "Rot-resistant woods:", size=13, fill="#fff")
    s.text(600, 338, "black locust, cedar, oak", size=13, fill="#fff")
    s.save(OUT / "palisade.svg")


def door_hardening():
    s = SVG(780, 400, "Hardening a door: where doors actually fail")
    s.rect(140, 60, 220, 320, fill="#d9b98a", stroke=INK, sw=3)
    s.rect(110, 50, 30, 340, fill="#a8763f", stroke=INK)
    s.circle(330, 220, 8, fill=YELLOW, stroke=INK)
    s.rect(355, 205, 40, 30, fill="#888", stroke=INK)
    for y in (80, 220, 350):
        s.rect(136, y, 12, 30, fill="#666")
    s.line(150, 300, 360, 300, stroke="#555", sw=8)
    s.rect(360, 290, 40, 20, fill="#555")
    s.text(420, 90, "1. Hinges: 7–8 cm (3 in) screws into", size=14)
    s.text(420, 108, "   the wall framing, not just the frame", size=14)
    s.text(420, 150, "2. Strike plate: heavy metal plate with", size=14)
    s.text(420, 168, "   long screws — kicks split the frame here", size=14)
    s.text(420, 210, "3. Deadbolt: 2.5 cm (1 in) throw", size=14)
    s.text(420, 252, "4. Bar brackets: a 2×4 or steel bar", size=14)
    s.text(420, 270, "   across the door at night", size=14)
    s.text(420, 312, "5. Solid core or steel door; no glass", size=14)
    s.text(420, 330, "   within arm's reach of the lock", size=14)
    s.save(OUT / "door-hardening.svg")


def tripwire_alarm():
    s = SVG(780, 300, "Non-harmful tripwire alarm (warning only)")
    s.line(60, 230, 720, 230, stroke=EARTH, sw=4)
    s.rect(80, 130, 16, 100, fill=WOOD)
    s.rect(640, 130, 16, 100, fill=WOOD)
    s.line(96, 200, 640, 200, stroke="#444", sw=1.5, dash="3,3")
    s.text(360, 190, "thin fishing line, 15–20 cm off the ground, across a path", size=13, anchor="middle")
    s.rect(96, 160, 60, 40, fill="#ddd", stroke=INK, rx=6)
    s.text(126, 150, "alarm / cans", size=12, anchor="middle")
    for k in range(4):
        s.rect(100 + k * 14, 205, 10, 18, fill="#bbb", stroke=INK, rx=2)
    s.text(40, 270, "Pulling the line drops a bundle of cans with pebbles, or pulls the pin from a battery door alarm.", size=13)
    s.text(40, 290, "Never rig anything that can injure: it's illegal and hurts your own family, kids and helpers too.", size=13, weight="bold", fill=RED)
    s.save(OUT / "tripwire-alarm.svg")


for fn in (layers, block_wall, dry_stone, earthbag, palisade, door_hardening, tripwire_alarm):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
