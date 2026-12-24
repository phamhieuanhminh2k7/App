import math
SIZE = (100, 80)

def draw(d, x, base, s, colour):
    t = d.t
    dark = d.tone(colour, -0.35)
    light = d.tone(colour, 0.35)
    bob = math.sin(t * 2.2) * 0.8
    flick = math.sin(t * 5.0) * max(0.0, math.sin(t * 1.3)) * 3.0

    def P(u, v):
        return (x + u * s, base + v * s)

    def ellipse(cu, cv, ru, rv, ang, col):
        ca, sa = math.cos(ang), math.sin(ang)
        pts = []
        for i in range(36):
            a = 2 * math.pi * i / 36
            eu, ev = ru * math.cos(a), rv * math.sin(a)
            pts.append(P(cu + eu * ca - ev * sa, cv + eu * sa + ev * ca))
        d.poly(pts, col, 1.0)

    def line(a, b, w, col):
        p, q = P(*a), P(*b)
        d.line(p[0], p[1], q[0], q[1], w * s, col, 1.0)

    twig = "#5a3a1e"
    line((-42, 4), (44, 1), 5, twig)
    line((26, 2), (40, -7), 2.5, twig)
    ellipse(42, -9, 6, 3, -0.6, twig)

    # tail
    d.poly([P(-18, -30), P(-48, -34 + flick), P(-46, -23 + flick), P(-18, -17)], dark, 1.0)

    # legs
    for u in (-4, 8):
        line((u, -14), (u + 1, 1), 2.2, dark)
        line((u - 3, 2), (u + 6, 2), 2, dark)

    # body and belly
    ellipse(0, -28, 26, 19, -0.2, colour)
    ellipse(7, -23, 17, 12, -0.3, light)

    # head
    hx, hy = 17, -48 + bob
    d.circle(*P(hx, hy), 15 * s, colour, 1.0)

    # beak
    d.poly([P(hx + 13, hy - 5), P(hx + 27, hy + 1), P(hx + 13, hy + 5)], dark, 1.0)
    d.poly([P(hx + 13, hy + 1), P(hx + 27, hy + 1), P(hx + 13, hy + 5)], d.tone(colour, -0.55), 1.0)

    # eye
    d.circle(*P(hx + 5, hy - 3), 3.6 * s, "#ffffff", 1.0)
    d.circle(*P(hx + 5.8, hy - 3), 2.5 * s, "#151010", 1.0)
    d.circle(*P(hx + 6.6, hy - 3.9), 0.8 * s, "#ffffff", 1.0)

    # wing
    d.poly([P(8, -36), P(2, -24), P(-10, -20), P(-31, -23), P(-20, -33), P(-8, -40), P(2, -41)], dark, 1.0)
    line((-20, -26), (-2, -29), 1.6, colour)
