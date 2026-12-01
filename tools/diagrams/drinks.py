"""Diagrams for content/home/making-drinks.md.  python3 tools/diagrams/drinks.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE, YELLOW  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "drinks"
OUT.mkdir(parents=True, exist_ok=True)
GLASS, LIQ = "#e8f1f8", "#f0c96a"


def airlock():
    s = SVG(800, 520, "Fermenting jug with an airlock")
    s.add("<g transform='translate(0,40)'>")
    # jug
    s.path("M140,200 Q140,150 200,140 L200,110 L260,110 L260,140 Q320,150 320,200 L320,420 Q320,440 300,440 L160,440 Q140,440 140,420 Z", fill=GLASS, stroke=INK, sw=3)
    s.path("M143,250 L317,250 L317,420 Q317,437 300,437 L160,437 Q143,437 143,420 Z", fill=LIQ)
    for k in range(8):
        s.circle(170 + (k * 37) % 130, 270 + (k * 53) % 150, 4, fill="#fff8")
    s.rect(148, 422, 164, 12, fill="#c9a45a")
    s.text(230, 300, "juice + sugar", size=13, anchor="middle")
    s.text(230, 318, "+ yeast", size=13, anchor="middle")
    s.text(230, 428, "lees (dead yeast)", size=11, anchor="middle")
    s.text(330, 245, "10–20% headspace", size=12)
    # stopper and airlock
    s.rect(205, 95, 50, 20, fill="#8b5a2b", stroke=INK, rx=3)
    s.rect(225, 50, 10, 50, fill="#ddd", stroke=INK, sw=1)
    s.path("M215,50 Q215,20 230,20 Q245,20 245,50", stroke=INK, sw=2)
    s.rect(212, 40, 36, 20, fill="#bfe3ff", stroke=INK, sw=1, rx=4)
    s.text(270, 45, "airlock: water lets CO₂ bubble out", size=12)
    s.text(270, 61, "but keeps air, flies and bacteria out", size=12)
    s.text(270, 105, "stopper / bung", size=12)
    s.text(270, 125, "(or a balloon with a pinhole,", size=12, fill=MUTED)
    s.text(270, 141, "or cloth tied over the top)", size=12, fill=MUTED)
    lx = 470
    s.text(lx, 210, "Everything clean:", size=15, weight="bold")
    s.text(lx, 230, "boil, or rinse with sanitizer", size=13)
    s.text(lx, 248, "(1 tbsp bleach per 4 L water,", size=13)
    s.text(lx, 266, "then rinse with boiled water)", size=13)
    s.text(lx, 310, "Temperature:", size=15, weight="bold")
    s.text(lx, 330, "18–24 °C (65–75 °F),", size=13)
    s.text(lx, 348, "dark place", size=13)
    s.text(lx, 392, "Finished when bubbles stop", size=15, weight="bold")
    s.text(lx, 412, "and it clears; then siphon", size=13)
    s.text(lx, 430, "it off the lees into bottles.", size=13)
    s.add("</g>")
    s.save(OUT / "airlock.svg")


def fermentation():
    s = SVG(800, 360, "How fermentation works")
    boxes = [(50, "SUGAR", "fruit juice, honey,\nmalted grain, sugar", YELLOW),
             (300, "YEAST eats sugar", "(from the air, fruit\nskins, or a packet)", ORANGE),
             (560, "ALCOHOL + CO₂", "(+ flavor). Bacteria\nmay turn it sour.", GREEN)]
    for x, t, d, c in boxes:
        s.rect(x, 90, 190, 110, fill=c + "55", stroke=INK, sw=2, rx=12)
        s.text(x + 95, 125, t, size=16, weight="bold", anchor="middle")
        s.text(x + 95, 150, d, size=13, anchor="middle")
    s.arrow(240, 145, 298, 145)
    s.arrow(490, 145, 558, 145)
    s.text(400, 245, "Short ferment (1–3 days, sealed bottle): fizzy, almost no alcohol: ginger beer, kvass, soda.", size=13, anchor="middle")
    s.text(400, 270, "Long ferment (2–6 weeks, airlock): most sugar → alcohol: cider 5–7%, wine 10–14%, mead 8–14%.", size=13, anchor="middle")
    s.text(400, 295, "Open to air after that: acetic bacteria turn alcohol into VINEGAR (useful for pickling and cleaning).", size=13, anchor="middle")
    s.text(400, 330, "Rule of thumb: 17 g of sugar per liter makes about 1% alcohol.", size=14, anchor="middle", weight="bold")
    s.save(OUT / "fermentation.svg")


for fn in (airlock, fermentation):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
