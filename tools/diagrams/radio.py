"""Diagrams for content/technology/radios.md.  python3 tools/diagrams/radio.py"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "radio"
OUT.mkdir(parents=True, exist_ok=True)
COPPER, WOOD = "#b87333", "#c99a5b"


def waves():
    s = SVG(780, 360, "Radio waves: frequency and wavelength")
    for row, (y, cycles, col, label) in enumerate([(120, 3, BLUE, "Low frequency → long waves (AM, shortwave): travel far, bend around the Earth"),
                                                    (250, 9, ORANGE, "High frequency → short waves (FM, walkie-talkies, Wi-Fi): line of sight")]):
        pts = [(60 + x, y + 35 * math.sin(x / 600 * cycles * 2 * math.pi)) for x in range(0, 601, 3)]
        s.path("M" + " L".join(f"{x:.1f},{yy:.1f}" for x, yy in pts), stroke=col, sw=4)
        s.text(60, y - 50, label, size=15)
    x0, x1 = 60, 60 + 600 / 3
    s.arrow(x0 + 50, 170, x1 + 50, 170, stroke=INK, sw=2)
    s.arrow(x1 + 50, 170, x0 + 50, 170, stroke=INK, sw=2)
    s.text((x0 + x1) / 2 + 50, 190, "one wavelength", size=13, anchor="middle", fill=MUTED)
    s.text(390, 335, "Wavelength (meters) = 300 ÷ frequency (MHz).   Example: 146 MHz → about 2 meters.", size=16, anchor="middle", weight="bold")
    s.save(OUT / "waves.svg")


def crystal_schematic():
    s = SVG(780, 400, "Crystal radio (needs no batteries)")
    # antenna
    s.line(80, 60, 80, 130, sw=3)
    s.path("M60,60 L80,90 L100,60", sw=3)
    s.text(110, 70, "long wire antenna 15–30 m, high up", size=14)
    s.line(80, 130, 200, 130, sw=3)
    # coil
    s.line(200, 130, 200, 160, sw=3)
    for k in range(5):
        s.path(f"M200,{160 + k * 20} a12,10 0 0 1 0,20", sw=3, stroke=COPPER)
    s.line(200, 260, 200, 300, sw=3)
    s.text(150, 215, "coil", size=14, anchor="end")
    # variable capacitor
    s.line(200, 130, 320, 130, sw=3)
    s.line(320, 130, 320, 200, sw=3)
    s.line(300, 200, 340, 200, sw=4)
    s.line(300, 212, 340, 212, sw=4)
    s.arrow(296, 228, 346, 186, stroke=RED, sw=2)
    s.line(320, 212, 320, 300, sw=3)
    s.text(355, 210, "tuning capacitor", size=14)
    # diode
    s.line(320, 130, 470, 130, sw=3)
    s.path("M470,118 L470,142 L494,130 Z", fill=INK)
    s.line(496, 116, 496, 144, sw=3)
    s.text(482, 108, "diode (detector)", size=14, anchor="middle")
    s.line(496, 130, 600, 130, sw=3)
    # earphone
    s.circle(600, 200, 26, fill="#ddd", stroke=INK)
    s.line(600, 130, 600, 174, sw=3)
    s.line(600, 226, 600, 300, sw=3)
    s.text(640, 205, "high-impedance", size=14)
    s.text(640, 223, "(crystal) earphone", size=14)
    # ground
    s.line(80, 300, 640, 300, sw=3)
    s.line(360, 300, 360, 330, sw=3)
    for k, w in enumerate((40, 26, 12)):
        s.line(360 - w / 2, 330 + k * 8, 360 + w / 2, 330 + k * 8, sw=3)
    s.text(380, 350, "ground: metal water pipe or a stake driven into damp earth", size=14)
    s.save(OUT / "crystal-radio-schematic.svg")


def crystal_build():
    s = SVG(780, 430, "Building it on a board")
    s.rect(40, 300, 700, 50, fill=WOOD, stroke=INK, rx=6)
    # coil on tube
    s.rect(90, 160, 120, 140, fill="#e8e2d6", stroke=INK, rx=6)
    for k in range(26):
        s.line(90, 168 + k * 5, 210, 168 + k * 5, stroke=COPPER, sw=3)
    s.text(150, 150, "coil: 60–100 turns of thin", size=13, anchor="middle")
    s.text(150, 135, "enamelled wire on a 5–8 cm tube", size=13, anchor="middle")
    # slider tuner
    s.line(220, 165, 220, 295, stroke="#777", sw=3)
    s.text(232, 230, "← or tune with a sliding contact", size=13)
    s.text(232, 248, "   scraped bare along the coil", size=13)
    # capacitor
    s.rect(400, 200, 90, 90, fill="#ccc", stroke=INK, rx=8)
    s.circle(445, 245, 22, fill="#999", stroke=INK)
    s.text(445, 190, "variable capacitor", size=13, anchor="middle")
    s.text(445, 175, "(from an old radio)", size=13, anchor="middle", fill=MUTED)
    # diode
    s.rect(540, 262, 50, 14, fill="#ddd", stroke=INK, rx=4)
    s.rect(578, 262, 6, 14, fill=INK)
    s.text(565, 250, "1N34A diode", size=13, anchor="middle")
    s.text(565, 235, "(stripe toward earphone)", size=13, anchor="middle", fill=MUTED)
    # earphone
    s.circle(690, 230, 20, fill="#ddd", stroke=INK)
    s.line(690, 250, 690, 300, sw=2)
    s.text(690, 200, "earphone", size=13, anchor="middle")
    for x in (120, 180, 445, 565, 690):
        s.circle(x, 300, 5, fill="#888", stroke=INK, sw=1)
    s.text(40, 385, "Terminals: antenna → coil top & capacitor; coil bottom & capacitor → ground; diode from coil top to", size=14)
    s.text(40, 405, "earphone; earphone back to ground. Turn the capacitor slowly — stations come in at different settings.", size=14)
    s.save(OUT / "crystal-radio-build.svg")


def foxhole():
    s = SVG(780, 300, "Foxhole radio detector (no diode needed)")
    s.rect(60, 180, 240, 30, fill="#4a5a6a", stroke=INK, rx=3)
    s.text(180, 235, "razor blade (blued, or heat it", size=14, anchor="middle")
    s.text(180, 253, "in a flame until it turns blue)", size=14, anchor="middle")
    s.line(200, 120, 180, 182, stroke="#999", sw=3)
    s.line(200, 120, 260, 90, stroke="#999", sw=3)
    s.line(180, 172, 176, 186, stroke="#222", sw=5)
    s.text(270, 80, "safety pin holding a", size=14)
    s.text(270, 98, "sharp pencil lead (graphite)", size=14)
    lines = ["The pencil point lightly touching the blue", "oxide on the blade works like a diode.",
             "Move the point around the blade until", "you hear a station clearly.",
             "Soldiers in World War II built these", "from scrap to hear news."]
    for i, t in enumerate(lines):
        s.text(430, 150 + i * 22, t, size=15)
    s.save(OUT / "foxhole-detector.svg")


def dipole():
    s = SVG(780, 340, "Half-wave dipole antenna (any band)")
    s.line(60, 120, 360, 120, stroke=COPPER, sw=5)
    s.line(420, 120, 720, 120, stroke=COPPER, sw=5)
    s.rect(360, 110, 60, 20, fill="#eee", stroke=INK, rx=4)
    s.circle(40, 120, 10, fill="#fff", stroke=INK)
    s.circle(740, 120, 10, fill="#fff", stroke=INK)
    s.line(20, 120, 30, 120, stroke=MUTED, sw=2, dash="4,4")
    s.line(750, 120, 760, 120, stroke=MUTED, sw=2, dash="4,4")
    s.path("M390,130 Q392,220 380,300", stroke="#333", sw=6)
    s.text(400, 300, "coax cable to the radio", size=14)
    s.text(210, 105, "each side: 71 ÷ MHz meters", size=15, anchor="middle", weight="bold")
    s.text(570, 105, "(234 ÷ MHz feet)", size=15, anchor="middle", weight="bold")
    s.text(40, 165, "insulators (plastic, glass, PVC)", size=13, fill=MUTED)
    rows = [("40 m band (7.1 MHz)", "10.0 m (33 ft) each side"), ("80 m band (3.8 MHz)", "18.7 m (61 ft) each side"),
            ("2 m band (146 MHz)", "49 cm (19 in) each side")]
    for i, (a, b) in enumerate(rows):
        s.text(60, 215 + i * 24, a, size=15)
        s.text(260, 215 + i * 24, b, size=15, weight="bold")
    s.text(60, 290, "Higher is better: at least ¼ wavelength up, away from metal.", size=14, fill=MUTED)
    s.save(OUT / "dipole.svg")


def ground_plane():
    s = SVG(780, 360, "Quarter-wave ground-plane antenna (VHF/UHF, e.g. 2 m)")
    s.line(250, 70, 250, 200, stroke=COPPER, sw=5)
    for dx in (-1, 1):
        s.line(250, 200, 250 + dx * 110, 280, stroke=COPPER, sw=5)
    s.line(250, 200, 300, 290, stroke=COPPER, sw=5)
    s.line(250, 200, 200, 290, stroke=COPPER, sw=5)
    s.rect(235, 195, 30, 16, fill="#999", stroke=INK, rx=3)
    s.path("M250,211 Q256,280 240,340", stroke="#333", sw=6)
    s.text(270, 130, "vertical: 71 ÷ MHz ÷ 2 m", size=14)
    s.text(270, 150, "(2 m band: 49 cm / 19 in)", size=14, fill=MUTED)
    s.text(380, 270, "4 radials bent down 45°,", size=14)
    s.text(380, 290, "each a little longer (52 cm)", size=14)
    s.text(380, 70, "Built on an SO-239 coax socket:", size=15, weight="bold")
    s.text(380, 95, "• Solder the vertical wire to the center pin", size=14)
    s.text(380, 117, "• Bolt the radials to the 4 corner holes", size=14)
    s.text(380, 139, "• Mount it as high as you can", size=14)
    s.text(380, 161, "• Doubles or triples a handheld's range", size=14)
    s.save(OUT / "ground-plane.svg")


def morse():
    code = {"A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.", "G": "--.", "H": "....", "I": "..",
            "J": ".---", "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.",
            "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--", "Z": "--..",
            "1": ".----", "2": "..---", "3": "...--", "4": "....-", "5": ".....", "6": "-....", "7": "--...", "8": "---..",
            "9": "----.", "0": "-----"}
    s = SVG(780, 500, "Morse code")
    items = list(code.items())
    for i, (ch, c) in enumerate(items):
        col, row = i // 12, i % 12
        x, y = 50 + col * 245, 80 + row * 30
        s.text(x, y, ch, size=18, weight="bold")
        cx = x + 34
        for sym in c:
            if sym == ".":
                s.circle(cx + 5, y - 6, 5, fill=INK)
                cx += 18
            else:
                s.rect(cx, y - 10, 26, 9, fill=INK, rx=4)
                cx += 34
    s.text(50, 452, "SOS (distress) = ··· ——— ···  sent with no gaps between the letters", size=15, weight="bold", fill=RED)
    s.text(50, 478, "Timing: dash = 3 dots long · gap inside a letter = 1 dot · between letters = 3 dots · between words = 7 dots", size=14)
    s.save(OUT / "morse.svg")


for fn in (waves, crystal_schematic, crystal_build, foxhole, dipole, ground_plane, morse):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
