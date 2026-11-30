"""Plant identification cards for content/survival/edible-berries.md.  python3 tools/diagrams/berries.py"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, GREEN  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "plants"
OUT.mkdir(parents=True, exist_ok=True)
LEAF, LEAF_D, STEM = "#5f9e4a", "#3f7a33", "#6b4b2a"


def leaf(s, cx, cy, l, w, rot, fill=LEAF, toothed=False):
    s.ellipse(cx, cy, l, w, fill=fill, stroke=LEAF_D, sw=1.5, rot=rot)
    a = math.radians(rot)
    s.line(cx - l * 0.9 * math.cos(a), cy - l * 0.9 * math.sin(a), cx + l * 0.9 * math.cos(a), cy + l * 0.9 * math.sin(a), stroke=LEAF_D, sw=1)
    if toothed:
        for k in range(-3, 4):
            for side in (-1, 1):
                px = cx + k * l / 4 * math.cos(a) - side * w * 0.95 * math.sin(a) * math.cos(k / 4)
                py = cy + k * l / 4 * math.sin(a) + side * w * 0.95 * math.cos(a) * math.cos(k / 4)
                s.circle(px, py, 1.6, fill=LEAF_D)


def berry(s, x, y, r, color, shine=True):
    s.circle(x, y, r, fill=color, stroke="#00000055", sw=1)
    if shine and r > 3:
        s.circle(x - r * 0.35, y - r * 0.35, r * 0.25, fill="#ffffff88")


def card(s, x, y, w, h, name, latin, verdict, notes, draw):
    good = verdict.startswith("EDIBLE")
    col = GREEN if good else RED
    s.rect(x, y, w, h, fill="#fff", stroke=col, sw=3, rx=14)
    s.rect(x, y, w, 34, fill=col, rx=14)
    s.rect(x, y + 20, w, 14, fill=col)
    s.text(x + 12, y + 23, name, size=16, weight="bold", fill="#fff")
    s.text(x + w - 12, y + 23, verdict, size=13, weight="bold", fill="#fff", anchor="end")
    s.text(x + 12, y + 52, latin, size=12, fill=MUTED, italic=True)
    draw(s, x + w / 2, y + 130)
    for i, t in enumerate(notes):
        s.text(x + 12, y + h - 12 - (len(notes) - 1 - i) * 17, t, size=12.5)


# --- plant drawings: each draws around a centre point -------------------------
def blackberry(s, cx, cy, hollow=False, color="#2a1030"):
    s.path(f"M{cx - 110},{cy + 40} Q{cx - 20},{cy - 10} {cx + 100},{cy + 30}", stroke=STEM, sw=5)
    for k in range(6):                                     # thorns
        px = cx - 95 + k * 36
        s.path(f"M{px},{cy + 22 - k * 1.5} l6,-9 l3,10", stroke="#a0522d", sw=2, fill="#a0522d")
    for i, a in enumerate((-60, 0, 60)):                    # 3 toothed leaflets
        r = math.radians(a - 90)
        leaf(s, cx - 60 + 30 * math.cos(r), cy - 5 + 30 * math.sin(r), 24, 13, a - 90, toothed=True)
    rnd = random.Random(1)
    for bx, by in ((cx + 30, cy - 20), (cx + 75, cy + 5)):
        for _ in range(26):
            a, d = rnd.uniform(0, 6.3), rnd.uniform(0, 13)
            berry(s, bx + d * math.cos(a) * 0.8, by + d * math.sin(a), 4.2, color, shine=False)
        if hollow:
            s.ellipse(bx, by, 5, 7, fill="#fff3", stroke="#fff", sw=1.5)


def raspberry(s, cx, cy):
    blackberry(s, cx, cy, hollow=True, color="#d0284a")


def blueberry(s, cx, cy):
    s.path(f"M{cx - 100},{cy + 30} L{cx + 90},{cy - 10}", stroke=STEM, sw=4)
    for i, (dx, rot) in enumerate(((-80, -30), (-40, 40), (10, -40), (50, 30))):
        leaf(s, cx + dx, cy + 18 - i * 9 + (8 if i % 2 else -10), 20, 9, rot)
    for bx, by in ((cx + 10, cy + 25), (cx + 32, cy + 30), (cx + 52, cy + 16), (cx + 22, cy + 48)):
        berry(s, bx, by, 9, "#3a4f9a")
        s.path(f"M{bx - 4},{by - 9} l4,3 l4,-3", stroke="#1e2a55", sw=2)   # crown
    s.text(cx + 75, cy + 55, "star-shaped crown", size=11, fill=MUTED)


def strawberry(s, cx, cy):
    for i, a in enumerate((-50, 0, 50)):
        r = math.radians(a - 90)
        leaf(s, cx - 40 + 34 * math.cos(r), cy + 10 + 34 * math.sin(r), 26, 15, a - 90, toothed=True)
    s.line(cx - 40, cy + 10, cx - 40, cy + 55, stroke=STEM, sw=3)
    for bx, by in ((cx + 35, cy + 10), (cx + 70, cy + 35)):
        s.path(f"M{bx - 10},{by - 8} Q{bx},{by + 26} {bx + 10},{by - 8} Z", fill="#e0283c", stroke="#8a1020", sw=1)
        for k in range(6):
            s.circle(bx - 5 + (k % 3) * 5, by - 2 + (k // 3) * 8, 1.2, fill="#f6d35a")
        s.path(f"M{bx - 10},{by - 9} l5,-5 l5,4 l5,-4 l5,5", stroke=LEAF_D, sw=2.5)
    s.text(cx + 30, cy + 62, "seeds on the OUTSIDE", size=11, fill=MUTED)


def elderberry(s, cx, cy, color="#2b1a3a"):
    s.line(cx, cy + 60, cx, cy - 10, stroke=STEM, sw=4)
    for side in (-1, 1):                                   # opposite compound leaves
        for k in range(3):
            leaf(s, cx + side * (28 + k * 24), cy + 30 - k * 6, 13, 6, side * -15, toothed=True)
    rnd = random.Random(2)
    for _ in range(9):                                     # flat-topped umbrella cluster
        a = rnd.uniform(-2.6, -0.5)
        ex, ey = cx + 55 * math.cos(a), cy - 10 + 45 * math.sin(a) * 0.6
        s.line(cx, cy - 10, ex, ey, stroke="#7a2950", sw=1.5)
        for _ in range(5):
            berry(s, ex + rnd.uniform(-7, 7), ey + rnd.uniform(-5, 3), 3.2, color, shine=False)
    s.text(cx + 60, cy + 60, "flat-topped cluster", size=11, fill=MUTED)


def mulberry(s, cx, cy):
    leaf(s, cx - 50, cy, 40, 30, -20, toothed=True)
    s.path(f"M{cx - 80},{cy + 50} L{cx + 90},{cy - 20}", stroke=STEM, sw=4)
    rnd = random.Random(3)
    for bx, by in ((cx + 30, cy + 15), (cx + 65, cy)):
        for _ in range(22):
            berry(s, bx + rnd.uniform(-5, 5), by + rnd.uniform(-12, 12), 4, "#3b1029", shine=False)
    s.text(cx + 10, cy + 60, "like a long blackberry, on a TREE", size=11, fill=MUTED)


def serviceberry(s, cx, cy):
    s.path(f"M{cx - 100},{cy + 20} L{cx + 90},{cy}", stroke=STEM, sw=4)
    for dx in (-70, -25):
        leaf(s, cx + dx, cy - 8, 24, 14, -15, toothed=True)
    for k, (bx, by) in enumerate(((cx + 20, cy + 28), (cx + 42, cy + 40), (cx + 64, cy + 30), (cx + 50, cy + 14))):
        s.line(cx + 30, cy + 5, bx, by, stroke=STEM, sw=1.5)
        berry(s, bx, by, 8, "#4a1f5a")
        s.path(f"M{bx - 4},{by - 8} l4,3 l4,-3", stroke="#2a0f35", sw=2)
    s.text(cx + 40, cy + 62, "crown like a blueberry", size=11, fill=MUTED)


def grape(s, cx, cy):
    s.path(f"M{cx - 100},{cy - 30} Q{cx},{cy - 60} {cx + 100},{cy - 30}", stroke=STEM, sw=4)
    s.path(f"M{cx - 85},{cy - 40} q-10,-20 5,-25 q12,-3 6,12", stroke=LEAF_D, sw=2)    # tendril
    s.path(f"M{cx - 70},{cy + 40} l-25,-35 l15,-5 l-5,-25 l20,10 l15,-22 l15,22 l20,-10 l-5,25 l15,5 l-25,35 Z", fill=LEAF, stroke=LEAF_D)
    rnd = random.Random(4)
    for row in range(5):
        for k in range(5 - row):
            berry(s, cx + 40 + k * 13 - (5 - row) * 6.5 + rnd.uniform(-2, 2), cy - 15 + row * 13, 7, "#3c2457")
    s.text(cx + 15, cy + 62, "tendrils · toothed lobed leaf", size=11, fill=MUTED)


def chokecherry(s, cx, cy):
    s.path(f"M{cx - 100},{cy - 20} L{cx + 90},{cy - 30}", stroke=STEM, sw=4)
    for dx in (-70, -20):
        leaf(s, cx + dx, cy - 2, 28, 12, 10, toothed=True)
    s.path(f"M{cx + 30},{cy - 25} Q{cx + 45},{cy + 20} {cx + 40},{cy + 60}", stroke="#7a3b2a", sw=2)
    for k in range(8):
        by = cy - 15 + k * 9
        berry(s, cx + 38 + (k % 2) * 12 - 6, by, 5.5, "#4a0b1a")
    s.text(cx + 58, cy + 55, "hanging spike", size=11, fill=MUTED)


def rosehip(s, cx, cy):
    s.path(f"M{cx - 100},{cy + 20} L{cx + 80},{cy - 10}", stroke=STEM, sw=4)
    for k in range(5):
        s.path(f"M{cx - 90 + k * 35},{cy + 18 - k * 6} l5,-8 l3,9", stroke="#a0522d", sw=2)
    for i in range(5):
        leaf(s, cx - 55 + (i % 2) * 16, cy - 25 + i * 10 - 20, 11, 6, 90 if i % 2 else -90, toothed=True)
    for bx, by in ((cx + 40, cy + 18), (cx + 70, cy + 5)):
        s.ellipse(bx, by, 10, 14, fill="#d6361f", stroke="#7a1a0a", sw=1)
        s.path(f"M{bx - 6},{by - 14} l6,-8 l6,8", stroke="#4a2a10", sw=2)
    s.text(cx + 10, cy + 60, "after the wild rose flowers", size=11, fill=MUTED)


# --- poisonous -------------------------------------------------------------------
def pokeweed(s, cx, cy):
    s.path(f"M{cx - 60},{cy + 60} L{cx - 40},{cy - 40}", stroke="#b0207a", sw=7)
    leaf(s, cx - 85, cy, 34, 16, -60)
    s.path(f"M{cx - 45},{cy - 30} Q{cx + 10},{cy - 40} {cx + 30},{cy + 55}", stroke="#c2187a", sw=3)
    for k in range(10):
        t = k / 9
        bx = cx - 30 + 55 * t + 10 * math.sin(t * 3)
        by = cy - 32 + 85 * t * t
        s.ellipse(bx + 8, by, 7, 5.5, fill="#1d0c26", stroke="#00000066", sw=1)
    s.text(cx + 40, cy + 30, "magenta stems,", size=11, fill=MUTED)
    s.text(cx + 40, cy + 44, "drooping cluster,", size=11, fill=MUTED)
    s.text(cx + 40, cy + 58, "flattened berries", size=11, fill=MUTED)


def nightshade(s, cx, cy):
    s.path(f"M{cx - 100},{cy + 10} Q{cx},{cy - 20} {cx + 90},{cy + 10}", stroke="#5a3a6a", sw=3)
    leaf(s, cx - 60, cy - 15, 24, 13, -10)
    for k in range(3):                                      # purple star flowers, yellow cone
        fx, fy = cx - 20 + k * 22, cy - 30 - (k % 2) * 8
        for p in range(5):
            a = math.radians(p * 72 - 90)
            s.ellipse(fx + 8 * math.cos(a), fy + 8 * math.sin(a), 6, 3, fill="#7b4fb3", rot=p * 72 - 90)
        s.circle(fx, fy, 3.5, fill="#f4d03f")
    for k, col in enumerate(("#3aa64a", "#f39c12", "#d62b1f", "#d62b1f")):
        berry(s, cx + 30 + k * 15, cy + 25 + (k % 2) * 8, 6.5, col)
    s.text(cx - 30, cy + 62, "star flowers · berries green → red", size=11, fill=MUTED)


def holly(s, cx, cy):
    s.path(f"M{cx - 100},{cy + 30} L{cx + 80},{cy - 20}", stroke=STEM, sw=4)
    for dx, rot in ((-70, -30), (-20, 30), (20, -40)):
        x0, y0 = cx + dx, cy + 5
        pts = []
        for k in range(9):
            t = k / 8
            side = 1 if k % 2 else -1
            pts.append((x0 - 28 + 56 * t, y0 + side * (10 + 6 * math.sin(t * math.pi))))
        d = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts) + " Z"
        s.path(d, fill="#2e6b2a", stroke="#1d4a1a", sw=1.5)
    for bx, by in ((cx + 40, cy + 18), (cx + 52, cy + 30), (cx + 30, cy + 32)):
        berry(s, bx, by, 7, "#d01c1c")
    s.text(cx - 20, cy + 62, "glossy spiny leaves · red berries", size=11, fill=MUTED)


def yew(s, cx, cy):
    s.path(f"M{cx - 100},{cy} L{cx + 90},{cy - 10}", stroke=STEM, sw=4)
    for k in range(26):
        x = cx - 95 + k * 7
        s.line(x, cy - 2, x + 3, cy - 18, stroke="#1f4a24", sw=3)
        s.line(x, cy + 2, x + 3, cy + 18, stroke="#1f4a24", sw=3)
    for bx in (cx + 20, cx + 55):
        s.circle(bx, cy + 38, 11, fill="#e0303a", stroke="#8a1018", sw=1)
        s.circle(bx, cy + 38, 5, fill="#2b2b2b")
    s.text(cx - 40, cy + 66, "flat needles · red cup, dark seed (DEADLY)", size=11, fill=MUTED)


def creeper(s, cx, cy):
    s.path(f"M{cx - 100},{cy - 40} Q{cx},{cy - 50} {cx + 100},{cy - 30}", stroke=STEM, sw=3)
    for k in range(5):                                      # 5 leaflets radiating
        a = math.radians(-90 + (k - 2) * 38)
        leaf(s, cx - 50 + 30 * math.cos(a), cy + 10 + 30 * math.sin(a), 22, 9, -90 + (k - 2) * 38, toothed=True)
    for bx, by in ((cx + 40, cy + 10), (cx + 55, cy + 22), (cx + 70, cy + 8), (cx + 52, cy - 4)):
        s.line(cx + 55, cy - 25, bx, by, stroke="#b0205a", sw=1.5)
        berry(s, bx, by, 6.5, "#1d1d4a")
    s.text(cx + 10, cy + 62, "FIVE leaflets · red-pink stalks", size=11, fill=MUTED)


def dolls_eyes(s, cx, cy):
    leaf(s, cx - 60, cy, 30, 16, -30, toothed=True)
    s.line(cx + 20, cy + 60, cx + 20, cy - 10, stroke="#2f6b2a", sw=3)
    for k in range(7):
        bx, by = cx + 20 + (k % 3 - 1) * 20, cy - 30 + k * 8
        s.line(cx + 20, by + 5, bx, by, stroke="#d0203a", sw=4)
        s.circle(bx, by, 7, fill="#f4f4f0", stroke="#999", sw=1)
        s.circle(bx, by, 2.5, fill="#111")
    s.text(cx + 40, cy + 55, "white berry, black dot,", size=11, fill=MUTED)
    s.text(cx + 40, cy + 69, "thick red stalks", size=11, fill=MUTED)


def moonseed(s, cx, cy):
    s.path(f"M{cx - 100},{cy - 35} Q{cx},{cy - 55} {cx + 100},{cy - 30}", stroke=STEM, sw=3)
    s.path(f"M{cx - 60},{cy + 40} C{cx - 120},{cy - 10} {cx - 70},{cy - 40} {cx - 60},{cy - 10} C{cx - 50},{cy - 40} {cx},{cy - 10} {cx - 60},{cy + 40} Z",
           fill=LEAF, stroke=LEAF_D)
    rnd = random.Random(5)
    for row in range(4):
        for k in range(4 - row):
            berry(s, cx + 45 + k * 14 - (4 - row) * 7 + rnd.uniform(-2, 2), cy - 10 + row * 14, 7.5, "#28204a")
    s.text(cx + 5, cy + 62, "NO tendrils · smooth-edged leaf", size=11, fill=MUTED)


def make_sheet(name, title, cards, cols=3):
    w, h, gap = 360, 300, 20
    rows = math.ceil(len(cards) / cols)
    s = SVG(cols * (w + gap) + gap, rows * (h + gap) + 60, title)
    for i, c in enumerate(cards):
        card(s, gap + (i % cols) * (w + gap), 55 + (i // cols) * (h + gap), w, h, *c)
    s.save(OUT / f"{name}.svg")


EDIBLE = [
    ("Blackberry", "Rubus — many species", "EDIBLE raw", ["Thorny arching canes; 3–5 toothed leaflets.", "Berry stays solid (white core) when picked.", "All blackberries & raspberries are safe."], blackberry),
    ("Raspberry", "Rubus idaeus, R. occidentalis", "EDIBLE raw", ["Like blackberry, but the berry comes off", "as a HOLLOW cap. Red, black or gold.", "Leaves pale/white underneath."], raspberry),
    ("Blueberry / huckleberry", "Vaccinium", "EDIBLE raw", ["Low or tall shrub, smooth oval leaves.", "Blue-black berries with a star crown,", "many tiny soft seeds inside."], blueberry),
    ("Wild strawberry", "Fragaria", "EDIBLE raw", ["Low plant, 3 toothed leaflets, runners.", "Small red berry, seeds on the outside.", "Mock strawberry (yellow flower) is bland, not toxic."], strawberry),
    ("Elderberry", "Sambucus nigra/canadensis", "EDIBLE cooked", ["Shrub, opposite compound toothed leaves.", "COOK berries; raw ones, stems & leaves make", "you sick. Avoid red-berried elder."], elderberry),
    ("Mulberry", "Morus", "EDIBLE raw", ["TREE with big toothed, sometimes lobed leaves.", "Berry like a long blackberry: black, red", "or white. Unripe ones upset the stomach."], mulberry),
    ("Serviceberry / juneberry", "Amelanchier", "EDIBLE raw", ["Shrub or small tree, finely toothed leaves.", "Purple berries with a crown, early summer.", "Tastes like blueberry with almond."], serviceberry),
    ("Wild grape", "Vitis", "EDIBLE raw", ["Climbing vine with TENDRILS, toothed lobed", "leaves, flaky bark. 2–4 pear-shaped seeds.", "Check it isn't moonseed (deadly)!"], grape),
    ("Chokecherry / black cherry", "Prunus virginiana, P. serotina", "EDIBLE flesh", ["Berries in a hanging spike. Eat the flesh;", "spit out the PIT — pits, leaves & bark are", "poisonous (cyanide). Don't crush pits."], chokecherry),
    ("Rose hips", "Rosa", "EDIBLE (no hairs)", ["Red-orange fruit of wild roses, autumn-winter.", "Huge vitamin C. Remove the hairy seeds", "(itchy); make tea, syrup or jam."], rosehip),
]
POISON = [
    ("Pokeweed", "Phytolacca americana", "POISONOUS", ["Tall plant, magenta stems, dark purple", "flattened berries in drooping clusters.", "Berries, roots and seeds are toxic."], pokeweed),
    ("Nightshades", "Solanum dulcamara, S. nigrum", "POISONOUS", ["Vine or herb, purple or white star flowers", "with yellow centres. Berries green→red", "or black. Deadly nightshade: black, shiny."], nightshade),
    ("Holly", "Ilex", "POISONOUS", ["Glossy, spiny evergreen leaves, red", "berries in winter. Vomiting and diarrhea;", "20+ berries can be dangerous for a child."], holly),
    ("Yew", "Taxus", "DEADLY", ["Evergreen with flat needles, red fleshy cups", "around a dark seed. Seeds and needles can", "stop the heart. Don't eat any part."], yew),
    ("Virginia creeper", "Parthenocissus quinquefolia", "POISONOUS", ["Climbing vine, FIVE leaflets from one point,", "blue-black berries on red stalks. Grows with", "grapes — count the leaflets."], creeper),
    ("Doll's eyes / baneberry", "Actaea", "DEADLY", ["White berries with a black dot (or red", "berries) on thick stalks. Can stop the heart.", "Woodland plant, toothed compound leaves."], dolls_eyes),
]


def grape_vs_moonseed():
    s = SVG(780, 420, "Wild grape vs. MOONSEED (deadly) — check the seed")
    card(s, 20, 55, 360, 300, "Wild grape", "Vitis", "EDIBLE", ["Tendrils · toothed leaf with points", "2–4 round/pear-shaped seeds"], grape)
    card(s, 400, 55, 360, 300, "Moonseed", "Menispermum canadense", "DEADLY", ["No tendrils · smooth-edged leaf", "ONE flat crescent-moon seed"], moonseed)
    for k in range(3):
        s.ellipse(150 + k * 26, 395, 9, 12, fill="#c6a46a", stroke=INK)
    s.text(110, 400, "seeds:", size=13, anchor="end")
    s.path("M560,385 A16,16 0 1 1 590,402 A11,11 0 1 0 560,385 Z", fill="#c6a46a", stroke=INK, sw=1.5)
    s.text(540, 400, "seed:", size=13, anchor="end")
    s.save(OUT / "grape-vs-moonseed.svg")


make_sheet("edible-berries-1", "Edible berries (1 of 2) — learn these first", EDIBLE[:6])
make_sheet("edible-berries-2", "Edible berries (2 of 2)", EDIBLE[6:], cols=2)
make_sheet("poisonous-berries", "Poisonous berries — never eat these", POISON)
grape_vs_moonseed()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
