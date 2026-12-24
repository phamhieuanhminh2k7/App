import math

KNOBS = {
    "water": {"min": 0, "max": 10, "start": 7, "say": "water level: states 1,4,5,6=7; 2 goes to 8; 3,7=8.5; 8=6.5; 9,10=0; 11 swings between 7 and 0; 12=8.5"},
    "stream": {"min": 0, "max": 10, "start": 0, "say": "river pouring: 0 none (1,4,5,6,8-12); 2=7; 3=10 (label moves onto stream); 7=6"},
    "rock": {"min": 0, "max": 10, "start": 0, "say": "rock on the rim and rain: 0 none (1-4,8-12); 5 goes 10 to 8.5 as a chip breaks off; 6,7=6.5"},
    "salt": {"min": 0, "max": 10, "start": 0, "say": "salt: 0 none (1-5); 6=0.3 one grain; 7,8=1 a few grains; 9=1.3; 10=2 thin white crust; 11 climbs 2 to 10; 12=10 deep bed"},
    "vapour": {"min": 0, "max": 10, "start": 0, "say": "vapour rising: 0 none (1-7,10,12); 8=5; 9=10; 11=4"},
}

def _c(v):
    return max(0.0, min(1.0, v))

def size(k):
    extra = max(_c(k["stream"] / 6), _c(k["rock"] / 6), _c(k["vapour"] / 6))
    return (8.0 + 2.0 * extra, 12.4 + 4.2 * extra)

def draw(d, k, x, base, s):
    water, stream = _c(k["water"] / 10), _c(k["stream"] / 10)
    rock, salt, vap = _c(k["rock"] / 10), max(0, min(10, k["salt"])), _c(k["vapour"] / 10)
    t, turn = d.t, d.turn

    def P(u, v):
        return (x + u * s, base - v * s)

    def half(v):
        return 2.75 + 0.75 * _c(v / 12)

    def px(v):
        return max(2, v * s)

    def body(v0, v1, colour, alpha, inset=0.2):
        a, b = half(v0) - inset, half(v1) - inset
        d.poly([P(-a, v0), P(a, v0), P(b, v1), P(-b, v1)], colour, alpha)

    white = d.tone(d.main, 0.88)
    light = d.tone(d.main, 0.55)

    # back rim and glass body
    d.ring(x, base - 12 * s, 3.5 * s, 0.6 * s, px(0.1), light, 0.7)
    body(0, 12, light, 0.16, 0)

    floor = 0.75
    bed = 0.35 * _c(salt - 1) + 3.9 * _c((salt - 2) / 8)
    surface = floor + bed + (9.8 - bed) * water

    # water
    wa = _c(water * 12)
    if wa > 0:
        body(floor + bed, surface, d.main, 0.52 * wa)
        body(floor + bed, floor + bed + (surface - floor - bed) * 0.35, d.tone(d.main, -0.25), 0.25 * wa)
        d.ring(x, base - surface * s, (half(surface) - 0.2) * s, 0.4 * s, px(0.1), light, wa)

    # salt bed with layers
    if bed > 0:
        body(floor, floor + bed, white, _c(salt - 1))
        d.ring(x, base - (floor + bed) * s, (half(floor + bed) - 0.22) * s, 0.28 * s, px(0.12), white, _c(salt - 1))
        for i in range(1, 7):
            v = floor + i * 0.6
            a = _c((floor + bed - v) * 3)
            if a > 0:
                w = half(v) - 0.25
                d.line(*P(-w, v), *P(0, v - 0.16 + 0.05 * turn), px(0.09), d.tone(d.main, 0.35), a)
                d.line(*P(0, v - 0.16 + 0.05 * turn), *P(w, v + 0.04), px(0.09), d.tone(d.main, 0.35), a)
        for i in range(40):
            u = ((i * 0.618) % 1 - 0.5) * 5.2
            v = floor + ((i * 0.377) % 1) * bed
            d.circle(*P(u, v), px(0.07), d.tone(d.main, 0.2 if i % 2 else 1.0), _c(salt - 1) * 0.8)

    # loose grains at the bottom
    for i in range(9):
        a = _c(salt * 4) if i == 0 else _c((salt - 0.35 - i * 0.07) * 4)
        if a > 0:
            u = (0.3, -1.6, 1.7, -0.6, 1.0, -2.1, 2.2, 0, -1.1)[i]
            sink = _c(salt / 0.9) if i else _c(salt / 0.3)
            top = max(surface, floor + 0.2)
            v = top + (floor + bed + 0.15 - top) * sink
            d.circle(*P(u, v), px(0.15), white, a)
            d.circle(*P(u - 0.04, v + 0.04), px(0.06), "#ffffff", a * (0.7 + 0.3 * math.sin(t * 3 + i)))

    # glass walls, base and highlights
    for side in (-1, 1):
        d.line(*P(side * 2.75, 0), *P(side * 3.5, 12), px(0.16), light, 0.95)
    d.ring(x, base - 0.3 * s, 2.72 * s, 0.3 * s, px(0.12), light, 0.9)
    body(0, 0.6, light, 0.45, 0.05)
    hu = -2.3 + 0.35 * turn
    d.line(*P(hu, 1.4), *P(hu - 0.45, 10.8), px(0.34), "#ffffff", 0.42)
    d.line(*P(hu + 0.55, 2), *P(hu + 0.35, 6), px(0.12), "#ffffff", 0.35)
    d.line(*P(2.45 + 0.2 * turn, 2), *P(2.85 + 0.2 * turn, 10), px(0.14), "#ffffff", 0.25)

    # front rim
    pts = [P(3.5 * math.cos(math.pi * i / 16), 12 - 0.6 * math.sin(math.pi * i / 16)) for i in range(17)]
    for a, b in zip(pts, pts[1:]):
        d.line(*a, *b, px(0.18), white, 0.95)

    # vapour
    if vap > 0:
        for j in range(5):
            phase = (t * 0.3 + j * 0.23) % 1
            for i in range(9):
                q = phase + i * 0.035
                v = surface + q * (15.8 - surface)
                u = (j - 2) * 1.1 + 0.4 * math.sin(v * 1.5 - t * 2.5 + j)
                fade = _c(q * 6) * _c((1 - q) * 3) * math.sin(math.pi * (phase % 1)) ** 0.5
                d.circle(*P(u, v), px(0.12 + 0.12 * q), white, 0.65 * vap * fade)

    # rock on the rim
    if rock > 0:
        r = 1.9 * rock
        cu, cv = 2.6, 12 + r * 0.7
        shape = [(-1.05, -0.5), (-0.85, 0.45), (-0.2, 0.95), (0.55, 0.75), (1.05, 0.05), (0.75, -0.7), (-0.2, -0.8)]
        d.poly([P(cu + a * r, cv + b * r) for a, b in shape], d.tone(d.main, -0.45), 1)
        d.poly([P(cu + a * r, cv + b * r) for a, b in [(-0.85, 0.45), (-0.2, 0.95), (0.55, 0.75), (0.15 + 0.08 * turn, 0.2)]], d.tone(d.main, -0.15), 1)
        for a, b in [(-0.5, -0.2), (0.4, -0.3), (0.1, -0.55), (0.6, 0.2), (-0.4, 0.45)]:
            d.circle(*P(cu + a * r, cv + b * r), px(0.09 * rock), d.tone(d.main, -0.65), rock)
        # chip flap breaking away
        off = _c((10 - k["rock"]) / 2)
        ca = _c(off * 5) * _c((k["rock"] - 6.6) / 1.6)
        if ca > 0:
            a, b = cu + 1.0 + off * 1.0, cv + 0.7 - off * off * 2.2
            d.poly([P(a - 0.5, b), P(a + 0.1, b + 0.55), P(a + 0.5, b - 0.15)], d.tone(d.main, -0.25), ca)
        # rain
        for i in range(12):
            q = (t * 1.3 + i * 0.37) % 1
            u = 0.8 + (i * 0.31 % 1) * 3.6
            v = 16.5 - q * (16.5 - cv - r * 0.7)
            d.line(*P(u + 0.15, v + 0.6), *P(u, v), px(0.08), white, 0.8 * rock * math.sin(math.pi * q))

    # stream
    face_v = 13.9
    if stream > 0:
        lift = 1.3 * rock
        path = [(4.7, 16.4), (3.9, 15.6 + lift * 0.3), (2.7, 13.9 + lift), (1.6, 12.8 + lift * 0.5), (1.15, 11.2), (1.0, surface)]
        reach = _c(stream * 2.5) * (len(path) - 1)
        wid = 0.95 * stream
        for i, (a, b) in enumerate(zip(path, path[1:])):
            f = _c(reach - i)
            if f > 0:
                e = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
                d.line(*P(*a), *P(*e), px(wid), d.main, 0.9)
                d.circle(*P(*e), max(1, wid * s / 2), d.main, 0.9)
                d.line(*P(a[0] - wid * 0.2, a[1]), *P(e[0] - wid * 0.2, e[1]), px(wid * 0.2), white, 0.75)
                q = (t * 2 + i * 0.3) % 1
                if q < f:
                    d.circle(*P(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q), px(wid * 0.18), "#ffffff", 0.8 * math.sin(math.pi * q))
        if reach >= len(path) - 1:
            d.ring(x + 1.0 * s, base - surface * s, (0.5 + 0.5 * ((t * 1.5) % 1)) * s, 0.2 * s, px(0.1), white, stream * (1 - (t * 1.5) % 1))
        # grains carried by the stream
        for i in range(4):
            q = ((t * 0.6 + i * 0.25) % 1) * (len(path) - 1)
            n = int(q)
            a, b = path[n], path[n + 1]
            f = q - n
            d.circle(*P(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), px(0.15), white, rock * stream * _c(reach - q))

    b = _c((k["stream"] - 7.5) / 2.5)
    cx = x + 2.4 * s * b
    cy = base - (6.4 + (face_v - 6.4) * b) * s
    return (cx, cy, (4.6 - 0.8 * b) * s, (2.6 - 0.8 * b) * s)

BESIDE = {
    "teaspoon": {"size": (3.0, 14.0), "say": "TEASPOON"},
    "pinch_of_salt": {"size": (1.4, 0.5), "say": "PINCH OF SALT"},
}

def draw_beside(d, name, x, base, s):
    main, dark = "#FFD23F", "#C9971E"
    def P(u, v):
        return (x + u * s, base - v * s)
    if name == "teaspoon":
        d.poly([P(-0.55, 0), P(0.55, 0), P(0.25, 9.6), P(-0.25, 9.6)], main, 1)
        d.circle(*P(0, 0.55), max(2, 0.55 * s), main, 1)
        d.poly([P(0.1, 0.2), P(0.55, 0), P(0.25, 9.6), P(0.05, 9.6)], dark, 1)
        bowl = [P(1.45 * math.sin(math.pi * i / 12), 11.7 + 2.3 * math.cos(math.pi * i / 12)) for i in range(24)]
        d.poly(bowl, main, 1)
        inner = [P(0.95 * math.sin(math.pi * i / 12), 11.8 + 1.7 * math.cos(math.pi * i / 12)) for i in range(24)]
        d.poly(inner, dark, 1)
        d.line(*P(-0.5, 12.8), *P(-0.6, 11.2), max(2, 0.22 * s), "#FFF1B0", 1)
    else:
        d.poly([P(-0.7, 0), P(-0.35, 0.28), P(0, 0.5), P(0.3, 0.3), P(0.7, 0)], main, 1)
        d.poly([P(0, 0.5), P(0.3, 0.3), P(0.7, 0), P(0.1, 0)], dark, 1)
        if s * 0.2 >= 3:
            for u, v in [(-0.35, 0.13), (-0.1, 0.3), (0.15, 0.14), (0.4, 0.09)]:
                d.circle(*P(u, v), max(2, 0.05 * s), "#FFF1B0", 1)
