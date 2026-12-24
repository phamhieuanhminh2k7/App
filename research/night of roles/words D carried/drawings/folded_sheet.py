import math

KNOBS = {
    "folds": {"min": 0, "max": 42, "start": 0, "say": "number of doublings; fractions are a flap closing (up to 8) or growth. sheet and hairline 0, then 1, 2, 3, 4 (copy swings over), squat block 7, hand block 10, tower 23, space column 30, past Moon 42, final extra fold 8"},
    "face": {"min": 0, "max": 1, "start": 1, "say": "how much the face shows: 1 flat face-on sheet (state 1), 0.5 tilted for the first fold (state 4), 0 side view (hairline and all stacks)"},
    "bend": {"min": -1, "max": 1, "start": 0, "say": "1 bent under the words with bulging fold (state 10), 0 straight and calm, -1 floating a little with glowing edges (state 13)"},
    "light": {"min": 0, "max": 1, "start": 0, "say": "lit part from the foot up: 0 none, 0.5 lower half (state 20), 1 all of it (end of state 20, glow in state 12)"},
    "wide": {"min": 0, "max": 1, "start": 0, "say": "0 normal; 1 the column is so broad its red layers fill the picture (state 22 burst, with folds 42)"},
}

_H = [(0, .0005), (1, .0035), (2, .0058), (3, .0082), (4, .0105), (7, .0128), (8, .022), (10, .1024)] + [(n, .0001 * 2 ** n) for n in range(11, 43)]
_W = [(0, .16), (1, .08), (2, .042), (3, .033), (4, .030), (7, .026), (8, .024), (10, .07), (13, .24), (23, 100.0), (30, 6000.0), (42, 1.5e7)]


def _clip(v, a, b):
    return max(a, min(b, v))


def _curve(t, n):
    for (a, p), (b, q) in zip(t, t[1:]):
        if n <= b:
            f = _clip((n - a) / (b - a), 0, 1)
            return math.exp(math.log(p) * (1 - f) + math.log(q) * f)
    return t[-1][1]


def _dims(k):
    n = _clip(k["folds"], 0, 42)
    H = _curve(_H, n)
    W = max(_curve(_W, n), H * .28)
    wide = _clip(k["wide"], 0, 1)
    W = W * (1 - wide) + max(W, H * .62) * wide
    D = _clip(k["face"], 0, 1) * 1.33 * W * max(0, 1 - n / 8)
    d0 = min(.14 * H, .12 * W) * min(1, n / 3)
    return n, W, H, D, d0


def size(k):
    n, W, H, D, d0 = _dims(k)
    face = _clip(k["face"], 0, 1)
    return (W * (1.08 - .08 * face), H + D + d0)


def draw(d, k, x, base, s):
    n, W, H, D, d0 = _dims(k)
    face_k = _clip(k["face"], 0, 1)
    bend = _clip(k["bend"], -1, 1)
    bent, up = max(0, bend), max(0, -bend)
    light = _clip(k["light"], 0, 1)
    hmin = 2.5 + 11.5 * max(0, 1 - n / 2)
    w = max(W * s, 2.0)
    h = max(H * s, hmin)
    dep = D * s + d0 * s
    lift = up * (h * .45 + 6 * math.sin(d.t * 2.2))
    foot = base - lift
    skew = d.turn * min(dep * .12, w * .06) * (1 - .7 * face_k)
    main = d.main
    side = d.tone(main, -.3)
    top = d.tone(main, .22 - .18 * face_k)
    line = d.tone(main, -.45)
    pale = d.tone(main, .45)

    def P(u, z, back=0.0):
        r = _clip(2 * u / w, -1.2, 1.2)
        z = z + bent * min(h, w * .5) * .55 * (.4 - r * r)
        return (x + u + skew * back, foot - z - dep * back)

    def at(a, b, t):
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

    def slab(quad, layers, lit):
        # quad: bottom-left, bottom-right, top-right, top-left in (u, z) pixels
        edges = []
        for i in range(4):
            a, b = quad[i], quad[(i + 1) % 4]
            edges.append([at(a, b, j / 10) for j in range(11)])
        if dep > .3:
            for e in edges:
                a, b = e[0], e[-1]
                if a[0] - b[0] > .01:
                    d.poly([P(*p) for p in e] + [P(p[0], p[1], 1) for p in e[::-1]], top, 1)
                    d.line(*P(a[0], a[1], 1), *P(b[0], b[1], 1), 2, d.tone(main, .4), .8)
            for i in (1, 3):
                a, b = edges[i][0], edges[i][-1]
                if abs(skew) > .3:
                    d.poly([P(*a), P(*b), P(b[0], b[1], 1), P(a[0], a[1], 1)], side, 1)
        d.poly([P(*p) for e in edges for p in e[:-1]], main, 1)
        bl, br, tr, tl = quad
        th = math.hypot(tl[0] - bl[0], tl[1] - bl[1])
        count = int(min(layers, th / 4, 36))
        segs = 6 if bent > 0 else 1

        def stripe(t, col, thick, al, end):
            a, b = at(bl, tl, t), at(br, tr, t)
            pts = [P(*at(a, b, end * j / segs)) for j in range(segs + 1)]
            for p, q in zip(pts, pts[1:]):
                d.line(p[0], p[1], q[0], q[1], thick, col, al)

        if count >= 1 and layers > 1.5:
            gap = th / max(count, 1)
            al = _clip((layers - 1), 0, 1) * _clip((th - 5) / 5, 0, 1)
            for i in range(count):
                end = 1 - .025 * (i * 7 % 5) / 4
                stripe((i + .5) / count, pale, max(2, gap * .3), .85 * al, end)
                if i:
                    stripe(i / count, line, max(2, gap * .18), .8 * al, end)
        if lit > 0:
            a, b = at(bl, tl, lit), at(br, tr, lit)
            d.poly([P(*p) for p in edges[0]] + [P(*at(b, a, j / 10)) for j in range(11)], d.tone(main, .55), .7)
        for p, q in zip(edges[2], edges[2][1:]):
            u, v = P(*p), P(*q)
            d.line(u[0], u[1], v[0], v[1], 2, d.tone(main, .35), .9)

    if up > 0 or light > 0:
        g = max(up, min(1, light * 3) * .6)
        gh = h * max(up, light)
        for i in (3, 2, 1):
            m = i * min(14, 3 + w * .08)
            d.rect(x, foot - gh / 2, w + 2 * m, gh + 2 * m, d.tone(main, .6), round=m, alpha=.12 * g)

    n0 = int(math.floor(n))
    f = n - n0
    bulge = min(h * .5, w * .12) * min(1, n)
    if n < 8 and f > 1e-4:
        W0, H0 = _curve(_W, n0), _curve(_H, n0)
        W1, H1 = _curve(_W, n0 + 1), _curve(_H, n0 + 1)
        sx = 1 + (W1 / (W0 / 2) - 1) * f
        sz = 1 + (H1 / (2 * H0) - 1) * f
        w0 = max(W0 * s * sx, 2.0)
        h0 = max(H0 * s * sz, hmin / (1 + f))
        shift = f * w0 / 4
        left, mid = -w0 / 2 + shift, shift
        half = w0 / 2
        slab([(left, 0), (mid, 0), (mid, h0), (left, h0)], 2 ** n0, min(1, light * 2))
        a = f * math.pi
        ca, sa = math.cos(a), math.sin(a)
        # the flap is foreshortened so it never rises more than the block's width
        squash = min(1.0, w0 * .8 / half)

        def rot(r, z):
            return (mid + r * ca - z * sa, h0 + r * sa * squash + z * ca)

        slab([rot(0, -h0), rot(half, -h0), rot(half, 0), rot(0, 0)], 2 ** n0, 0)
        d.circle(*P(mid, h0), max(1.0, min(h0, w0 * .05) * sa), main, 1)
        old = min(h0 * .5, w0 * .12) * min(1, n0) * (1 - f)
        if old > 1:
            d.poly([P(left - old * math.sin(math.pi * j / 10), h0 * j / 10) for j in range(11)], side, 1)
        new = bulge * f ** 6
        if new > 1:
            d.poly([P(left - new * math.sin(math.pi * j / 10), 2 * h0 * j / 10) for j in range(11)], side, 1)
        face = (x + (left + mid) / 2, foot - h0 / 2, half, h0)
    else:
        slab([(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], 2 ** min(n, 9), light)
        b = bulge * (1 + bent * 1.2)
        if b > 1:
            pts = [P(-w / 2 - b * math.sin(math.pi * j / 12), h * j / 12) for j in range(13)]
            d.poly(pts, side, 1)
            for p, q in zip(pts, pts[1:]):
                d.line(p[0], p[1], q[0], q[1], 2, d.tone(main, .2), .8)
        if bent > 0:
            for i in range(1, 5):
                z = h * i / 5
                d.line(*P(w / 2, z), *P(w / 2 + bent * w * .08, z + (i - 2) * bent * h * .2), max(2, h * .07), main, min(1, bent * 2))
        face = (x, P(0, h / 2)[1], w, h)

    # ruled lines and dog ear on the flat sheet; they fade as it tilts or folds
    paper = face_k * max(0, 1 - n * 2.5)
    if paper > 0 and dep > 20 and w > 30:
        for i in range(1, 13):
            v = i / 14
            d.line(*P(-w * .42, h, v), *P(w * .42, h, v), max(2, w * .004), pale, .55 * paper)
        e = w * .16
        ev = e / dep
        if ev < .5:
            a, b, c = P(w / 2 - e, h, 1), P(w / 2, h, 1 - ev), P(w / 2 - e, h, 1 - ev)
            d.poly([a, P(w / 2, h, 1), b], line, .8 * paper)
            d.poly([a, b, c], pale, paper)
            d.line(a[0], a[1], c[0], c[1], 2, line, .7 * paper)
            d.line(c[0], c[1], b[0], b[1], 2, line, .7 * paper)

    if w > 14 and h > 14:
        u = x - w * .42 + d.turn * w * .04
        d.line(u, foot - h * .08, u, foot - h * .9, max(2, min(w * .035, 14)), d.tone(main, .5), .35 * (1 - bent))
    if dep > 20 and w > 60:
        fold = math.sin(math.pi * f) if n < 8 else 0
        for i in range(60):
            u = ((i * .618) % 1 - .5) * w * .9
            v = (i * .377) % 1
            d.circle(*P(u, h, v), 2, line, .25 * (1 - fold))
    return face


BESIDE = {
    "finger": {"size": (0.075, 0.013), "say": "FINGER"},
    "hand": {"size": (0.075, 0.1), "say": "HAND"},
    "burj_khalifa": {"size": (248, 828), "say": "BURJ KHALIFA"},
    "edge_of_space": {"size": (100000, 100000), "say": "EDGE OF SPACE"},
    "moon": {"size": (60000000, 384400000), "say": "MOON"},
}


def draw_beside(d, name, x, base, s):
    c = "#FFD23F"
    dk = d.tone(c, -.3)
    w, h = BESIDE[name]["size"]
    w, h = w * s, h * s

    def P(u, v):
        return (x + u * w, base - v * h)

    def shape(pts, col):
        d.poly([P(*p) for p in pts], col, 1)

    if name == "finger":
        shape([(-.42, 0), (.5, 0), (.5, 1), (-.42, 1), (-.48, .85), (-.5, .5), (-.48, .15)], c)
        shape([(-.42, 0), (.5, 0), (.5, .3), (-.47, .25)], dk)
        shape([(-.45, .62), (-.27, .65), (-.27, .93), (-.43, .93)], d.tone(c, .45))
        for u in (-.08, .22):
            d.line(*P(u, .4), *P(u + .015, .95), max(2, h * .05), dk, 1)
    elif name == "hand":
        shape([(-.25, 0), (.25, 0), (.3, .2), (.4, .35), (.4, .55), (-.3, .55), (-.3, .2)], c)
        for u, t in ((-.23, .88), (-.05, 1.0), (.13, .95), (.31, .82)):
            fw = max(2, w * .15)
            d.line(*P(u, .45), *P(u, t - .06), fw, c, 1)
            d.circle(*P(u, t - .06), fw / 2, c, 1)
        d.line(*P(-.22, .25), *P(-.45, .55), max(2, w * .16), c, 1)
        d.circle(*P(-.45, .55), max(1, w * .08), c, 1)
        shape([(.12, 0), (.25, 0), (.3, .2), (.4, .35), (.4, .55), (.24, .5)], dk)
    elif name == "burj_khalifa":
        for hw, lo, t in ((.5, 0, .22), (.4, .22, .4), (.31, .4, .56), (.23, .56, .7), (.15, .7, .83), (.08, .83, .92)):
            shape([(-hw, lo), (0, lo), (0, t + .02), (-hw, t)], c)
            shape([(0, lo), (hw * .85, lo), (hw * .85, t - .025), (0, t + .02)], dk)
        d.line(*P(0, .92), *P(0, 1), max(2, w * .03), c, 1)
        if h > 100:
            for i in range(1, 18):
                v = i * .045
                hw = .5 - v * .48
                d.line(*P(-hw * .8, v), *P(hw * .65, v), 2, d.tone(c, .45), .6)
    elif name == "edge_of_space":
        blue = (70, 140, 255)
        for i in range(8):
            d.poly([P(-.5, 1 - (i + 1) * .025), P(.5, 1 - (i + 1) * .025), P(.5, 1), P(-.5, 1)], blue, .09)
        for i in range(8):
            d.line(*P(-.5 + i / 8, 1), *P(-.5 + i / 8 + .08, 1), max(3, h * .006), c, 1)
        for i in range(24):
            u = (i * .618) % 1 - .5
            v = 1.02 + (i * .377) % 1 * .18
            d.circle(*P(u, v), 2 + (i % 3 == 0), c, .5 + .4 * math.sin(d.t * 2 + i))
    elif name == "moon":
        r = max(3, w * .4)
        cy = base - h + r
        d.ball(x, cy, r, c)
        if r > 10:
            for u, v, q in ((-.35, -.2, .2), (.25, .3, .16), (.3, -.4, .1), (-.1, .45, .09)):
                d.circle(x + u * r, cy + v * r, q * r, dk, .8)
