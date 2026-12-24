import math

def draw(k, s, t, c):
    w = state(s, [360, 170, 540, 540])
    h = state(s, [360, 100, 540, 540])
    o = state(s, [22, 22, 44, 44])
    rd = state(s, [0, 48, 0, 0])
    cy = 360 - o - h / 2
    T = 360 - 2 * o - h
    R = state(s, [0, 0, 0, 160])

    k.line(-440, 372, 440, 372, 24, "ink")

    pw = state(s, [0, 760, 0, 0])
    ph = state(s, [0, 100, 0, 0])
    pa = state(s, [0, 1, 0, 0])
    k.rect(0, 345, pw + 36, ph + 36, "ink", alpha=pa, round=(ph + 36) / 2)
    k.rect(0, 345, pw, ph, "second", alpha=pa, round=ph / 2)

    k.rect(0, cy, w + 2 * o, h + 2 * o, "ink", round=rd * 1.3)
    k.rect(0, cy, w, h, "third", round=rd)

    k.line(-w * 0.34, cy - h * 0.30, -w * 0.34, cy + h * 0.08, 26, "paper")
    k.line(-w * 0.34, cy - h * 0.30, -w * 0.14, cy - h * 0.30, 26, "paper")

    if R > 1:
        ax = w / 2 + o - R
        ay = T + R
        k.poly([(ax, T - 3), (w / 2 + o + 3, T - 3), (w / 2 + o + 3, ay), (ax, ay)], "ground")

        angles = [-90 + 7.5 * i for i in range(13)]
        arc_o = [(ax + R * math.cos(math.radians(a)), ay + R * math.sin(math.radians(a))) for a in angles]
        k.poly([(ax, ay)] + arc_o, "ink")

        rb = max(R - o, 0)
        arc_b = [(ax + rb * math.cos(math.radians(a)), ay + rb * math.sin(math.radians(a))) for a in angles]
        k.poly([(ax, ay)] + arc_b, "third")

    dy = state(s, [-180, -180, -180, -40]) + 4 * math.sin(2 * t)
    da = state(s, [0, 0, 0, 1])
    k.poly([(405, dy - 95), (369, dy - 12), (441, dy - 12)], "ink", alpha=da)
    k.circle(405, dy, 46, "ink", alpha=da)

    k.poly([(405, dy - 62), (383, dy - 10), (427, dy - 10)], "second", alpha=da)
    k.circle(405, dy, 27, "second", alpha=da)