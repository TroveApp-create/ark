"""Diagrams for content/build/vehicle-maintenance.md.  python3 tools/diagrams/vehicles.py"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE, YELLOW  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "vehicles"
OUT.mkdir(parents=True, exist_ok=True)
BODY, TIRE, RIM, METAL = "#5b7db1", "#2b2b2b", "#b9bec4", "#8f969c"


def wheel(s, cx, cy, r=34, lugs=5, nuts=True, flat=False):
    if flat:
        s.path(f"M{cx - r},{cy} A{r},{r} 0 0 1 {cx + r},{cy} L{cx + r * 0.95},{cy + r * 0.7} L{cx - r * 0.95},{cy + r * 0.7} Z", fill=TIRE)
    else:
        s.circle(cx, cy, r, fill=TIRE)
    s.circle(cx, cy - (4 if flat else 0), r * 0.58, fill=RIM, stroke="#777", sw=1.5)
    if nuts:
        for k in range(lugs):
            a = math.radians(-90 + k * 360 / lugs)
            s.circle(cx + r * 0.36 * math.cos(a), cy - (4 if flat else 0) + r * 0.36 * math.sin(a), 3.5, fill="#555")


def car(s, x, y, lifted=0, flat=False, spare=False, jack=False, nowheel=False):
    """Side view, front to the left; (x,y) = ground under the front wheel."""
    y2 = y - lifted
    s.path(f"M{x - 45},{y2 - 30} L{x - 40},{y2 - 62} L{x + 20},{y2 - 66} L{x + 55},{y2 - 100} L{x + 150},{y2 - 100} L{x + 190},{y2 - 66} "
           f"L{x + 245},{y2 - 60} L{x + 250},{y2 - 30} Z", fill=BODY, stroke=INK)
    s.path(f"M{x + 62},{y2 - 92} L{x + 100},{y2 - 92} L{x + 100},{y2 - 68} L{x + 40},{y2 - 68} Z", fill="#cfe3f2", stroke=INK, sw=1.5)
    s.path(f"M{x + 110},{y2 - 92} L{x + 145},{y2 - 92} L{x + 175},{y2 - 68} L{x + 110},{y2 - 68} Z", fill="#cfe3f2", stroke=INK, sw=1.5)
    if nowheel:   # just the hub with its studs
        s.circle(x, y - 34 - lifted, 14, fill=METAL, stroke=INK)
        for k in range(5):
            a = math.radians(-90 + k * 72)
            s.circle(x + 9 * math.cos(a), y - 34 - lifted + 9 * math.sin(a), 2.5, fill="#444")
    else:
        wheel(s, x, y - 34 - (lifted if lifted > 0 else 0), flat=flat and not spare)
    wheel(s, x + 200, y - 34)
    if jack:
        s.rect(x + 22, y - 14, 30, 14, fill=RED, stroke=INK, sw=1.5)
        s.path(f"M{x + 26},{y - 14} L{x + 37},{y2 - 30} L{x + 48},{y - 14}", stroke=RED, sw=4)


def tire_change():
    s = SVG(800, 900, "Changing a flat tire")
    steps = [
        ("Park on flat, firm ground. Hazards on, parking", "brake on, in Park (or 1st gear). Wedge the wheel", "diagonally opposite."),
        ("Pry off the hub cap. LOOSEN each nut half a", "turn — counterclockwise, while the tire is", "still on the ground (it won't spin)."),
        ("Put the jack under the JACK POINT next to the", "flat (see your manual: usually a notch on the", "metal ridge under the door). Raise it."),
        ("Raise until the flat is 3–5 cm off the ground", "(a full tire needs more room). Never put any", "part of your body under the car."),
        ("Remove the nuts (keep them in a cap) and pull", "the wheel straight off. Lay it flat under the", "car as a safety block."),
        ("Lift the spare onto the studs, valve facing out.", "Screw all nuts on by hand, cone side in,", "then snug them with the wrench."),
        ("Lower the car fully and remove the jack.", "Now tighten HARD in a star pattern", "(see next picture)."),
        ("Check spare pressure. Small \"donut\" spares:", "max 80 km/h (50 mph). Re-tighten the nuts", "after 50 km. Get the flat repaired."),
    ]
    for i, lines in enumerate(steps):
        col, row = i % 2, i // 2
        x0, y0 = 20 + col * 390, 50 + row * 210
        s.rect(x0, y0, 370, 200, fill="#fff", stroke="#ddd", rx=12)
        gx, gy = x0 + 90, y0 + 138
        s.line(x0 + 10, gy, x0 + 360, gy, stroke=MUTED, sw=2)
        if i == 0:
            car(s, gx, gy, flat=True)
            s.path(f"M{gx + 215},{gy} l14,-16 l0,16 Z", fill=YELLOW, stroke=INK)
        elif i == 1:
            wheel(s, gx + 40, gy - 40, r=38, flat=True)
            s.path(f"M{gx + 40},{gy - 80} A40,40 0 0 0 {gx},{gy - 40}", stroke=RED, sw=3)
            s.arrow(gx + 4, gy - 52, gx, gy - 40, stroke=RED, sw=3)
            s.line(gx + 54, gy - 50, gx + 110, gy - 90, stroke="#444", sw=7)
            s.text(gx + 130, gy - 40, "lefty-loosey", size=13, fill=RED, weight="bold")
        elif i in (2, 3):
            car(s, gx, gy, lifted=0 if i == 2 else 16, flat=True, jack=True)
        elif i == 4:
            car(s, gx, gy, lifted=16, jack=True, nowheel=True)
            wheel(s, gx - 50, gy - 10, r=24, flat=True)
        elif i == 5:
            car(s, gx, gy, lifted=16, spare=True, jack=True)
        else:
            car(s, gx, gy, spare=True)
        for k, t in enumerate(lines):
            s.text(x0 + 46, y0 + 20 + k * 0, "", size=1)
        for k, t in enumerate(lines):
            s.text(x0 + 46 if k == 0 else x0 + 14, y0 + 27 + k * 0 if k == 0 else y0 + 27, "", size=1)
        s.badge(x0 + 22, y0 + 22, i + 1, fill=ORANGE)
        txt_y = y0 + 160
        for k, t in enumerate(lines):
            s.text(x0 + 14, txt_y + k * 16 - 0, t, size=12.5)
    s.save(OUT / "tire-change.svg")


def star_pattern():
    s = SVG(780, 340, "Tighten wheel nuts in a star pattern")
    for cx, lugs, order in ((180, 5, [0, 2, 4, 1, 3]), (520, 4, [0, 2, 1, 3])):
        s.circle(cx, 180, 120, fill=TIRE)
        s.circle(cx, 180, 75, fill=RIM, stroke="#777")
        pos = []
        for k in range(lugs):
            a = math.radians(-90 + k * 360 / lugs)
            pos.append((cx + 45 * math.cos(a), 180 + 45 * math.sin(a)))
        for n, k in enumerate(order):
            if n:
                (x1, y1), (x2, y2) = pos[order[n - 1]], pos[k]
                s.line(x1, y1, x2, y2, stroke=ORANGE, sw=2, dash="5,4")
        for n, k in enumerate(order):
            x, y = pos[k]
            s.circle(x, y, 13, fill="#444")
            s.text(x, y + 5, str(n + 1), size=14, weight="bold", anchor="middle", fill="#fff")
        s.text(cx, 325, f"{lugs} nuts", size=15, anchor="middle", weight="bold")
    s.text(650, 120, "Go round twice:", size=14, weight="bold")
    s.text(650, 142, "first snug,", size=14)
    s.text(650, 164, "then fully tight", size=14)
    s.text(650, 186, "(about 110 N·m /", size=14)
    s.text(650, 208, "80 ft·lb for cars)", size=14)
    s.save(OUT / "lug-star-pattern.svg")


def four_stroke():
    s = SVG(800, 360, "How a four-stroke engine works")
    names = [("1. Intake", "piston down, fuel + air in", BLUE), ("2. Compression", "piston up, squeezes it", ORANGE),
             ("3. Power", "spark (or heat in a diesel) — BANG, piston pushed down", RED), ("4. Exhaust", "piston up, burnt gas out", MUTED)]
    for i, (t, sub, col) in enumerate(names):
        x = 30 + i * 190
        down = i in (0, 2)
        s.rect(x + 40, 70, 90, 170, fill="#eee", stroke=INK, sw=3)
        py = 170 if down else 100
        s.rect(x + 44, py, 82, 40, fill=METAL, stroke=INK)
        s.line(x + 85, py + 40, x + 85, 270, stroke="#555", sw=6)
        s.circle(x + 85, 285, 18, fill="none", stroke="#555", sw=4)
        if i == 0:
            s.path(f"M{x + 50},70 L{x + 60},55", stroke=BLUE, sw=5)
            s.arrow(x + 40, 40, x + 60, 75, stroke=BLUE, sw=2)
        if i == 2:
            s.path(f"M{x + 85},72 l-8,22 l10,-4 l-6,22", stroke=RED, sw=3)
            for k in range(6):
                s.circle(x + 60 + k * 10, 130 + (k % 2) * 12, 6, fill=ORANGE)
        if i == 3:
            s.arrow(x + 115, 70, x + 135, 40, stroke=MUTED, sw=2)
        if i == 1:
            for k in range(5):
                s.circle(x + 60 + k * 12, 88, 4, fill=BLUE)
        s.text(x + 85, 330, t, size=15, weight="bold", anchor="middle", fill=col)
        s.text(x + 85, 350, sub if len(sub) < 28 else "spark/heat: BANG, pushed down", size=12, anchor="middle", fill=MUTED)
    s.save(OUT / "four-stroke.svg")


def dipstick():
    s = SVG(780, 260, "Checking engine oil")
    s.rect(60, 100, 520, 14, fill="#c9c9c9", stroke=INK, rx=7)
    s.path("M580,92 Q620,107 580,122", fill=YELLOW, stroke=INK)
    s.rect(60, 100, 200, 14, fill="#7a5c1e", rx=7)
    for x, lab in ((120, "ADD / MIN"), (230, "FULL / MAX")):
        s.circle(x, 107, 5, fill=INK)
        s.text(x, 90, lab, size=13, anchor="middle", weight="bold")
    s.rect(120, 98, 110, 18, fill="none", stroke=GREEN, sw=2)
    s.text(175, 140, "oil should be between the marks", size=13, anchor="middle", fill=GREEN)
    lines = ["1. Engine off for 5 minutes, car on level ground.",
             "2. Pull the dipstick (yellow handle), wipe it clean, push it fully back in.",
             "3. Pull it out again and read the level. Add oil a little at a time.",
             "Oil color: honey-brown = fine; black = change soon; milky/creamy = coolant leak (head gasket) — don't drive."]
    for i, t in enumerate(lines):
        s.text(40, 180 + i * 20, t, size=13.5, weight="bold" if i == 3 else "normal", fill=RED if i == 3 else INK)
    s.save(OUT / "dipstick.svg")


def jump_start():
    s = SVG(780, 380, "Jump-starting: the cable order")
    for x, label in ((80, "DEAD battery"), (480, "GOOD battery (running car)")):
        s.rect(x, 140, 200, 110, fill="#333", stroke=INK, rx=8)
        s.rect(x + 25, 122, 30, 18, fill=RED, stroke=INK)
        s.rect(x + 145, 122, 30, 18, fill="#111", stroke=INK)
        s.text(x + 40, 115, "+", size=22, weight="bold", anchor="middle", fill=RED)
        s.text(x + 160, 115, "−", size=22, weight="bold", anchor="middle")
        s.text(x + 100, 200, label.split(" (")[0], size=14, anchor="middle", fill="#fff", weight="bold")
        if "(" in label:
            s.text(x + 100, 220, "(" + label.split(" (")[1], size=13, anchor="middle", fill="#ddd")
    s.path("M120,122 Q300,40 520,122", stroke=RED, sw=6)
    s.path("M640,122 C720,120 740,200 720,280 C700,330 560,326 410,325", stroke="#111", sw=6)
    s.rect(330, 305, 80, 40, fill=METAL, stroke=INK, rx=6)
    s.text(370, 365, "bare metal on the dead car's engine, away from the battery", size=13, anchor="middle")
    for n, (x, y) in enumerate(((120, 100), (520, 100), (640, 100), (370, 300)), 1):
        s.badge(x, y - 8, n, fill=ORANGE)
    s.text(40, 290, "Disconnect in the", size=13)
    s.text(40, 306, "reverse order: 4, 3, 2, 1.", size=13)
    s.text(40, 330, "Start the good car, wait 3 min,", size=13)
    s.text(40, 346, "then try the dead one.", size=13)
    s.save(OUT / "jump-start.svg")


def disc_brake():
    s = SVG(780, 340, "Disc brake: the parts you replace")
    s.circle(220, 180, 120, fill="#c7ccd1", stroke=INK, sw=3)
    s.circle(220, 180, 50, fill="#9aa1a8", stroke=INK)
    for k in range(5):
        a = math.radians(-90 + k * 72)
        s.circle(220 + 28 * math.cos(a), 180 + 28 * math.sin(a), 5, fill="#555")
    s.path("M290,70 Q360,90 350,180 Q360,270 290,290 L270,250 Q320,240 315,180 Q320,120 270,110 Z", fill="#c0392b", stroke=INK)
    s.rect(300, 110, 12, 140, fill="#555")
    s.text(420, 80, "Rotor (disc): spins with the wheel.", size=14)
    s.text(420, 100, "Replace if grooved deep or thinner than", size=14)
    s.text(420, 118, "the minimum stamped on it.", size=14)
    s.text(420, 160, "Caliper (red): squeezes the pads", size=14)
    s.text(420, 178, "against the rotor when you brake.", size=14)
    s.text(420, 220, "Pads (dark): wear out. Replace when", size=14)
    s.text(420, 238, "under 3 mm of material, or if they", size=14)
    s.text(420, 256, "squeal or grind.", size=14)
    s.text(420, 300, "Brake fluid: clear-amber is good; dark = change.", size=14, weight="bold")
    s.save(OUT / "disc-brake.svg")


def no_start():
    s = SVG(800, 470, "Car won't start? Follow the clues")
    boxes = [
        (30, 60, "Nothing at all: no lights, no click", "Dead battery or bad connection. Clean & tighten terminals; jump-start; check main fuse.", RED),
        (30, 165, "Rapid clicking, dim lights", "Weak battery. Charge or jump-start. If it dies again: test the alternator (13.8–14.7 V running).", ORANGE),
        (30, 270, "One loud click, lights fine", "Starter motor or its relay/wiring. Tap the starter with a hammer handle while a helper turns the key.", ORANGE),
        (420, 60, "Cranks normally but won't start", "Missing fuel or spark (gasoline) — or fuel/air (diesel). Check the boxes below.", BLUE),
        (420, 165, "Smell fuel? Check SPARK", "Pull a plug, connect its wire, touch the plug to metal, crank: blue spark = OK. No spark: coil, fuse, crank sensor.", BLUE),
        (420, 270, "No fuel smell? Check FUEL", "Listen for the pump hum at key-on; check pump fuse/relay; old fuel; empty tank; clogged filter.", BLUE),
        (225, 375, "Diesel cranks, won't start", "Wait for glow plugs (cold); air in the fuel — bleed it; gelled fuel in cold; water in filter.", GREEN),
    ]
    for x, y, head, body, col in boxes:
        s.rect(x, y, 350, 92, fill="#fff", stroke=col, sw=3, rx=12)
        s.text(x + 14, y + 26, head, size=15, weight="bold", fill=col)
        words, line, ly = body.split(), "", y + 48
        for w in words:
            if len(line + w) > 48:
                s.text(x + 14, ly, line.strip(), size=13)
                line, ly = "", ly + 17
            line += w + " "
        s.text(x + 14, ly, line.strip(), size=13)
    s.save(OUT / "no-start.svg")


for fn in (tire_change, star_pattern, four_stroke, dipstick, jump_start, disc_brake, no_start):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
