import math
def draw(k, s, t, c):
    # Idea: a huge field of tiny blossoms seen from above, lit up one by one as a bee sweeps across them
    k.rect(0, 0, 1000, 1000, "paper")
    cols, rows = 14, 12
    total = cols * rows
    lit = s * total

    def spot(i):
        r = i // cols
        q = i % cols
        if r % 2:
            q = cols - 1 - q
        x = -455 + q * 70 + 12 * math.sin(i * 2.3)
        y = -270 + r * 66 + 10 * math.cos(i * 1.7)
        return x, y

    # counter bar at top: fills as flowers are visited
    k.rect(0, -415, 860, 70, "ink", round=35)
    k.rect(0, -415, 840, 50, "paper", round=25)
    w = 50 + 790 * s
    k.rect(-420 + w / 2, -415, w, 50, "accent", round=25)

    for i in range(total):
        x, y = spot(i)
        on = max(0, min(1, lit - i))
        col = ["accent", "second", "third"][(i * 7) % 3]
        if on <= 0:
            k.circle(x, y, 10, "ink", 0.3)
        else:
            rad = 17 * on
            for p in range(5):
                a = p * 2 * math.pi / 5 + i
                k.circle(x + rad * math.cos(a), y + rad * math.sin(a), 13 * on, col, 1)
            k.circle(x, y, 9 * on, "ink", 1)

    # bee travels along the zigzag
    f = min(lit, total - 1)
    i = int(f)
    j = min(i + 1, total - 1)
    ax, ay = spot(i)
    bx, by = spot(j)
    u = f - i
    x = ax + (bx - ax) * u
    y = ay + (by - ay) * u - 15 + 6 * math.sin(t * 8)
    flap = 8 * math.sin(t * 30)
    k.circle(x - 14, y - 40 - flap, 27, "ink")
    k.circle(x - 14, y - 40 - flap, 20, "paper")
    k.circle(x + 24, y - 38 + flap, 24, "ink")
    k.circle(x + 24, y - 38 + flap, 17, "paper")
    k.rect(x, y, 92, 62, "ink", round=31)
    k.rect(x, y, 80, 50, "accent", round=25)
    k.rect(x - 12, y, 13, 50, "ink")
    k.rect(x + 12, y, 13, 50, "ink")
    k.circle(x + 44, y - 4, 23, "ink")
    k.circle(x + 51, y - 10, 6, "paper")
