import math

KNOBS = {
    "days": {"min": 0, "max": 3, "start": 0, "say": "skins and rolls: A=0, B=0.3, C=1, D=2, E/F/G/H=3, I=0"},
    "grow": {"min": 0, "max": 2, "start": 0, "say": "size: 0 = 1 unit (A-D, I), 1 = 1.35 units (E, F), 2 = 37 units (G, H)"},
    "circle": {"min": 0, "max": 1, "start": 0, "say": "F: 0 none, 0.6 dashed 3-unit circle, 1 circle crossed out"},
    "cut": {"min": 0, "max": 2, "start": 0, "say": "H: 0 whole, 1 cutaway open, 2 rings lit from centre to rim"},
    "snow": {"min": 0, "max": 2, "start": 0, "say": "0 none, 1 soft hollow cups the ball, 2 hollow and unbroken chain of ovals (I)"},
}


def _c(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def _layout(k):
    g = k["grow"]
    D = 1 + 0.35 * _c(g) if g <= 1 else 1.35 * (37 / 1.35) ** (g - 1)
    days = k["days"]
    if days <= 1:
        n = _c((days - 0.3) / 0.7)
    elif days <= 2:
        n = 1 + 2 * (days - 1)
    else:
        n = 3 + (days - 2)
    c = _c(k["circle"] / 0.6)
    n = max(n * (1 - _c(g - 1)), 7 * _c(k["snow"] - 1)) * (1 - c)
    ext = 0.36 * n * D
    hollow = _c(k["snow"])
    wide = max(D + ext, D * (1 + 0.5 * hollow))
    W = wide + max(0, 3 - wide) * c
    H = D + max(0, 3 - D) * c
    return D, n, ext, hollow, c, W, H


def size(k):
    L = _layout(k)
    return (L[5], L[6])


def _ellipse(cx, cy, rx, ry, a0=0.0, a1=2 * math.pi, n=48):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def _arc(d, cx, cy, r, start, frac, thick, col, alpha):
    if frac <= 0 or alpha <= 0 or r < 2:
        return
    pts = _ellipse(cx, cy, r, r, start, start + 2 * math.pi * frac, 48)
    for p, q in zip(pts, pts[1:]):
        d.line(p[0], p[1], q[0], q[1], thick, col, alpha)


def draw(d, k, x, base, s):
    D, n, ext, hollow, c, W, H = _layout(k)
    days, g = k["days"], k["grow"]
    R = D * s / 2
    bx = x + (ext * s / 2) * (1 - c)
    by = base - R
    shade = d.tone(d.main, -0.3)
    deep = d.tone(d.main, -0.5)
    lite = d.tone(d.main, 0.5)

    # track of linked ovals in the snow
    for i in range(int(math.ceil(n))):
        a = _c(n - i)
        lx = bx - R - (0.12 + 0.34 * i) * D * s
        rx = 0.23 * D * s * a
        ry = 0.075 * D * s * a
        if rx >= 2:
            ly = base - ry * 0.4
            d.poly(_ellipse(lx, ly, rx, ry), shade, 0.35 * a)
            d.ring(lx, ly, rx, ry, max(2, 0.025 * D * s), deep, a)

    # ball
    d.ball(bx, by, R, d.main)

    # snow grain, turning as it rolls
    spin = days * 2 * math.pi + g * 4 + d.turn * 0.15
    if R > 14:
        for i in range(36):
            rr = R * 0.92 * math.sqrt((i + 0.5) / 36)
            a = i * 2.39996 + spin
            d.circle(bx + rr * math.cos(a), by + rr * math.sin(a), max(2, R * 0.014), shade if i % 3 else lite, 0.55)

    wob = d.turn * R * 0.012
    start = -math.pi / 2 + days * 2 * math.pi
    thin = max(2, R * 0.016)

    # new hair-thin skin, then second and third rings wrapping round
    skin = _c(days / 0.3)
    fine = _c(days - 2)
    d.ring(bx, by, R * 0.955, R * 0.955, 2, deep, 0.2 * skin * (1 - fine))
    _arc(d, bx + wob, by, R * 0.86, start, _c((days - 0.3) / 0.7), thin, deep, 0.85 * (1 - 0.6 * fine))
    _arc(d, bx - wob, by, R * 0.71, start + 1.3, _c(days - 1), thin, deep, 0.85 * (1 - 0.6 * fine))

    # about thirty fine rings
    if fine > 0:
        count = 30
        vis = _c((R / (count + 2) - 1) / 2)
        for i in range(count):
            r = R * (i + 2) / (count + 2)
            if r >= 2:
                a = fine * (vis if i % 4 else max(vis, 0.6))
                d.ring(bx + wob * math.sin(i), by, r, r, max(2, R * 0.005), deep, 0.6 * a)

    d.circle(bx - R * (0.36 - 0.03 * d.turn), by - R * 0.42, max(2, R * 0.13), lite, 0.6)

    # cutaway: the face splits open and shows each ring wrapped on the last
    cut = k["cut"]
    op = _c(cut)
    if op > 0:
        sr = R * 0.93
        layers = 14
        lit = _c(cut - 1) * layers
        d.poly(_ellipse(bx, by, sr * op + max(2, R * 0.035) * op, sr + max(2, R * 0.035)), deep, op)
        for i in range(layers - 1, -1, -1):
            r = sr * (i + 1) / layers
            col = d.tone(d.main, 0.3 if i % 2 else -0.14)
            d.poly(_ellipse(bx, by, r * op, r), col, op)
            glow = _c(lit - i)
            if glow > 0:
                d.poly(_ellipse(bx, by, r * op, r), d.tone("#FFD23F", 0.25 if i % 2 else -0.15), glow * op)
            if r * op >= 2:
                d.ring(bx, by, r * op, r, max(2, R * 0.006), deep, 0.8 * op)

    # soft hollow of snow cupping the ball
    if hollow > 0:
        rx = R * 1.5
        h = R * 0.42 * hollow
        top = []
        for i in range(33):
            u = -1 + i / 16
            top.append((bx + rx * u, base - h * u * u + h * 0.12 * (1 - u * u) * -1))
        low = _ellipse(bx, base - h, rx, h + R * 0.16 * hollow, 0, math.pi, 32)
        d.poly(top + low, d.tone(d.main, -0.1), hollow)
        for p, q in zip(top, top[1:]):
            d.line(p[0], p[1], q[0], q[1], max(2, R * 0.03), lite, hollow)

    # dashed circle three units across, then crossed out
    if c > 0:
        cr = 1.5 * s
        cy = base - cr
        for i in range(30):
            a = 2 * math.pi * i / 30 + d.t * 0.08
            b = a + math.pi / 30 * 1.2
            d.line(bx + cr * math.cos(a), cy + cr * math.sin(a), bx + cr * math.cos(b), cy + cr * math.sin(b), max(2, 0.025 * s), d.ink, c)
        cross = _c((k["circle"] - 0.6) / 0.4)
        if cross > 0:
            q = cr * 0.707
            th = max(2, 0.05 * s)
            first = _c(cross * 2)
            second = _c(cross * 2 - 1)
            d.line(bx - q, cy - q, bx - q + 2 * q * first, cy - q + 2 * q * first, th, d.ink, _c(cross * 6))
            if second > 0:
                d.line(bx + q, cy - q, bx + q - 2 * q * second, cy - q + 2 * q * second, th, d.ink, _c(second * 4))

    fw = D * s * (0.34 + 0.14 * _c(g) + 0.22 * _c(g - 1))
    fy = by + (base - 2.25 * s - by) * c
    return (bx, fy, fw, fw * 0.5)


BESIDE = {"person": {"size": (6, 17), "say": "PERSON"}}


def draw_beside(d, name, x, base, s):
    col = "#FFD23F"
    side = d.tone(col, -0.3)
    u = s
    sway = math.sin(d.t * 1.5) * 0.15 * u

    def limb(x1, y1, x2, y2, w, colour):
        d.line(x + x1 * u, base - y1 * u, x + x2 * u, base - y2 * u, max(2, w * u), colour, 1)

    limb(-1.0, 7.5, -1.3, 0.4, 1.5, side)
    limb(1.0, 7.5, 1.3, 0.4, 1.5, col)
    limb(-1.8, 12.6, -2.6, 7.6, 1.1, side)
    d.poly([(x - 2.1 * u, base - 13.2 * u), (x + 2.1 * u, base - 13.2 * u), (x + 1.6 * u, base - 7 * u), (x - 1.6 * u, base - 7 * u)], col, 1)
    d.poly([(x + 0.7 * u, base - 13.2 * u), (x + 2.1 * u, base - 13.2 * u), (x + 1.6 * u, base - 7 * u), (x + 0.6 * u, base - 7 * u)], side, 1)
    limb(1.8, 12.6, 2.6, 7.6, 1.1, col)
    d.ball(x + sway, base - 15.2 * u, max(2, 1.8 * u), col)
