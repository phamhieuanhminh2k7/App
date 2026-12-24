```python
import math
import textwrap

W, TOP, BOT = 1080, 260, 1560

ROOMS = {
    "gallery": (140, 300, 590, 700, "#3b2f4a"),
    "sculpture": (590, 300, 1040, 700, "#2f3f4f"),
    "hall": (140, 700, 590, 1100, "#4a3f35"),
    "office": (590, 700, 1040, 1100, "#34453a"),
    "storage": (140, 1100, 590, 1500, "#3f3a34"),
    "lobby": (590, 1100, 1040, 1500, "#44384a"),
}
ALLEY = (0, 1100, 140, 1500)
DOORS = [(590, 500), (365, 700), (815, 700), (590, 900),
         (365, 1100), (815, 1100), (590, 1300), (140, 1300)]
NAMES = {"guard1": "Guard 1", "guard2": "Guard 2", "thief": "Thief",
         "lookout": "Lookout", "cat": "Cat"}


def _walls():
    edges = {}
    for x0, y0, x1, y1, _ in ROOMS.values():
        for key, span in ((("h", y0), (x0, x1)), (("h", y1), (x0, x1)),
                          (("v", x0), (y0, y1)), (("v", x1), (y0, y1))):
            edges.setdefault(key, []).append(span)
    out = []
    for (kind, c), spans in edges.items():
        merged = []
        for a, b in sorted(spans):
            if merged and a <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        gaps = sorted((dx if kind == "h" else dy) for dx, dy in DOORS
                      if (dy if kind == "h" else dx) == c)
        for a, b in merged:
            start = a
            for g in gaps:
                if a < g < b:
                    out.append((kind, c, start, g - 45))
                    start = g + 45
            out.append((kind, c, start, b))
    return out


WALLS = _walls()


def _clip_poly(pts):
    for axis, limit, sign in ((0, 0, 1), (0, W, -1), (1, TOP, 1), (1, BOT, -1)):
        out = []
        for i, p in enumerate(pts):
            q = pts[i - 1]
            pin = (p[axis] - limit) * sign >= 0
            qin = (q[axis] - limit) * sign >= 0
            if pin != qin:
                f = (limit - q[axis]) / (p[axis] - q[axis])
                out.append([q[0] + f * (p[0] - q[0]), q[1] + f * (p[1] - q[1])])
            if pin:
                out.append([p[0], p[1]])
        pts = out
        if not pts:
            break
    return pts


class _Plan:
    """Draws in plan coordinates, emits clipped screen shapes."""

    def __init__(self, view, out):
        cx, cy, w, h = view
        self.s = min(W / w, (BOT - TOP) / h)
        self.cx, self.cy = cx, cy
        self.out = out

    def pt(self, x, y):
        return [(x - self.cx) * self.s + W / 2,
                (y - self.cy) * self.s + (TOP + BOT) / 2]

    def poly(self, pts, fill, opacity=1.0):
        p = _clip_poly([self.pt(x, y) for x, y in pts])
        if len(p) >= 3:
            self.out.append({"k": "poly", "points": p, "fill": fill, "opacity": opacity})

    def rect(self, x, y, w, h, fill):
        a, b = self.pt(x, y), self.pt(x + w, y + h)
        x0, y0 = max(a[0], 0), max(a[1], TOP)
        x1, y1 = min(b[0], W), min(b[1], BOT)
        if x1 > x0 and y1 > y0:
            self.out.append({"k": "rect", "x": x0, "y": y0, "w": x1 - x0,
                             "h": y1 - y0, "fill": fill})

    def circle(self, x, y, r, fill):
        px, py = self.pt(x, y)
        pr = r * self.s
        if pr <= px <= W - pr and TOP + pr <= py <= BOT - pr:
            self.out.append({"k": "circle", "x": px, "y": py, "r": pr, "fill": fill})
        else:
            self.poly([(x + r * math.cos(i * math.pi / 12),
                        y + r * math.sin(i * math.pi / 12)) for i in range(24)], fill)

    def line(self, x1, y1, x2, y2, stroke, width):
        a, b = self.pt(x1, y1), self.pt(x2, y2)
        wd = width * self.s
        m = wd / 2
        dx, dy = b[0] - a[0], b[1] - a[1]
        lo, hi = 0.0, 1.0
        for p, q in ((-dx, a[0] - m), (dx, W - m - a[0]),
                     (-dy, a[1] - TOP - m), (dy, BOT - m - a[1])):
            if p == 0:
                if q < 0:
                    return
            elif p < 0:
                lo = max(lo, q / p)
            else:
                hi = min(hi, q / p)
        if lo < hi:
            self.out.append({"k": "line", "x1": a[0] + lo * dx, "y1": a[1] + lo * dy,
                             "x2": a[0] + hi * dx, "y2": a[1] + hi * dy,
                             "stroke": stroke, "width": wd})

    def text(self, x, y, s, size, fill):
        px, py = self.pt(x, y)
        ps = size * self.s
        half = 0.32 * ps * len(s)
        if half <= px <= W - half and TOP + ps / 2 <= py <= BOT - ps / 2:
            self.out.append({"k": "text", "x": px, "y": py, "s": s,
                             "size": ps, "fill": fill})


def _painting(g, x, y):
    g.rect(x - 24, y - 19, 48, 38, "#d4a82c")
    g.rect(x - 18, y - 13, 36, 26, "#6fb7d6")
    g.poly([(x - 18, y + 13), (x - 4, y - 3), (x + 10, y + 13)], "#3f7d4a")
    g.circle(x + 9, y - 5, 5, "#ffe36e")


def _figure(g, name, x, y, t, walking):
    step = math.sin(t * 10) if walking else 0.0
    bob = -abs(step) * 3
    by = y + bob
    g.poly([(x + 22 * math.cos(i * math.pi / 8), y + 27 + 7 * math.sin(i * math.pi / 8))
            for i in range(16)], "#000000", 0.35)

    if name == "cat":
        wag = math.sin(t * 4) * 7
        for dx, sg in ((-10, 1), (10, -1)):
            g.line(x + dx, y + 12, x + dx + step * 7 * sg, y + 27, "#e8892b", 6)
        g.line(x - 16, by + 8, x - 30, by - 8 + wag, "#e8892b", 7)
        g.circle(x - 7, by + 9, 12, "#e8892b")
        g.circle(x + 3, by + 9, 12, "#e8892b")
        g.circle(x + 13, by - 3, 11, "#f3a04a")
        g.poly([(x + 4, by - 8), (x + 6, by - 21), (x + 13, by - 12)], "#f3a04a")
        g.poly([(x + 14, by - 12), (x + 21, by - 21), (x + 23, by - 7)], "#f3a04a")
        g.circle(x + 10, by - 4, 2, "#1d2b12")
        g.circle(x + 18, by - 4, 2, "#1d2b12")
    else:
        body = {"guard1": "#2d5bd1", "guard2": "#48b5d9",
                "thief": "#16161c", "lookout": "#4f9a46"}[name]
        for dx, sg in ((-7, 1), (7, -1)):
            g.line(x + dx, by + 12, x + dx + step * 9 * sg, y + 28, "#22222a", 7)
        g.rect(x - 14, by - 10, 28, 26, body)
        g.circle(x, by - 20, 13, "#f0c39a")
        if name == "guard1":
            g.rect(x - 14, by - 36, 28, 11, "#14286b")
            g.rect(x - 4, by - 27, 24, 4, "#14286b")
            g.circle(x + 6, by - 2, 4, "#ffd23f")
        elif name == "guard2":
            g.poly([(x - 18, by - 27), (x, by - 44), (x + 18, by - 27)], "#1b6c86")
            g.line(x - 9, by - 15, x + 9, by - 15, "#5a3418", 5)
            g.line(x + 14, by + 2, x + 28, by + 6, "#dddddd", 6)
            g.circle(x + 29, by + 6, 4, "#fff6a8")
        elif name == "thief":
            for k in (-4, 4, 12):
                g.line(x - 14, by + k, x + 14, by + k, "#e8e8e8", 3)
            g.rect(x - 14, by - 25, 28, 8, "#101014")
            g.circle(x - 5, by - 21, 2.5, "#ffffff")
            g.circle(x + 5, by - 21, 2.5, "#ffffff")
            g.circle(x, by - 33, 9, "#d23b3b")
        else:
            g.poly([(x - 17, by - 16), (x - 10, by - 35), (x + 4, by - 39),
                    (x + 16, by - 28), (x + 17, by - 16), (x + 11, by - 28),
                    (x - 11, by - 28)], "#2c6128")
            g.circle(x - 6, by - 19, 5, "#222222")
            g.circle(x + 6, by - 19, 5, "#222222")
            g.circle(x - 6, by - 19, 2, "#9fe8ff")
            g.circle(x + 6, by - 19, 2, "#9fe8ff")
    g.text(x, y + 44, NAMES[name], 18, "#ffffff")


def draw(state):
    out = [{"k": "rect", "x": 0, "y": 0, "w": 1080, "h": 1920, "fill": "#0d0f16"}]
    g = _Plan(state["view"], out)
    t = state.get("t", 0.0)

    x0, y0, x1, y1 = ALLEY
    g.rect(x0, y0, x1 - x0, y1 - y0, "#1c1f26")
    g.text(70, 1130, "ALLEY", 22, "#7d8494")
    for name, (x0, y0, x1, y1, col) in ROOMS.items():
        g.rect(x0, y0, x1 - x0, y1 - y0, col)
        g.text((x0 + x1) / 2, y0 + 30 if name != "gallery" else y1 - 30,
               name.upper(), 24, "#b9b3c4")

    # furniture
    for sx, sy in ((720, 440), (910, 560)):
        g.rect(sx - 28, sy, 56, 34, "#6d7885")
        g.circle(sx, sy - 14, 18, "#cfd3d8")
    g.rect(820, 900, 130, 60, "#7a5436")
    g.rect(860, 910, 46, 28, "#8fd0e0")
    for bx, by in ((180, 1370), (250, 1400), (190, 1300 + 140)):
        g.rect(bx, by, 60, 50, "#8a6a42")
    g.rect(760, 1360, 170, 45, "#6e4b63")

    cams = state.get("cameras", {})
    for c in cams.values():
        a = math.radians(c["angle"])
        h = math.radians(18)
        pts = [(c["x"], c["y"])]
        for i in range(9):
            d = a - h + 2 * h * i / 8
            pts.append((c["x"] + 300 * math.cos(d), c["y"] + 300 * math.sin(d)))
        g.poly(pts, "#ff5a4f", 0.22)

    for kind, c, a, b in WALLS:
        if kind == "h":
            g.line(a, c, b, c, "#e9e2cf", 10)
        else:
            g.line(c, a, c, b, "#e9e2cf", 10)

    for key, c in cams.items():
        a = math.radians(c["angle"])
        x, y = c["x"], c["y"]
        g.line(x, y, x + 24 * math.cos(a), y + 24 * math.sin(a), "#c9ced6", 12)
        g.circle(x, y, 12, "#8b929e")
        g.circle(x, y, 4, "#ff3030" if int(t * 2) % 2 == 0 else "#701818")

    carrier = state.get("carrier")
    figures = state.get("figures", {})
    if carrier not in figures:
        _painting(g, *state["painting"])

    walking = state.get("walking", [])
    for name, (x, y) in sorted(figures.items(), key=lambda kv: kv[1][1]):
        _figure(g, name, x, y, t, name in walking)
        if name == carrier:
            _painting(g, x + 27, y + 2)

    out.append({"k": "text", "x": 540, "y": 110, "s": state.get("clock", ""),
                "size": 100, "fill": "#ffd86b"})

    word = state.get("word")
    if word:
        size = min(52, 960 / (0.62 * len(word)))
        w = min(1040, 0.62 * size * len(word) + 60)
        out.append({"k": "rect", "x": 540 - w / 2, "y": 172, "w": w, "h": 76,
                    "fill": "#c8343c"})
        out.append({"k": "text", "x": 540, "y": 210, "s": word,
                    "size": size, "fill": "#ffffff"})

    sub = state.get("subtitle")
    if sub:
        size = 48
        while True:
            lines = textwrap.wrap(sub, int(1000 / (0.55 * size)))
            if len(lines) * size * 1.2 <= 150 or size <= 14:
                break
            size -= 2
        lh = size * 1.2
        first = 1725 - lh * (len(lines) - 1) / 2
        for i, line in enumerate(lines):
            out.append({"k": "text", "x": 540, "y": first + i * lh, "s": line,
                        "size": size, "fill": "#ffffff"})
    return out
```