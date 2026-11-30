"""Diagrams for content/utilities/making-gasoline-and-diesel.md.  python3 tools/diagrams/fuel.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE, YELLOW  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "fuel"
OUT.mkdir(parents=True, exist_ok=True)
METAL = "#9aa3ab"


def fractions():
    s = SVG(800, 500, "Distilling crude oil: each fuel boils at a different temperature")
    s.rect(300, 60, 110, 360, fill="#d9dde1", stroke=INK, sw=3, rx=8)
    cuts = [("Gas (propane, butane)", "below 40 °C", "#bde0fe", 80), ("Gasoline / naphtha", "40–200 °C", "#ffd166", 150),
            ("Kerosene / jet fuel", "150–275 °C", "#f8ad4b", 220), ("Diesel / heating oil", "200–350 °C", "#c97b2a", 290),
            ("Heavy oil, wax, tar", "above 350 °C (stays in the pot)", "#5a3a22", 360)]
    for name, temp, col, y in cuts:
        s.line(300, y, 410, y, stroke=INK, sw=1, dash="4,4")
        s.line(410, y, 470, y, stroke=col, sw=8)
        s.rect(470, y - 16, 300, 32, fill=col, rx=8)
        s.text(482, y - 1, name, size=14, weight="bold", fill="#fff" if col in ("#5a3a22", "#c97b2a") else INK)
        s.text(482, y + 12, temp, size=11, fill="#fff" if col in ("#5a3a22", "#c97b2a") else INK)
    s.text(355, 50, "cooler at top", size=12, anchor="middle", fill=BLUE)
    s.text(355, 490, "heat: hottest at the bottom", size=12, anchor="middle", fill=RED)
    s.rect(270, 400, 170, 40, fill="#5a3a22", stroke=INK, rx=8)
    for k in range(5):
        s.path(f"M{290 + k * 30},470 l6,-24 l6,24", fill=ORANGE)
    s.text(40, 120, "A refinery heats crude oil and", size=14)
    s.text(40, 140, "collects the vapors as they cool:", size=14)
    s.text(40, 160, "light fuels rise highest.", size=14)
    s.text(40, 200, "At small scale you do the same", size=14)
    s.text(40, 220, "by raising the pot's temperature", size=14)
    s.text(40, 240, "step by step and switching", size=14)
    s.text(40, 260, "collection jars at each range.", size=14)
    s.save(OUT / "fractions.svg")


def still():
    s = SVG(800, 420, "Small batch still for oil (pyrolysis oil, waste oil, crude)")
    s.rect(80, 160, 160, 160, fill=METAL, stroke=INK, rx=12)
    s.text(160, 245, "sealed steel", size=13, anchor="middle")
    s.text(160, 262, "retort", size=13, anchor="middle")
    for k in range(6):
        s.path(f"M{95 + k * 25},350 l8,-22 l8,22", fill=ORANGE, stroke="#c0392b")
    s.text(160, 375, "heat from below (outdoors)", size=12, anchor="middle")
    s.rect(150, 120, 20, 40, fill=METAL, stroke=INK)
    s.circle(160, 110, 12, fill="#fff", stroke=INK)
    s.text(195, 100, "thermometer", size=12)
    s.path("M170,130 L330,130 L520,230", stroke="#777", sw=8)
    s.rect(380, 150, 120, 100, fill="#cfe9f7", stroke=BLUE, rx=8)
    s.text(440, 140, "water-cooled condenser", size=12, anchor="middle", fill=BLUE)
    s.path("M520,230 L520,280", stroke="#777", sw=6)
    s.rect(495, 280, 50, 70, fill="#ffd16688", stroke=INK, rx=4)
    s.text(520, 370, "collection jar", size=12, anchor="middle")
    s.path("M520,240 L620,200 L620,160", stroke="#777", sw=4)
    s.path("M612,160 l8,-20 l8,20 Z", fill=ORANGE)
    s.text(640, 165, "gases that don't", size=12)
    s.text(640, 182, "condense: burn them", size=12)
    s.text(640, 199, "off, or pipe them", size=12)
    s.text(640, 216, "under the retort", size=12)
    s.text(80, 70, "• Pressure relief valve on the retort  • No air inside (fire/explosion)  • Never open it hot", size=13, weight="bold", fill=RED)
    s.save(OUT / "still.svg")


def settle_filter():
    s = SVG(800, 380, "Cleaning contaminated fuel: settle, drain water, filter")
    s.path("M80,80 L260,80 L260,280 L170,330 L80,280 Z", fill="#ffd166", stroke=INK)
    s.rect(80, 230, 180, 50, fill="#9ecff288")
    s.path("M80,280 L170,330 L260,280 Z", fill="#7a5c3a88")
    s.text(170, 150, "clean fuel", size=13, anchor="middle")
    s.text(170, 260, "water", size=13, anchor="middle", fill=BLUE)
    s.text(170, 305, "sludge", size=12, anchor="middle", fill="#fff")
    s.line(170, 330, 170, 355, stroke=INK, sw=4)
    s.text(185, 360, "drain valve: drain water & sludge first", size=12)
    s.text(80, 60, "1. Let it stand 24 h+", size=14, weight="bold")
    s.path("M260,120 Q330,120 340,170", stroke=INK, sw=4)
    s.text(300, 110, "2. Pump/siphon from above the water", size=13)
    s.path("M380,170 L500,170 L460,250 L420,250 Z", fill="#ddd", stroke=INK)
    s.text(440, 160, "3. Filter funnel", size=14, weight="bold", anchor="middle")
    s.text(440, 275, "chamois or 10-micron filter", size=12, anchor="middle")
    s.text(440, 291, "(water won't pass a chamois)", size=12, anchor="middle")
    s.rect(410, 300, 60, 60, fill="#ffd16699", stroke=INK, rx=4)
    s.text(560, 200, "Test for water: a few drops of", size=13)
    s.text(560, 218, "fuel on a hot plate — crackling", size=13)
    s.text(560, 236, "or spitting means water.", size=13)
    s.text(560, 270, "Diesel: also drain the vehicle's", size=13)
    s.text(560, 288, "water separator often.", size=13)
    s.save(OUT / "settle-filter.svg")


for fn in (fractions, still, settle_filter):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
