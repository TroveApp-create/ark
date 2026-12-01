"""Diagrams for content/home/cleaning-soap-and-laundry.md.  python3 tools/diagrams/cleaning.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE, YELLOW  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "cleaning"
OUT.mkdir(parents=True, exist_ok=True)
WOOD, ASH, LYE = "#c89b5e", "#b9b4ac", "#d8b75e"


def ash_lye():
    s = SVG(800, 480, "Making lye from wood ashes")
    # barrel
    s.path("M150,90 L330,90 L320,340 L160,340 Z", fill=WOOD, stroke=INK, sw=3)
    for y in (130, 220, 310):
        s.line(152, y, 328, y, stroke="#7a5528", sw=3)
    s.rect(165, 100, 150, 30, fill=BLUE + "88")
    s.text(240, 120, "rain water poured on", size=12, anchor="middle")
    s.rect(165, 130, 150, 150, fill=ASH)
    s.text(240, 205, "hardwood ashes", size=14, anchor="middle", weight="bold")
    s.text(240, 223, "(white/grey, no charcoal)", size=11, anchor="middle")
    s.rect(165, 280, 150, 30, fill="#d9c49f")
    s.text(240, 300, "straw / grass", size=12, anchor="middle")
    s.rect(165, 310, 150, 25, fill="#9a9a9a")
    s.text(240, 328, "gravel / stones", size=12, anchor="middle", fill="#fff")
    s.rect(230, 340, 20, 22, fill=WOOD, stroke=INK)
    s.text(270, 356, "hole / spigot", size=12)
    s.path("M240,362 L240,400", stroke=LYE, sw=5)
    s.path("M200,400 L280,400 L272,450 L208,450 Z", fill=LYE, stroke=INK, sw=2)
    s.text(240, 470, "brown lye water (caustic!)", size=12, anchor="middle", fill=RED, weight="bold")
    lx = 400
    s.text(lx, 110, "1. Burn hardwood (oak, beech, maple,", size=14)
    s.text(lx, 130, "    ash, fruit woods) to fine white ash.", size=14)
    s.text(lx, 160, "2. Pour soft rain water over slowly;", size=14)
    s.text(lx, 180, "    collect what drips out.", size=14)
    s.text(lx, 210, "3. Pour it through again to make", size=14)
    s.text(lx, 230, "    it stronger.", size=14)
    s.text(lx, 270, "Strong enough when:", size=15, weight="bold")
    s.text(lx, 292, "• a fresh egg or small potato floats", size=14)
    s.text(lx, 312, "    with a coin-sized part showing, or", size=14)
    s.text(lx, 334, "• a chicken feather dissolves", size=14)
    s.text(lx, 376, "Use wood, glass, ceramic, stainless", size=13, fill=RED)
    s.text(lx, 394, "steel or iron — never aluminum (lye", size=13, fill=RED)
    s.text(lx, 412, "eats it and gives off hydrogen).", size=13, fill=RED)
    s.text(lx, 440, "Wear eye protection and gloves.", size=13, fill=RED, weight="bold")
    s.save(OUT / "ash-lye.svg")


def soap_steps():
    s = SVG(800, 430, "Cold-process soap: fat + lye → soap")
    steps = [("1", "Lye into water", "outdoors; NEVER water\ninto lye; it gets hot", RED),
             ("2", "Melt the fat", "cool both to\n35–45 °C (warm)", ORANGE),
             ("3", "Pour lye into fat", "stir/blend until it\nthickens: 'trace'", YELLOW),
             ("4", "Mold", "pour into a lined box;\ncover with a blanket", GREEN),
             ("5", "Cure 4–6 weeks", "cut after 1–2 days;\nstack with air gaps", BLUE)]
    for k, (n, t, d, c) in enumerate(steps):
        x = 40 + k * 150
        s.rect(x, 90, 135, 170, fill=c + "33", stroke=INK, sw=2, rx=12)
        s.badge(x + 67, 120, n, fill=INK)
        s.text(x + 67, 165, t, size=14, weight="bold", anchor="middle")
        s.text(x + 67, 195, d, size=12, anchor="middle")
        if k < 4:
            s.arrow(x + 137, 175, x + 148, 175)
    s.text(400, 300, "Trace: when a drizzle from the spoon leaves a trail on the surface for a moment.", size=14, anchor="middle")
    s.text(400, 330, "Example: 1,000 g tallow or lard + 136 g lye (sodium hydroxide) + 330 g water.", size=15, anchor="middle", weight="bold")
    s.text(400, 355, "Weigh exactly. Different fats need different amounts of lye — see the table in the guide.", size=13, anchor="middle")
    s.text(400, 390, "Safety test after curing: touch your tongue to a bar for a second — a 'zap' like a battery means", size=13, anchor="middle", fill=RED)
    s.text(400, 408, "too much lye: grate it, rebatch with more fat, or use it only for laundry.", size=13, anchor="middle", fill=RED)
    s.save(OUT / "soap-steps.svg")


def bucket_wash():
    s = SVG(800, 450, "Hand laundry: bucket and plunger washer")
    s.path("M120,170 L300,170 L285,410 L135,410 Z", fill="#f1f1f1", stroke=INK, sw=3)
    s.rect(128, 230, 164, 175, fill=BLUE + "44")
    s.text(210, 330, "soapy water", size=13, anchor="middle")
    s.text(210, 348, "+ clothes", size=13, anchor="middle")
    s.rect(205, 80, 10, 140, fill=WOOD, stroke=INK)
    s.path("M170,240 Q210,195 250,240 Z", fill="#666", stroke=INK)
    for x in (190, 210, 230):
        s.circle(x, 228, 4, fill="#fff")
    s.rect(196, 160, 28, 12, fill="#ccc", stroke=INK, rx=3)
    s.text(232, 170, "lid with a hole", size=12)
    s.text(232, 100, "plunger: push down and up", size=12)
    s.text(232, 116, "2–5 min per load", size=12)
    s.text(130, 240, "rubber or metal", size=11, anchor="end")
    s.text(130, 254, "plunger cup", size=11, anchor="end")
    lx = 380
    steps = ["1. Soak 30 min–overnight in water with soap.",
             "2. Plunge (or rub on a washboard, or knead",
             "    and stomp in a tub) for a few minutes.",
             "3. Wring out (twist, or a mop wringer).",
             "4. Rinse twice in clean water; plunge again.",
             "5. Wring hard; shake out; hang in sun and wind.",
             "",
             "Water: about 15–20 L per load to wash,",
             "plus the same twice to rinse. Reuse rinse",
             "water as the next load's wash water, then",
             "for flushing toilets or the garden."]
    for k, t in enumerate(steps):
        s.text(lx, 110 + k * 22, t, size=14 if k < 6 else 13, weight="bold" if t[:1].isdigit() else "normal", fill=INK if k < 6 else MUTED)
    s.text(400, 440, "Sun is a disinfectant: dry whites in direct sunlight; dry colors inside-out so they fade less.", size=13, anchor="middle")
    s.save(OUT / "bucket-wash.svg")


for fn in (ash_lye, soap_steps, bucket_wash):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
