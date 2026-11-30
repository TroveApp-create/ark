"""Diagrams for content/technology/soldering.md.  python3 tools/diagrams/solder.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "solder"
OUT.mkdir(parents=True, exist_ok=True)
BOARD, PAD, SOLDER, TIP, COPPER = "#2f7a4a", "#d4a64a", "#c9ccd1", "#888", "#c27a3a"


def joint_steps():
    s = SVG(800, 340, "Soldering a through-hole joint in 4 steps")
    titles = [("Heat", "tip touches pad AND\nlead together, 1–2 s"), ("Feed", "solder into the joint,\nnot onto the iron"),
              ("Remove", "solder first, then\nthe iron"), ("Check", "shiny volcano cone;\ntrim the lead")]
    for i, (t, sub) in enumerate(titles):
        x = 40 + i * 190
        s.rect(x, 200, 150, 22, fill=BOARD)
        s.rect(x + 50, 196, 50, 6, fill=PAD)
        s.line(x + 75, 120, x + 75, 240 if i < 3 else 232, stroke="#aaa", sw=4)
        if i in (0, 1):
            s.path(f"M{x + 140},90 L{x + 85},185 L{x + 80},178 L{x + 133},86 Z", fill=TIP, stroke=INK, sw=1.5)
        if i == 1:
            s.path(f"M{x + 10},120 Q{x + 40},150 {x + 66},186", stroke=SOLDER, sw=5)
        if i >= 2:
            s.path(f"M{x + 52},197 Q{x + 75},160 {x + 98},197 Z", fill=SOLDER, stroke="#888", sw=1.5)
        if i == 3:
            s.line(x + 75, 120, x + 75, 165, stroke="#aaa", sw=4)
            s.text(x + 110, 150, "✓", size=26, fill=GREEN)
        s.badge(x + 20, 70, i + 1, fill=ORANGE)
        s.text(x + 75, 265, t, size=16, weight="bold", anchor="middle")
        s.text(x + 75, 287, sub, size=12, anchor="middle", fill=MUTED)
    s.save(OUT / "joint-steps.svg")


def good_bad():
    s = SVG(800, 300, "Good and bad solder joints")
    cases = [("Good", "shiny, smooth cone,\nwets pad and lead", GREEN, "cone"),
             ("Cold joint", "dull, grainy, lumpy:\nreheat with flux", RED, "blob"),
             ("Too much", "ball hides the pad:\nremove some", ORANGE, "ball"),
             ("Too little", "gap around the lead:\nadd solder", ORANGE, "thin"),
             ("Bridge", "solder joins two pads:\ndrag it apart / wick", RED, "bridge")]
    for i, (t, sub, col, kind) in enumerate(cases):
        x = 30 + i * 152
        s.rect(x, 150, 130, 20, fill=BOARD)
        pads = [x + 45] if kind != "bridge" else [x + 25, x + 85]
        for px in pads:
            s.rect(px, 146, 40, 5, fill=PAD)
            s.line(px + 20, 90, px + 20, 160, stroke="#aaa", sw=4)
        if kind == "cone":
            s.path(f"M{x + 45},147 Q{x + 65},110 {x + 85},147 Z", fill=SOLDER, stroke="#888")
        elif kind == "blob":
            s.ellipse(x + 65, 135, 18, 12, fill="#9ea2a6", stroke="#666")
        elif kind == "ball":
            s.circle(x + 65, 128, 24, fill=SOLDER, stroke="#888")
        elif kind == "thin":
            s.rect(x + 60, 140, 10, 7, fill=SOLDER)
        else:
            s.path(f"M{x + 25},147 Q{x + 65},118 {x + 125},147 Z", fill=SOLDER, stroke="#888")
        s.text(x + 65, 200, t, size=15, weight="bold", anchor="middle", fill=col)
        s.text(x + 65, 222, sub, size=12, anchor="middle", fill=MUTED)
    s.save(OUT / "good-bad-joints.svg")


def wire_splice():
    s = SVG(800, 330, "Splicing two wires (inline \"Western Union\" splice)")
    rows = [("1. Strip 2 cm, slide heat-shrink on first", 0), ("2. Cross the bare ends and twist each around the other", 1),
            ("3. Heat from below, feed solder from above until it flows through", 2), ("4. Slide heat-shrink over and heat it", 3)]
    for i, (t, st) in enumerate(rows):
        y = 70 + i * 66
        s.text(40, y - 12, t, size=14)
        s.line(60, y + 10, 250, y + 10, stroke=RED, sw=10)
        s.line(500, y + 10, 690, y + 10, stroke=RED, sw=10)
        if st == 0:
            s.line(250, y + 10, 330, y + 10, stroke=COPPER, sw=5)
            s.line(420, y + 10, 500, y + 10, stroke=COPPER, sw=5)
            s.rect(140, y, 50, 20, fill="#333", rx=4)
        elif st in (1, 2):
            s.path(f"M250,{y + 10} " + " ".join(f"q12,-9 24,0 q12,9 24,0" for _ in range(5)), stroke=COPPER, sw=4)
            if st == 2:
                s.rect(250, y + 2, 250, 16, fill="#c9ccd1aa", rx=8)
        else:
            s.rect(230, y - 2, 290, 24, fill="#333", rx=8)
    s.save(OUT / "wire-splice.svg")


def desolder():
    s = SVG(800, 260, "Removing solder: wick and pump")
    s.rect(40, 150, 300, 20, fill=BOARD)
    s.rect(165, 146, 50, 5, fill=PAD)
    s.path("M120,140 L260,140 L260,150 L120,150 Z", fill=COPPER, stroke=INK)
    for k in range(14):
        s.line(124 + k * 10, 140, 130 + k * 10, 150, stroke="#7a4a1a", sw=1)
    s.path("M300,60 L215,135 L208,128 L292,55 Z", fill=TIP, stroke=INK)
    s.text(190, 210, "Braid (wick) on the joint, iron on top:", size=13, anchor="middle")
    s.text(190, 228, "solder soaks into the copper", size=13, anchor="middle")
    s.rect(470, 80, 220, 40, fill="#4a6fa5", stroke=INK, rx=8)
    s.rect(690, 92, 50, 16, fill="#eee", stroke=INK)
    s.rect(420, 90, 50, 20, fill="#222")
    s.text(580, 160, "Pump: cock it, melt the joint, put the", size=13, anchor="middle")
    s.text(580, 178, "nozzle on it, press the button", size=13, anchor="middle")
    s.save(OUT / "desolder.svg")


for fn in (joint_steps, good_bad, wire_splice, desolder):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
