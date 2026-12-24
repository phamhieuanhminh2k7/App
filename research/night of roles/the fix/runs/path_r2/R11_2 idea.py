import math
def draw(k, s, t, c):
    cols, rows = 7, 6
    pts = []
    for r in range(rows):
        for i in range(cols):
            col = i if r % 2 == 0 else cols - 1 - i
            x = -405 + col * 135 + (18 if r % 2 else -18)
            y = -375 + r * 150 + 14 * math.sin(col * 2.1 + r)
            pts.append((x, y))

    n = len(pts)
    pos = max(0.0, min(1.0, s)) * (n - 1)
    idx = int(pos)
    f = pos - idx
    ax, ay = pts[idx]
    bx, by = pts[min(idx + 1, n - 1)]
    beex = ax + (bx - ax) * f
    beey = ay + (by - ay) * f - 35 * math.sin(math.pi * f)

    # flight trail
    for i in range(idx):
        k.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 9, "ink")
    k.line(ax, ay, beex, beey, 9, "ink")

    # flowers: visited ones bloom bigger and change colour
    for i, (x, y) in enumerate(pts):
        v = max(0.0, min(1.0, pos - i + 1))
        size = 1 + 0.3 * v
        petal = "accent" if v > 0.5 else "second"
        turn = 0.08 * math.sin(t * 1.5 + i)
        for p in range(5):
            a = turn + p * 2 * math.pi / 5 + v * 0.6
            k.circle(x + 27 * size * math.cos(a), y + 27 * size * math.sin(a), 21 * size, petal, 1)
        k.circle(x, y, 18 * size, "third" if v > 0.5 else "paper", 1)

    # bee
    by2 = beey + 6 * math.sin(t * 7)
    flap = 8 * math.sin(t * 30)
    k.circle(beex - 16, by2 - 42 - flap, 27, "paper", 0.95)
    k.ring(beex - 16, by2 - 42 - flap, 27, 27, 5, "ink")
    k.circle(beex + 18, by2 - 40 + flap, 23, "paper", 0.95)
    k.ring(beex + 18, by2 - 40 + flap, 23, 23, 5, "ink")
    k.circle(beex, by2, 41, "ink", 1)
    k.circle(beex, by2, 34, "third", 1)
    k.rect(beex - 9, by2, 13, 64, "ink", 0, 1, 6)
    k.rect(beex + 14, by2, 11, 54, "ink", 0, 1, 5)
    d = -1 if (idx // cols) % 2 else 1
    k.circle(beex + 37 * d, by2 - 4, 22, "ink", 1)
    k.circle(beex + 44 * d, by2 - 10, 6, "paper", 1)