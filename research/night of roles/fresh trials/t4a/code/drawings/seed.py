import math

KNOBS = {
    "grow": {"min": 0, "max": 5, "start": 0, "say": "life stage: 0 closed seed (states 1-4, 11-13), 1 cracked with one root (5), 2 shoot with two leaves (6), 3 sapling 50 cm (7), 4 young tree 300 cm (8), 5 huge tree 1200 cm (9, 10)"},
    "sink": {"min": -4, "max": 2.2, "start": -4, "say": "seed depth in seed heights below the dirt line: -4 high above it, falling (start of 1 and 12), 0.5 half sunk (1-3, 12, 13), 0.7 pushed deeper (4), 1.8 under the ground (5, 6), 0 resting on the line (7-11)"},
    "dirt": {"min": 0, "max": 1, "start": 1, "say": "thin line of dirt: 1 shown (1-10, 12, 13), 0 gone (11)"},
    "inside": {"min": 0, "max": 1, "start": 0, "say": "tiny whole tree seen inside the shell: 1 in state 11, 0 in all others"},
    "shade": {"min": 0, "max": 1, "start": 0, "say": "wide shadow and widest crown: 1 in state 10, 0 in all others"},
}


def _clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def _sm(a, b, v):
    t = _clamp((v - a) / (b - a))
    return t * t * (3 - 2 * t)


def _lerp(a, b, t):
    return a + (b - a) * t


def _geo(a, b, t):
    return a * (b / a) ** t


def _shape(k):
    g = _clamp(k["grow"], 0, 5)
    f = 1 - _sm(2, 3, g)
    dirt = _clamp(k["dirt"])
    depth = k["sink"] * 0.8 * f
    if depth < 0:
        # height above the ground only means something while the ground line is there
        depth *= _sm(0, 1, dirt)
    sh = 0.8 * f
    root = 1.3 * _sm(0.25, 1, g) * f
    b = 0.48 * f - depth
    if g <= 2:
        T = _lerp(b, 2.4, _sm(1, 2, g))
        L = 1.5 * _sm(1.4, 2, g)
        tw = _lerp(0.12, 0.22, _clamp(g - 1))
    elif g <= 3:
        t = g - 2
        T = _geo(2.4, 45, t)
        L = _geo(1.5, 11, t)
        tw = _geo(0.22, 1.8, t)
    elif g <= 4:
        t = g - 3
        T = _geo(45, 300, t)
        L = 11 * (1 - _sm(3.2, 3.9, g))
        tw = _geo(1.8, 20, t)
    else:
        t = g - 4
        T = _geo(300, 1200, t)
        L = 0
        tw = _geo(20, 140, t)
    c = _sm(3.1, 4, g)
    t = _clamp(g - 4)
    shade = _clamp(k["shade"])
    cw = c * _geo(175, 1080, t) * (1 + 0.2 * shade)
    ch = c * _geo(160, 780, t)
    # length of the dirt line: grows from nothing with the dirt knob
    dw = dirt * max(2.4 * f, tw * 2.6 * _sm(1, 1.15, g), cw * 0.6)
    low = min(0.0, -depth - root)
    top = max(sh - depth, T + L * 0.5 if g > 1 else 0, 0.04)
    return dict(g=g, f=f, depth=depth, sh=sh, root=root, b=b, T=T, L=L, tw=tw, c=c,
                cw=cw, ch=ch, low=low, top=top, shade=shade, dw=dw)


def size(k):
    p = _shape(k)
    width = max(0.62 * p["f"], p["dw"], p["L"] * 2.1, p["tw"] * 1.8, p["cw"], p["cw"] * 1.15 * p["shade"])
    return (max(width, 0.6), max(p["top"] - p["low"], 0.8))


def _teardrop(cx, bottom, w, h, lean=0.0):
    pts = []
    for i in range(40):
        a = 2 * math.pi * i / 40
        u = (1 - math.cos(a)) / 2
        taper = 1 - 0.55 * max(0, u - 0.45) / 0.55
        pts.append((cx + math.sin(a) * w / 2 * taper + lean * u * w, bottom - u * h))
    return pts


def _leaf(d, x, y, length, ang, colour, alpha=1):
    if length < 2 or alpha <= 0.01:
        return
    ux, uy = math.cos(ang), -math.sin(ang)
    nx, ny = -uy, ux
    one, two = [], []
    for i in range(11):
        u = i / 10
        wd = math.sin(math.pi * u) * length * 0.27
        px, py = x + ux * length * u, y + uy * length * u
        one.append((px + nx * wd, py + ny * wd))
        two.append((px - nx * wd, py - ny * wd))
    d.poly(one + two[::-1], colour, alpha)
    mid = [(x + ux * length * i / 10, y + uy * length * i / 10) for i in range(11)]
    d.poly(mid + two[::-1], d.tone(colour, -0.2), alpha)
    d.line(x, y, x + ux * length * 0.85, y + uy * length * 0.85, max(1, length * 0.03), d.tone(colour, 0.4), alpha)


_CLUMPS = [(0, -0.6, 0.4), (-0.45, -0.38, 0.4), (0.45, -0.38, 0.4), (-0.7, 0.12, 0.4),
           (0.7, 0.12, 0.4), (-0.35, 0.42, 0.45), (0.35, 0.42, 0.45), (-0.2, -0.12, 0.52),
           (0.24, -0.08, 0.5), (0, 0.3, 0.46)]


def draw(d, k, x, base, s):
    p = _shape(k)
    g, f, T, b = p["g"], p["f"], p["T"], p["b"]
    dirt = _clamp(k["dirt"])
    inside = _clamp(k["inside"])
    gy = base + p["low"] * s
    main = d.main
    sway = d.turn * 0.015 + 0.006 * math.sin(d.t * 1.7)

    def Y(e):
        return gy - e * s

    if p["shade"] > 0.01 and p["cw"] * s > 4:
        rx = p["cw"] * s * 0.57 * p["shade"]
        ry = p["cw"] * s * 0.035
        for m, a in ((1.0, 0.25), (0.75, 0.25)):
            d.poly([(x + rx * m * math.cos(i / 40 * 6.2832), gy + ry * m * math.sin(i / 40 * 6.2832)) for i in range(40)],
                   "#000000", a * p["shade"])

    half = p["dw"] * s / 2
    if dirt > 0.01 and half >= 2:
        thick = min(_clamp(0.07 * s, 3, 9), half)
        d.line(x - half, gy, x + half, gy, thick, d.tone(d.ink, -0.1), dirt)
        n = int(_clamp(2 * half / 6, 0, 22))
        for i in range(n):
            r = max(1, thick * (0.3 + 0.25 * ((i * 7) % 5) / 4))
            px = x - half + r + 2 * (half - r) * (i + 0.5) / n
            d.circle(px, gy + thick * (0.7 + ((i * 3) % 4) * 0.3), r, d.ink, 0.6 * dirt)

    bottom = -p["depth"]
    if p["root"] * s > 2:
        n = 10
        pts = [(x + math.sin(i * 0.9) * 0.06 * s * (i / n), Y(bottom + 0.05 * f - p["root"] * i / n)) for i in range(n + 1)]
        for i in range(n):
            th = max(2, 0.12 * s * f * (1 - 0.75 * i / n))
            d.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], th, d.tone(main, 0.35))
            d.circle(pts[i + 1][0], pts[i + 1][1], th / 2, d.tone(main, 0.35))

    sh = p["sh"] * s
    if sh > 2:
        sw = sh * 0.75
        lean = d.turn * 0.025
        sy = Y(bottom)
        d.poly(_teardrop(x, sy, sw, sh, lean), d.tone(main, -0.3), 1)
        d.poly(_teardrop(x - sw * 0.05, sy - sh * 0.04, sw * 0.86, sh * 0.91, lean), main, 1)
        d.circle(x - sw * 0.2, sy - sh * 0.42, max(1, sw * 0.09), d.tone(main, 0.55), 0.9)
        for i in (-1, 1):
            d.line(x + i * sw * 0.18, sy - sh * 0.12, x + i * sw * 0.08 + lean * sw, sy - sh * 0.78,
                   max(1, sh * 0.012), d.tone(main, -0.2), 0.6)
        if inside > 0.01:
            d.poly(_teardrop(x, sy - sh * 0.08, sw * 0.76, sh * 0.76, lean), d.tone(main, 0.7), inside)
            ink = d.tone(main, -0.5)
            d.line(x - sw * 0.23, sy - sh * 0.2, x + sw * 0.23, sy - sh * 0.2, max(1, sh * 0.015), ink, inside)
            d.poly([(x - sw * 0.06, sy - sh * 0.2), (x - sw * 0.025, sy - sh * 0.45),
                    (x + sw * 0.025, sy - sh * 0.45), (x + sw * 0.06, sy - sh * 0.2)], ink, inside)
            for dx, dy, r in ((-0.14, 0.46, 0.12), (0.14, 0.46, 0.12), (0, 0.55, 0.15), (0, 0.45, 0.13)):
                d.circle(x + dx * sw + d.turn * sw * 0.01, sy - dy * sh, sh * r * 0.8, d.tone(main, -0.35), inside)
        crack = _sm(0.05, 0.45, g)
        if crack > 0.01:
            zig = [(0, 0.02), (-0.09, 0.14), (0.05, 0.25), (-0.06, 0.38), (0.03, 0.5)]
            for i in range(4):
                d.line(x + zig[i][0] * sw, sy - zig[i][1] * sh, x + zig[i + 1][0] * sw, sy - zig[i + 1][1] * sh,
                       max(1, sw * 0.07 * crack), d.dark, crack)

    length = (T - b) * s
    face = None
    if g > 1 and length > 1:
        c = p["c"]
        cw, ch = p["cw"] * s, p["ch"] * s
        tw = max(2, p["tw"] * s) * _sm(1, 1.15, g)
        lean = sway * length * (1 - 0.8 * c)
        topx, topy = x + lean, Y(T)
        endy = topy + ch * 0.45
        endx = x + lean * (1 - 0.5 * c)
        by = Y(b)
        flare = 1 + 0.5 * c
        d.poly([(x - tw * flare / 2, by), (x - tw * 0.35, _lerp(by, endy, 0.3)), (endx - tw * 0.24, endy),
                (endx + tw * 0.24, endy), (x + tw * 0.35, _lerp(by, endy, 0.3)), (x + tw * flare / 2, by)],
               d.tone(main, -0.25))
        d.poly([(x - tw * flare / 2, by), (x - tw * 0.35, _lerp(by, endy, 0.3)), (endx - tw * 0.24, endy),
                (endx, endy), (x, by)], d.tone(main, -0.08))
        if tw > 14:
            for i in range(7):
                bx = x + tw * (-0.28 + 0.095 * i)
                y0 = _lerp(by, endy, 0.04 + 0.05 * (i % 3))
                y1 = _lerp(by, endy, 0.45 + 0.1 * (i % 4))
                d.line(bx, y0, bx + tw * 0.02, y1, max(2, tw * 0.015), d.tone(main, -0.45), 0.7)
        L = p["L"] * s
        if L > 2:
            extra = _sm(2.25, 3, g)
            for i, u in enumerate((0.45, 0.62, 0.78, 0.9)):
                side = -1 if i % 2 else 1
                _leaf(d, x + lean * u * u, _lerp(by, topy, u), L * 0.8 * extra,
                      math.pi / 2 - side * (1.15 + sway * 3), main)
            _leaf(d, topx, topy, L, 0.45 + sway * 3, d.tone(main, 0.15))
            _leaf(d, topx, topy, L, math.pi - 0.45 + sway * 3, d.tone(main, 0.15))
        if c > 0.01 and cw > 3:
            cy = topy + ch / 2
            R = ch / 2
            for side, hx, hy in ((-1, 0.33, 0.02), (1, 0.33, -0.05), (-1, 0.18, -0.25), (1, 0.16, -0.3)):
                d.line(endx, endy + ch * 0.12, endx + side * hx * cw, cy + hy * ch, max(2, tw * 0.22 * c), d.tone(main, -0.3))
            for i, (dx, dy, r) in enumerate(_CLUMPS):
                px = topx + dx * cw / 2 + math.sin(d.t * 1.3 + i) * R * 0.008
                py = cy + dy * R
                rr = min(r * R, cw / 2)
                px = _clamp(px, topx - cw / 2 + rr, topx + cw / 2 - rr)
                if rr >= 2:
                    d.ball(px, py, rr, d.tone(main, -0.12 if dy > 0.2 else 0.04))
                    if rr > 14:
                        for j in range(12):
                            a = j * 2.4 + i
                            q = rr * 0.82 * math.sqrt((j + 0.5) / 12)
                            _leaf(d, px + q * math.cos(a), py + q * math.sin(a), rr * 0.2,
                                  a + sway * 6, d.tone(main, 0.3 if math.sin(a) < 0 else -0.3), 0.85)
        if g > 4.5 and inside < 0.5:
            side = min(tw * 0.8, 150 * s)
            face = (x, Y(230 * _clamp(T / 1200)), side, side * 0.85)
    return face


BESIDE = {
    "fingernail": {"size": (1.1, 1.3), "say": "FINGERNAIL"},
    "person": {"size": (60, 170), "say": "PERSON"},
    "house": {"size": (700, 750), "say": "HOUSE"},
}


def draw_beside(d, name, x, base, s):
    col = "#FFD23F"
    dk = d.tone(col, -0.25)

    def P(pts, c):
        d.poly([(x + a * s, base - b * s) for a, b in pts], c)

    if name == "fingernail":
        arc = [(0.55 * math.cos(math.pi * i / 16), 0.75 + 0.55 * math.sin(math.pi * i / 16)) for i in range(17)]
        P([(0.55, 0)] + arc + [(-0.55, 0)], col)
        P([(0.55, 0), (0.55, 0.75), (0.3, 0.7), (0.3, 0)], dk)
        nail = [(0.34 * math.cos(2 * math.pi * i / 24), 0.82 + 0.4 * math.sin(2 * math.pi * i / 24)) for i in range(24)]
        P(nail, d.tone(col, 0.5))
        P([(a * 0.8, 1.08 + (b - 0.82) * 0.25) for a, b in nail], d.tone(col, 0.8))
        if s * 0.1 > 2:
            d.line(x - 0.3 * s, base - 0.25 * s, x + 0.2 * s, base - 0.25 * s, max(2, 0.025 * s), dk)
    elif name == "person":
        P([(-20, 0), (-5, 0), (0, 70), (5, 0), (20, 0), (17, 85), (-17, 85)], col)
        P([(-18, 80), (18, 80), (21, 138), (10, 145), (-10, 145), (-21, 138)], col)
        P([(6, 82), (18, 80), (21, 138), (10, 145)], dk)
        for side in (-1, 1):
            P([(side * 18, 138), (side * 30, 80), (side * 23, 78), (side * 15, 125)], dk)
        if 13 * s >= 2:
            d.circle(x, base - 157 * s, 13 * s, col)
            d.circle(x + 4 * s, base - 155 * s, 7 * s, dk, 0.5)
    elif name == "house":
        P([(-300, 0), (300, 0), (300, 450), (-300, 450)], col)
        P([(160, 0), (300, 0), (300, 450), (160, 450)], dk)
        P([(190, 560), (250, 560), (250, 700), (190, 700)], dk)
        P([(-350, 440), (0, 750), (350, 440)], dk)
        P([(-350, 440), (0, 750), (0, 440)], d.tone(col, -0.12))
        dark = d.tone(col, -0.55)
        P([(-60, 0), (60, 0), (60, 220), (-60, 220)], dark)
        for wx in (-240, 110):
            P([(wx, 180), (wx + 130, 180), (wx + 130, 320), (wx, 320)], dark)
            if 8 * s >= 1:
                d.line(x + (wx + 65) * s, base - 180 * s, x + (wx + 65) * s, base - 320 * s, max(2, 8 * s), col)
                d.line(x + wx * s, base - 250 * s, x + (wx + 130) * s, base - 250 * s, max(2, 8 * s), col)
