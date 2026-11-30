"""Tiny helpers for drawing the Handbook's diagrams as SVG files."""
from html import escape

FONT = "font-family='Helvetica, Arial, sans-serif'"
INK, MUTED, RED, ORANGE, YELLOW, GREEN, BLUE = "#1d1d1b", "#666", "#c0392b", "#e67e22", "#f1c40f", "#27ae60", "#2e86de"
SKIN, CLOTH, PAPER = "#f2c9a0", "#5b7db1", "#fffdf8"


class SVG:
    def __init__(self, w, h, title=""):
        self.w, self.h, self.parts = w, h, []
        self.rect(0, 0, w, h, fill=PAPER, rx=16)
        if title:
            self.text(w / 2, 34, title, size=22, weight="bold", anchor="middle")

    def add(self, s):
        self.parts.append(s)
        return self

    def rect(self, x, y, w, h, fill="none", stroke="none", sw=2, rx=0, **kw):
        extra = " ".join(f"{k.replace('_', '-')}='{v}'" for k, v in kw.items())
        return self.add(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{rx}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}' {extra}/>")

    def circle(self, cx, cy, r, fill="none", stroke="none", sw=2):
        return self.add(f"<circle cx='{cx}' cy='{cy}' r='{r}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}'/>")

    def ellipse(self, cx, cy, rx, ry, fill="none", stroke="none", sw=2, rot=0):
        return self.add(f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}' transform='rotate({rot} {cx} {cy})'/>")

    def line(self, x1, y1, x2, y2, stroke=INK, sw=3, dash=None, cap="round"):
        d = f" stroke-dasharray='{dash}'" if dash else ""
        return self.add(f"<line x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}' stroke='{stroke}' stroke-width='{sw}' stroke-linecap='{cap}'{d}/>")

    def path(self, d, fill="none", stroke=INK, sw=3, join="round"):
        return self.add(f"<path d='{d}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}' stroke-linejoin='{join}' stroke-linecap='round'/>")

    def arrow(self, x1, y1, x2, y2, stroke=INK, sw=3):
        import math
        a = math.atan2(y2 - y1, x2 - x1)
        h = 12
        p1 = (x2 - h * math.cos(a - 0.45), y2 - h * math.sin(a - 0.45))
        p2 = (x2 - h * math.cos(a + 0.45), y2 - h * math.sin(a + 0.45))
        self.line(x1, y1, x2, y2, stroke, sw)
        return self.path(f"M{p1[0]:.1f},{p1[1]:.1f} L{x2},{y2} L{p2[0]:.1f},{p2[1]:.1f}", stroke=stroke, sw=sw)

    def text(self, x, y, s, size=16, weight="normal", anchor="start", fill=INK, italic=False, halo=False):
        style = " font-style='italic'" if italic else ""
        if halo:  # light outline so text stays readable over lines
            style += " stroke='#fffdf8' stroke-width='5' paint-order='stroke' stroke-linejoin='round'"
        lines = str(s).split("\n")
        out = "".join(f"<tspan x='{x}' dy='{0 if i == 0 else size * 1.25}'>{escape(t)}</tspan>" for i, t in enumerate(lines))
        return self.add(f"<text xml:space='preserve' x='{x}' y='{y}' {FONT} font-size='{size}' font-weight='{weight}' text-anchor='{anchor}' fill='{fill}'{style}>{out}</text>")

    def badge(self, x, y, n, fill=INK):
        self.circle(x, y, 15, fill=fill)
        return self.text(x, y + 6, str(n), size=17, weight="bold", anchor="middle", fill="#fff")

    def save(self, path):
        body = "".join(self.parts)
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {self.w} {self.h}' width='{self.w}' height='{self.h}'>{body}</svg>")


def person_lying(s, x, y, scale=1.0, pose="back"):
    """Simple side-view figure lying on the ground (x,y = head centre)."""
    k = scale
    s.circle(x, y, 18 * k, fill=SKIN, stroke=INK)
    if pose == "back":
        s.rect(x + 18 * k, y - 14 * k, 120 * k, 28 * k, fill=CLOTH, stroke=INK, rx=12 * k)
        s.path(f"M{x + 138 * k},{y - 8 * k} L{x + 230 * k},{y - 8 * k} M{x + 138 * k},{y + 8 * k} L{x + 230 * k},{y + 8 * k}", sw=9 * k, stroke="#3d3d3d")
        s.path(f"M{x + 40 * k},{y - 12 * k} L{x + 110 * k},{y - 16 * k}", sw=8 * k, stroke=SKIN)
