"""Diagrams for content/medical/fitness-and-calisthenics.md.  python3 tools/diagrams/fitness.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svg import SVG, INK, MUTED, RED, ORANGE, GREEN, BLUE, SKIN, CLOTH  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "content" / "img" / "fitness"
OUT.mkdir(parents=True, exist_ok=True)
WOOD = "#c89b5e"


def figure(s, head, sh, hip, elbow, hand, knee, foot, color=CLOTH, elbow2=None, hand2=None, knee2=None, foot2=None):
    """Stick figure from joint points (x, y). Optional second arm/leg drawn lighter behind."""
    def seg(a, b, w=9, c=color):
        s.line(a[0], a[1], b[0], b[1], stroke=c, sw=w)
    back = "#8fa6c9"
    if knee2:
        seg(hip, knee2, c=back); seg(knee2, foot2, c=back)
    if elbow2:
        seg(sh, elbow2, 7, back); seg(elbow2, hand2, 7, back)
    seg(sh, hip, 12)
    seg(hip, knee); seg(knee, foot)
    seg(sh, elbow, 7); seg(elbow, hand, 7)
    s.circle(head[0], head[1], 11, fill=SKIN, stroke=INK, sw=2)


def ground(s, y, x1=20, x2=780):
    s.line(x1, y, x2, y, stroke=MUTED, sw=2)


def label(s, x, y, title, sub, n=None, color=INK):
    if n:
        s.badge(x - 70, y - 6, n, fill=BLUE)
    s.text(x, y, title, size=15, weight="bold", anchor="middle", fill=color)
    s.text(x, y + 18, sub, size=12, anchor="middle", fill=MUTED)


def push():
    s = SVG(800, 345, "Push-up progression: start where you can do 3 × 10 with good form")
    g = 250
    ground(s, g)
    # 1 wall
    s.rect(40, 60, 12, 190, fill=WOOD)
    figure(s, (80, 95), (85, 112), (125, 175), (68, 118), (55, 110), (135, 212), (140, g))
    label(s, 100, 285, "1. Wall", "hands on a wall")
    # 2 incline (table)
    s.rect(225, 170, 70, 10, fill=WOOD); s.rect(230, 180, 8, 70, fill=WOOD); s.rect(285, 180, 8, 70, fill=WOOD)
    figure(s, (262, 140), (270, 150), (330, 196), (258, 162), (250, 170), (365, 224), (395, g))
    label(s, 300, 285, "2. Incline", "hands on a table or step")
    # 3 knees
    figure(s, (452, 205), (462, 212), (530, 228), (455, 230), (458, g), (560, g - 2), (600, g - 20))
    label(s, 505, 285, "3. Knees", "straight line, knees to head")
    # 4 full
    figure(s, (640, 200), (650, 208), (712, 222), (645, 230), (648, g), (742, 234), (775, g))
    label(s, 700, 285, "4. Full push-up", "body stiff like a plank")
    s.text(400, 330, "Lower until your chest is a fist above the hands, elbows about 45° from the body, then push up.", size=13, anchor="middle")
    s.save(OUT / "push.svg")


def legs():
    s = SVG(800, 330, "Leg exercises: squat, lunge, glute bridge, calf raise")
    g = 250
    ground(s, g)
    # squat (side view)
    figure(s, (110, 120), (110, 136), (85, 200), (140, 150), (165, 150), (140, 210), (120, g))
    s.text(185, 150, "arms forward", size=11, fill=MUTED)
    s.path("M95,215 Q75,232 85,248", stroke=GREEN, sw=2)
    label(s, 110, 285, "Squat", "hips back, heels down")
    # lunge
    figure(s, (330, 95), (330, 112), (330, 175), (322, 140), (318, 168), (380, 205), (385, g), knee2=(300, 235), foot2=(255, g - 2))
    label(s, 325, 285, "Lunge / split squat", "back knee toward floor")
    # glute bridge
    figure(s, (465, 238), (482, 232), (545, 205), (500, 245), (520, g), (590, 210), (605, g))
    label(s, 530, 285, "Glute bridge", "hips up, hold 2 s")
    # calf raise
    s.rect(680, 236, 50, 14, fill=WOOD)
    figure(s, (705, 95), (705, 112), (705, 175), (690, 140), (682, 168), (708, 212), (712, 236))
    s.path("M722,230 l10,-10 M722,230 l10,10", stroke=GREEN, sw=0)
    label(s, 710, 285, "Calf raise", "up on toes, lower slowly")
    s.save(OUT / "legs.svg")


def pull_core():
    s = SVG(800, 375, "Pulling and core: table row, pull-up, plank, side plank")
    g = 280
    ground(s, g)
    # table row: lying under a sturdy table
    s.rect(30, 160, 170, 12, fill=WOOD); s.rect(35, 172, 10, 108, fill=WOOD); s.rect(185, 172, 10, 108, fill=WOOD)
    figure(s, (90, 205), (100, 212), (160, 238), (88, 190), (95, 172), (195, 258), (225, g))
    label(s, 120, 315, "Table row", "pull chest to the table edge")
    # pull-up
    s.rect(290, 60, 140, 10, fill="#888")
    figure(s, (360, 110), (360, 126), (360, 190), (335, 100), (338, 70), (365, 230), (362, 262), elbow2=(385, 100), hand2=(382, 70))
    label(s, 360, 315, "Pull-up", "start with hangs and slow lowering")
    # plank
    figure(s, (500, 232), (512, 240), (575, 248), (515, 262), (520, g), (612, 258), (650, g))
    s.line(500, 228, 650, 270, stroke=GREEN, sw=1.5, dash="5,4")
    label(s, 570, 315, "Plank", "forearms down, straight line")
    # side plank
    figure(s, (690, 190), (695, 205), (720, 245), (690, 235), (685, g), (745, 262), (770, g), elbow2=(700, 175), hand2=(705, 150))
    label(s, 725, 315, "Side plank", "hips up, both sides")
    s.text(400, 360, "No bar? Hang a towel over a strong door (closed, hinges on your side) and lean back to row.", size=13, anchor="middle")
    s.save(OUT / "pull-core.svg")


def week():
    s = SVG(800, 330, "A balanced week: work, recover, repeat")
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    plan = [("Full body A", BLUE), ("Walk / light", GREEN), ("Full body B", BLUE), ("Rest / stretch", "#999999"),
            ("Full body A", BLUE), ("Long walk, carry, play", GREEN), ("Rest", "#999999")]
    for i, (d, (t, c)) in enumerate(zip(days, plan)):
        x = 30 + i * 108
        s.rect(x, 70, 100, 150, fill=c + "33", stroke=c, sw=2, rx=10)
        s.text(x + 50, 95, d, size=16, weight="bold", anchor="middle")
        words = t.split(" ")
        lines, cur = [], ""
        for w in words:
            if len(cur + " " + w) > 12:
                lines.append(cur.strip()); cur = w
            else:
                cur += " " + w
        lines.append(cur.strip())
        for k, ln in enumerate(lines):
            s.text(x + 50, 140 + k * 18, ln, size=13, anchor="middle")
    s.text(400, 255, "Strength days never back to back for the same muscles: they grow while you rest (about 48 hours).", size=13, anchor="middle")
    s.text(400, 278, "Every 4–8 weeks, take an easy week (about half the sets). Sleep 7–9 hours.", size=13, anchor="middle")
    s.rect(110, 295, 14, 14, fill=BLUE + "55", stroke=BLUE); s.text(130, 307, "strength", size=12)
    s.rect(250, 295, 14, 14, fill=GREEN + "55", stroke=GREEN); s.text(270, 307, "easy movement", size=12)
    s.rect(410, 295, 14, 14, fill="#99999955", stroke="#999999"); s.text(430, 307, "rest", size=12)
    s.save(OUT / "week.svg")


for fn in (push, legs, pull_core, week):
    fn()
print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
