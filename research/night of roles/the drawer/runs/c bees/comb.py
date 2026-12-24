import math


def draw(k, s, t, c):
    p = clamp(s)
    g = 1.1

    def hex_pts(x, y, R):
        return [(x + R * math.cos(math.radians(a)), y + R * math.sin(math.radians(a)))
                for a in (-90, -30, 30, 90, 150, 210)]

    cells = []
    for q in range(-2, 3):
        for r in range(-2, 3):
            if abs(q + r) > 2:
                continue
            x = 100 * 1.732 * (q + r / 2)
            y = 150 * r
            n = max(abs(q), abs(r), abs(q + r))
            cells.append((x, y, n))

    for x, y, n in cells:
        k.poly(hex_pts(x, y, 101), "third")
        k.poly(hex_pts(x, y, 81), "ground")

        if n == 0:
            f = 1.0
        elif n == 1:
            f = clamp(p * 2.4)
        else:
            f = clamp(p * 2.4 - 1.3)

        if f > 0.02:
            k.poly(hex_pts(x, y, 88 * f), "accent")

        if f > 0.5 and n != 0:
            k.line(x - 45, y - 22, x - 20, y - 40, 20, "paper", alpha=(f - 0.5) * 1.4)

    cx = 0
    cy = 4 * math.sin(t * 3)
    k.circle(cx + 6 * g, cy - 36 * g, 28 * g, "ink")
    k.circle(cx + 6 * g, cy - 36 * g, 21 * g, "paper")
    k.line(cx - 11 * g, cy, cx + 18 * g, cy, 66 * g, "ink")
    k.line(cx - 11 * g, cy, cx + 18 * g, cy, 48 * g, "paper")
    k.rect(cx - 2 * g, cy, 12 * g, 50 * g, "ink")
    k.rect(cx + 20 * g, cy, 12 * g, 46 * g, "ink")
    k.circle(cx - 40 * g, cy, 24 * g, "ink")
    k.circle(cx - 47 * g, cy - 7 * g, 6 * g, "paper")