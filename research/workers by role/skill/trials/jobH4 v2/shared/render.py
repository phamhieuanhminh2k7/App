```python
import math

W, H = 1080, 1920

LINES = [
    (0.0, 4.0, "Nil nil, and Reed has the ball near halfway."),
    (4.5, 8.5, "Reed slides it to Costa."),
    (9.0, 13.0, "Costa sends it wide left to Mensah."),
    (13.5, 17.5, "Mensah checks back and gives it to Reed."),
    (18.0, 22.5, "Reed switches play, all the way to Silva on the right."),
    (23.0, 27.0, "Silva turns inside and finds Costa."),
    (27.5, 31.5, "Costa into the feet of Novak."),
    (32.0, 36.0, "Novak holds it and lays it off to Mensah."),
    (36.5, 40.5, "Mensah, one touch, back to Costa."),
    (41.0, 45.0, "Costa slips it through, and Novak is onside!"),
    (45.5, 49.0, "Novak shoots... Goal! One nil!"),
    (49.5, 55.5, "Watch that last pass again, slowly."),
    (56.0, 60.0, "Nine passes, one goal, and Sorensen never had a chance."),
]

PEOPLE = {
    "A6": ("6", "Reed"), "A7": ("7", "Silva"), "A8": ("8", "Costa"),
    "A9": ("9", "Novak"), "A11": ("11", "Mensah"),
    "D2": ("2", "Hale"), "D3": ("3", "Pike"), "D4": ("4", "Brandt"),
    "D5": ("5", "Oduya"), "GK": ("1", "Sorensen"), "REF": ("R", "Referee"),
}

OFFSET = (0.8, -0.6)


def _lerp(a, b, f):
    return a + (b - a) * f


def _clamp(f):
    return max(0.0, min(1.0, f))


def _pos(d, who, t):
    keys = d["moves"][who]
    if t <= keys[0][0]:
        return keys[0][1], keys[0][2]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            f = _clamp((t - a[0]) / ((b[0] - a[0]) or 1))
            return _lerp(a[1], b[1], f), _lerp(a[2], b[2], f)
    return keys[-1][1], keys[-1][2]


def _held(d, who, t):
    x, y = _pos(d, who, t)
    return x + OFFSET[0], y + OFFSET[1]


def _ball(d, t):
    shot = d["shot"]
    if t >= shot["start"]:
        a = _held(d, "A9", shot["start"])
        f = _clamp((t - shot["start"]) / ((shot["end"] - shot["start"]) or 1))
        return _lerp(a[0], shot["x"], f), _lerp(a[1], 105.0, f)
    holder = "A6"
    for p in d["passes"]:
        if t < p["start"]:
            break
        if t < p["end"]:
            a = _held(d, p["from"], p["start"])
            b = _held(d, p["to"], p["end"])
            f = (t - p["start"]) / (p["end"] - p["start"])
            return _lerp(a[0], b[0], f), _lerp(a[1], b[1], f)
        holder = p["to"]
    return _held(d, holder, t)


def _frame(d, row, t):
    pts = [_ball(d, t) if n == "ball" else _pos(d, n, t) for n in row["show"]]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    w = max(max(xs) - min(xs) + 8, (max(ys) - min(ys) + 8) * 9 / 16, 18)
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, w


def _camera(d, t, world_t):
    rows = d["camera"]
    i = 0
    for k, row in enumerate(rows):
        if row["start"] <= t:
            i = k
    cur = _frame(d, rows[i], world_t)
    f = _clamp((t - rows[i]["start"]) / 0.5)
    if i == 0 or f >= 1:
        return cur
    f = f * f * (3 - 2 * f)
    old = _frame(d, rows[i - 1], world_t)
    return tuple(_lerp(a, b, f) for a, b in zip(old, cur))


def _rect(x, y, w, h, color):
    return {"kind": "rect", "x": x, "y": y, "w": w, "h": h, "color": color}


def _circle(x, y, r, color):
    return {"kind": "circle", "cx": x, "cy": y, "r": r, "color": color}


def _text(x, y, text, size, color):
    return {"kind": "text", "x": x, "y": y, "text": text, "size": size,
            "color": color, "anchor": "middle"}


def _wrap(text, limit):
    out = [""]
    for word in text.split():
        if out[-1] and len(out[-1]) + len(word) + 1 > limit:
            out.append(word)
        else:
            out[-1] = (out[-1] + " " + word).strip()
    return out


def draw(d, t):
    replay = d["replay"]
    in_replay = replay["start"] <= t < replay["end"]
    world_t = t
    if in_replay:
        world_t = d["passes"][-1]["start"] + (t - replay["start"]) * replay["speed"]

    cx, cy, width = _camera(d, t, world_t)
    scale = W / width

    def pt(x, y):
        return W / 2 + (x - cx) * scale, H / 2 - (y - cy) * scale

    shapes = [_rect(0, 0, W, H, "#1f5c2e")]

    def box(x0, y0, x1, y1, color):
        a = pt(x0, y1)
        shapes.append(_rect(a[0], a[1], (x1 - x0) * scale, (y1 - y0) * scale, color))

    def line(x0, y0, x1, y1, color="#e8f5e9", thick=0.18):
        a, b = pt(x0, y0), pt(x1, y1)
        shapes.append({"kind": "line", "x1": a[0], "y1": a[1], "x2": b[0],
                       "y2": b[1], "color": color,
                       "width": max(2, thick * scale)})

    def outline(x0, y0, x1, y1):
        line(x0, y0, x1, y0)
        line(x1, y0, x1, y1)
        line(x1, y1, x0, y1)
        line(x0, y1, x0, y0)

    def arc(x, y, r, a0, a1):
        steps = 32
        pts = [(x + r * math.cos(_lerp(a0, a1, i / steps)),
                y + r * math.sin(_lerp(a0, a1, i / steps)))
               for i in range(steps + 1)]
        for a, b in zip(pts, pts[1:]):
            line(a[0], a[1], b[0], b[1])

    box(0, 0, 68, 105, "#2e7d32")
    for i in range(0, 10, 2):
        box(0, i * 10.5, 68, (i + 1) * 10.5, "#358a39")
    outline(0, 0, 68, 105)
    line(0, 52.5, 68, 52.5)
    arc(34, 52.5, 9.15, 0, 2 * math.pi)
    for y0, y1 in ((0, 16.5), (88.5, 105)):
        outline(13.84, y0, 54.16, y1)
    for y0, y1 in ((0, 5.5), (99.5, 105)):
        outline(24.84, y0, 43.16, y1)
    half = math.asin((16.5 - 11) / 9.15)
    arc(34, 11, 9.15, half, math.pi - half)
    arc(34, 94, 9.15, math.pi + half, 2 * math.pi - half)
    for y in (11, 52.5, 94):
        x, py = pt(34, y)
        shapes.append(_circle(x, py, max(3, 0.25 * scale), "#e8f5e9"))

    box(30.34, 105, 37.66, 107.4, "#cfd8dc")
    for i in range(9):
        x = 30.34 + i * 7.32 / 8
        line(x, 105, x, 107.4, "#90a4ae", 0.05)
    for y in (105.8, 106.6):
        line(30.34, y, 37.66, y, "#90a4ae", 0.05)
    for x in (30.34, 37.66):
        line(x, 105, x, 107.4, "#ffffff", 0.25)
    line(30.34, 105, 37.66, 105, "#ffffff", 0.3)

    radius = max(17, min(55, 0.9 * scale))
    for who, (number, name) in PEOPLE.items():
        x, y = pt(*_pos(d, who, world_t))
        if who == "REF":
            color, ink = "#212121", "#ffeb3b"
        elif who == "GK":
            color, ink = "#ffb300", "#000000"
        elif who.startswith("A"):
            color, ink = "#d32f2f", "#ffffff"
        else:
            color, ink = "#1565c0", "#ffffff"
        shapes.append(_circle(x, y, radius, color))
        shapes.append(_text(x, y, number, round(radius), ink))
        shapes.append(_text(x, y + radius + 18, name, 28, "#ffffff"))

    bx, by = pt(*_ball(d, world_t))
    br = max(9, min(24, 0.4 * scale))
    shapes.append(_circle(bx, by, br + 3, "#000000"))
    shapes.append(_circle(bx, by, br, "#ffffff"))

    score = "1 - 0" if t >= d["shot"]["end"] else "0 - 0"
    shapes.append(_rect(240, 50, 600, 110, "#101820"))
    shapes.append(_text(540, 105, "REDS  " + score + "  BLUES", 52, "#ffffff"))

    if in_replay:
        shapes.append(_rect(30, 190, 330, 70, "#b71c1c"))
        shapes.append(_text(195, 225, "SLOW MOTION", 38, "#ffffff"))

    for word in d["words"]:
        if word["start"] <= t < word["end"]:
            size = min(100, int(1000 / (max(1, len(word["text"])) * 0.65)))
            shapes.append(_rect(20, 290, 1040, 150, "#101820"))
            shapes.append(_text(540, 365, word["text"], size, "#ffeb3b"))

    for start, end, sentence in LINES:
        if start <= t < end:
            rows = _wrap(sentence, 34)
            top = 1700 - 30 * (len(rows) - 1)
            shapes.append(_rect(40, top - 50, 1000, 70 * len(rows) + 30, "#000000"))
            for i, row in enumerate(rows):
                shapes.append(_text(540, top + 70 * i, row, 48, "#ffffff"))

    return shapes
```