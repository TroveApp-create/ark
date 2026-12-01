"""Diagrams for content/technology/local-network.md.  python3 tools/diagrams/network.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "network"
OUT.mkdir(parents=True, exist_ok=True)
BOX = "#eef2f7"


def device(s, x, y, label, sub="", w=130, h=54, fill=BOX):
    s.rect(x - w / 2, y - h / 2, w, h, fill=fill, stroke=INK, sw=2, rx=8)
    s.text(x, y + (0 if sub else 5), label, size=14, weight="bold", anchor="middle")
    if sub:
        s.text(x, y + 17, sub, size=11, anchor="middle", fill=MUTED)


def waves(s, x, y, color=BLUE):
    for r in (14, 24, 34):
        s.path(f"M{x - r * 0.7},{y - r * 0.7} A{r},{r} 0 0 1 {x + r * 0.7},{y - r * 0.7}", stroke=color, sw=2)


def lan():
    s = SVG(800, 500, "A local network with no internet")
    device(s, 400, 120, "Router", "Wi-Fi + DHCP: hands out addresses", w=250, fill="#dff0d8")
    waves(s, 400, 88)
    device(s, 400, 260, "Switch", "more Ethernet ports", w=160)
    s.line(400, 147, 400, 233, stroke=ORANGE, sw=5)
    for x, lab, sub in ((110, "Ark (Pi or PC)", "library, games"), (290, "Desktop PC", "file sharing"),
                        (460, "Printer", ""), (650, "Wi-Fi access point", "in the next building")):
        device(s, x, 390, lab, sub, w=150)
        s.line(400, 287, x, 363, stroke=ORANGE, sw=4)
    waves(s, 650, 358)
    for x, lab in ((110, "phone"), (210, "tablet"), (600, "laptop"), (700, "phone")):
        s.rect(x - 22, 455 - 18, 44, 30, fill="#fff", stroke=INK, rx=5)
        s.text(x, 487, lab, size=11, anchor="middle")
    for x in (110, 210):
        s.line(x, 437, 400, 150, stroke=BLUE, sw=1, dash="4,5")
    for x in (600, 700):
        s.line(x, 437, 650, 417, stroke=BLUE, sw=1, dash="4,5")
    s.text(590, 160, "orange = Ethernet cable", size=12, fill=ORANGE, weight="bold")
    s.text(590, 178, "blue dashed = Wi-Fi", size=12, fill=BLUE, weight="bold")
    s.text(150, 170, "No internet cable needed:", size=12, weight="bold")
    s.text(150, 188, "the router works on its own", size=12)
    s.text(150, 206, "and every device can reach", size=12)
    s.text(150, 224, "every other device.", size=12)
    s.save(OUT / "lan.svg")


def t568b():
    s = SVG(800, 430, "Wiring an Ethernet plug (T568B, the common standard)")
    cols = [("white/orange", "#fff", ORANGE), ("orange", ORANGE, ORANGE), ("white/green", "#fff", GREEN), ("blue", BLUE, BLUE),
            ("white/blue", "#fff", BLUE), ("green", GREEN, GREEN), ("white/brown", "#fff", "#8b5a2b"), ("brown", "#8b5a2b", "#8b5a2b")]
    x0 = 120
    s.rect(x0 - 20, 70, 8 * 34 + 30, 210, fill="#e8f4ff88", stroke=INK, sw=2, rx=8)
    s.text(x0 + 125, 300, "plug: clip facing DOWN, pins facing you", size=12, anchor="middle", fill=MUTED)
    for i, (name, base, stripe) in enumerate(cols):
        x = x0 + i * 34
        s.rect(x, 90, 20, 170, fill=base, stroke=INK, sw=1)
        if base == "#fff":
            for k in range(8):
                s.rect(x, 96 + k * 21, 20, 8, fill=stripe)
        s.rect(x + 2, 74, 16, 12, fill="#d4af37", stroke=INK, sw=1)
        s.text(x + 10, 68, str(i + 1), size=13, anchor="middle", weight="bold")
    lx = 470
    for i, (name, *_ ) in enumerate(cols):
        s.text(lx, 92 + i * 22, f"{i + 1}  {name}", size=14)
    s.text(lx, 290, "Use the same order on BOTH ends.", size=14, weight="bold")
    s.text(100, 340, "1. Strip 3 cm of jacket; untwist the pairs; straighten; line up in this order.", size=13)
    s.text(100, 362, "2. Trim the wires straight to 12–13 mm; slide them into the plug to the very end.", size=13)
    s.text(100, 384, "3. Crimp with a crimping tool. Test with a cable tester (or just try it).", size=13)
    s.text(100, 406, "Maximum 100 m (328 ft) per cable run. Cat5e or Cat6 cable.", size=13, fill=RED)
    s.save(OUT / "t568b.svg")


def p2p():
    s = SVG(800, 420, "Linking buildings: a point-to-point Wi-Fi bridge")
    s.add("<g transform='translate(0,40)'>")
    gy = 320
    s.line(30, gy, 770, gy, stroke=INK, sw=2)
    for x, lab in ((130, "Building A\n(Ark + router)"), (670, "Building B\n(switch / AP)")):
        s.rect(x - 70, gy - 120, 140, 120, fill="#ddd", stroke=INK)
        s.path(f"M{x - 80},{gy - 120} L{x},{gy - 170} L{x + 80},{gy - 120} Z", fill="#bbb", stroke=INK)
        s.text(x, gy - 60, lab, size=13, anchor="middle", weight="bold")
        s.line(x, gy - 170, x, gy - 230, stroke=MUTED, sw=4)
        s.rect(x - 14, gy - 250, 28, 34, fill="#fff", stroke=INK, rx=4)
    s.path(f"M144,{gy - 233} Q400,{gy - 290} 656,{gy - 233}", stroke=BLUE, sw=3, )
    s.path(f"M144,{gy - 233} Q400,{gy - 180} 656,{gy - 233}", stroke=BLUE, sw=1, )
    s.text(400, gy - 270, "clear line of sight: up to 1–15 km", size=14, anchor="middle", weight="bold", fill=BLUE)
    s.text(400, gy - 205, "keep trees, roofs and hills out of the beam", size=12, anchor="middle")
    s.text(400, gy + 35, "Directional antennas (dish or panel) aimed at each other, powered over the Ethernet cable (PoE).", size=12, anchor="middle")
    s.text(400, gy + 53, "Mount them high. Aim one, then slowly turn the other for the best signal reading.", size=12, anchor="middle")
    s.add("</g>")
    s.save(OUT / "p2p.svg")


for fn in (lan, t568b, p2p):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
