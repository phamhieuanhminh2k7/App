import math
def draw(k, s, t, c):
    e = max(0.0, min(1.0, s))
    e = e * e * (3 - 2 * e)
    a = 3 * math.pi / 4
    phi = 0.12 * t + 1.6 * e

    def gear(cx, cy, pitch, n, turn):
        pts = []
        step = 2 * math.pi / n
        for i in range(n):
            base = turn + i * step
            for off, r in ((-0.32, pitch - 22), (-0.16, pitch + 24), (0.16, pitch + 24), (0.32, pitch - 22)):
                q = base + off * step
                pts.append((cx + r * math.cos(q), cy + r * math.sin(q)))
        return pts

    bx, by = 90, -90
    sx, sy = -195, 195
    big = gear(bx, by, 312, 24, a + phi)
    k.poly(big, "ink", 0.16)
    k.poly(big, "second", e)

    k.circle(bx, by, 220, "paper", 1)
    for i in range(6):
        q = phi + i * math.pi / 3
        x = bx + 235 * math.cos(q)
        y = by + 235 * math.sin(q)
        k.line(bx, by, x, y, 42, "second" if e > 0.5 else "ink")
    k.circle(bx, by, 72, "ink", 1)
    k.circle(bx, by, 26, "paper", 1)

    small_turn = a + math.pi + math.pi / 7 - phi * 24 / 7
    k.poly(gear(sx, sy, 91, 7, small_turn), "accent", 1)
    k.circle(sx, sy, 34, "paper", 1)
    k.circle(sx, sy, 14, "ink", 1)

    pulse = 1 + 0.08 * math.sin(t * 3)
    for i in range(3):
        q = math.pi * (0.58 + 0.17 * i)
        r1 = 135
        r2 = 135 + (55 * pulse) * (1 - 0.3 * e)
        k.line(sx + r1 * math.cos(q), sy + r1 * math.sin(q),
               sx + r2 * math.cos(q), sy + r2 * math.sin(q), 18, "accent")