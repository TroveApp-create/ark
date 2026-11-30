"""Diagrams for content/technology/radio-control.md.  python3 tools/diagrams/rc.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE, YELLOW  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "rc"
OUT.mkdir(parents=True, exist_ok=True)


def box(s, x, y, w, h, title, sub="", col=BLUE):
    s.rect(x, y, w, h, fill="#fff", stroke=col, sw=3, rx=10)
    s.text(x + w / 2, y + 26, title, size=15, weight="bold", anchor="middle", fill=col)
    if sub:
        s.text(x + w / 2, y + 46, sub, size=12, anchor="middle", fill=MUTED)


def system():
    s = SVG(800, 380, "How an RC car works")
    box(s, 30, 140, 150, 80, "Transmitter", "your sticks/wheel", ORANGE)
    s.path("M200,160 q20,-20 0,-40 M215,170 q35,-35 0,-70 M230,180 q50,-50 0,-100", stroke=ORANGE, sw=2)
    s.text(215, 70, "2.4 GHz radio", size=13, anchor="middle", fill=ORANGE)
    box(s, 290, 140, 150, 80, "Receiver", "decodes channels", BLUE)
    box(s, 540, 50, 220, 70, "Servo (ch 1)", "turns the steering", GREEN)
    box(s, 540, 145, 220, 70, "ESC (ch 2)", "speed controller", GREEN)
    box(s, 540, 250, 220, 70, "Motor", "drives the wheels", GREEN)
    s.arrow(440, 165, 540, 90, stroke=INK, sw=2)
    s.arrow(440, 185, 540, 180, stroke=INK, sw=2)
    s.arrow(650, 215, 650, 250, stroke=INK, sw=3)
    box(s, 290, 270, 150, 70, "Battery", "powers ESC + all", RED)
    s.arrow(440, 300, 540, 200, stroke=RED, sw=2)
    s.text(365, 365, "The ESC's built-in BEC feeds 5–6 V back to the receiver and servo.", size=13, anchor="middle", fill=MUTED)
    s.save(OUT / "rc-system.svg")


def servo_signal():
    s = SVG(800, 360, "The servo signal: pulse width = position")
    rows = [("1.0 ms", "full left", 1.0), ("1.5 ms", "center", 1.5), ("2.0 ms", "full right", 2.0)]
    for i, (lab, pos, ms) in enumerate(rows):
        y = 100 + i * 80
        s.text(40, y - 10, lab, size=15, weight="bold")
        s.text(40, y + 10, pos, size=13, fill=MUTED)
        x = 140
        path = f"M{x},{y + 20}"
        for k in range(3):
            w = ms * 40
            path += f" L{x},{y - 10} L{x + w},{y - 10} L{x + w},{y + 20} L{x + 400 / 3},{y + 20}"
            x += 400 / 3 * 1
        s.path(path, stroke=BLUE, sw=3)
        cx = 650
        s.circle(cx, y + 5, 26, fill="#eee", stroke=INK)
        import math
        ang = {1.0: -150, 1.5: -90, 2.0: -30}[ms]
        s.line(cx, y + 5, cx + 26 * math.cos(math.radians(ang)), y + 5 + 26 * math.sin(math.radians(ang)), stroke=RED, sw=4)
    s.text(340, 330, "A pulse is sent every 20 ms (50 times a second). Pulses drawn wider than scale.", size=14, anchor="middle")
    s.save(OUT / "servo-signal.svg")


def servo_wires():
    s = SVG(780, 260, "Servo and receiver plug wiring")
    for k, (col, name, txt) in enumerate((("#5a3a22", "brown / black", "ground (−)"), ("#c0392b", "red (middle)", "+5 to 6 V"),
                                          ("#e6b400", "orange / yellow / white", "signal"))):
        y = 90 + k * 50
        s.line(80, y, 380, y, stroke=col, sw=10)
        s.text(400, y + 5, name, size=15, weight="bold")
        s.text(620, y + 5, txt, size=15)
    s.rect(40, 70, 40, 140, fill="#222", rx=4)
    s.text(60, 235, "plug", size=12, anchor="middle", fill=MUTED)
    s.text(40, 250, "Red is always in the middle, so a plug in backwards usually just doesn't work — it rarely damages anything.", size=12, fill=MUTED)
    s.save(OUT / "servo-wires.svg")


def lipo():
    s = SVG(780, 330, "LiPo battery: safe voltages per cell")
    x0, x1, y = 80, 700, 150
    v = lambda volts: x0 + (volts - 2.8) / (4.4 - 2.8) * (x1 - x0)
    for a, b, col, lab in ((2.8, 3.0, RED, "DAMAGED"), (3.0, 3.5, ORANGE, "stop using"), (3.5, 4.2, GREEN, "use range"), (4.2, 4.4, RED, "OVERCHARGED — fire risk")):
        s.rect(v(a), y - 20, v(b) - v(a), 40, fill=col)
        s.text((v(a) + v(b)) / 2, y + 45, lab, size=13, anchor="middle", weight="bold", fill=col)
    for volts in (3.0, 3.5, 3.8, 4.2):
        s.line(v(volts), y - 30, v(volts), y + 25, stroke=INK, sw=2)
        s.text(v(volts), y - 38, f"{volts} V", size=13, anchor="middle")
    s.text(v(3.8), y - 58, "store at 3.8 V", size=13, anchor="middle", fill=BLUE, weight="bold")
    lines = ["2S pack = 2 cells (7.4 V nominal, 8.4 V full) · 3S = 11.1 V nominal, 12.6 V full",
             "Charge with a balance charger only, on a non-flammable surface, never unattended.",
             "Puffy, dented or hot battery: stop, put it outside in sand or a metal bucket."]
    for i, t in enumerate(lines):
        s.text(40, 250 + i * 22, t, size=14, weight="bold" if i == 2 else "normal", fill=RED if i == 2 else INK)
    s.save(OUT / "lipo-voltages.svg")


def steering():
    s = SVG(780, 340, "Steering linkage (seen from above)")
    s.rect(300, 140, 160, 60, fill="#ddd", stroke=INK, rx=6)
    s.text(380, 175, "servo", size=14, anchor="middle")
    s.line(380, 140, 380, 110, stroke=INK, sw=6)
    s.line(380, 110, 300, 110, stroke=RED, sw=4)
    s.line(380, 110, 460, 110, stroke=RED, sw=4)
    for x, d in ((160, 1), (600, -1)):
        s.rect(x - 15, 60, 30, 100, fill="#2b2b2b", rx=8)
        s.line(x, 110, x + d * 50, 110, stroke=INK, sw=5)
        s.circle(x, 110, 6, fill=YELLOW, stroke=INK)
    s.line(210, 110, 300, 110, stroke=RED, sw=4)
    s.line(460, 110, 550, 110, stroke=RED, sw=4)
    s.text(380, 95, "servo horn", size=13, anchor="middle")
    s.text(250, 98, "tie rod", size=13, anchor="middle", fill=RED)
    s.text(505, 98, "tie rod", size=13, anchor="middle", fill=RED)
    s.text(160, 185, "wheel pivots", size=13, anchor="middle")
    s.text(40, 250, "• Center the servo (1.5 ms / trim at zero) before attaching the horn, with wheels straight.", size=14)
    s.text(40, 274, "• Use a servo saver (spring link) so crashes don't strip the servo gears.", size=14)
    s.text(40, 298, "• Set end points (travel) so the servo doesn't strain at full lock.", size=14)
    s.save(OUT / "steering.svg")


def diy_link():
    s = SVG(800, 400, "Make your own remote control with two Arduinos")
    box(s, 30, 60, 200, 90, "Arduino #1", "transmitter", ORANGE)
    box(s, 30, 200, 200, 80, "Joystick module", "2 knobs → A0, A1", ORANGE)
    s.arrow(130, 200, 130, 150, stroke=INK, sw=2)
    box(s, 280, 60, 160, 90, "nRF24L01", "2.4 GHz radio", ORANGE)
    s.arrow(230, 105, 280, 105, stroke=INK, sw=2)
    s.path("M450,90 q20,15 0,30 M465,80 q30,25 0,50", stroke=BLUE, sw=2)
    box(s, 510, 60, 160, 90, "nRF24L01", "2.4 GHz radio", GREEN)
    box(s, 510, 200, 160, 80, "Arduino #2", "receiver", GREEN)
    s.arrow(590, 150, 590, 200, stroke=INK, sw=2)
    box(s, 380, 310, 140, 60, "Servo", "pin 9", GREEN)
    box(s, 600, 310, 160, 60, "ESC / relay", "pin 10", GREEN)
    s.arrow(560, 280, 450, 310, stroke=INK, sw=2)
    s.arrow(620, 280, 680, 310, stroke=INK, sw=2)
    s.text(40, 330, "nRF24L01 runs on 3.3 V only", size=13, fill=RED, weight="bold")
    s.text(40, 350, "(add a 10 µF capacitor across", size=13)
    s.text(40, 368, "its power pins for reliability)", size=13)
    s.save(OUT / "diy-link.svg")


for fn in (system, servo_signal, servo_wires, lipo, steering, diy_link):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
