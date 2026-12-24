import math
def draw(k, s, t, c):
    k.rect(0, 0, 1000, 1000, "paper")

    # field of many tiny flowers, lighting up as they are visited
    cols, rows = 12, 5
    total = cols * rows
    done = s * total
    bx, by = 0, -400
    for i in range(total):
        r = i // cols
        col = i % cols
        if r % 2:
            col = cols - 1 - col
        x = -440 + col * 80
        y = 90 + r * 85
        visited = i < done
        petal = "accent" if visited else "ink"
        a = 1 if visited else 0.18
        for p in range(5):
            ang = p * 2 * math.pi / 5 - math.pi / 2
            k.circle(x + 18 * math.cos(ang), y + 18 * math.sin(ang), 15, petal, a)
        k.circle(x, y, 11, "third" if visited else "paper", 1)

    # position of the bee along the zigzag path
    f = min(done, total - 1)
    i0 = int(f)
    i1 = min(i0 + 1, total - 1)

    def pos(i):
        r = i // cols
        col = i % cols
        if r % 2:
            col = cols - 1 - col
        return -440 + col * 80, 90 + r * 85

    x0, y0 = pos(i0)
    x1, y1 = pos(i1)
    u = f - i0
    bx = x0 + (x1 - x0) * u
    by = y0 + (y1 - y0) * u - 45 + 6 * math.sin(t * 8)

    # honey jar above
    level = 20 + 270 * s
    k.rect(0, -220, 320, 330, "ink", round=60)
    k.rect(0, -220, 296, 306, "paper", round=50)
    k.rect(0, -75 - level / 2, 280, level, "third", round=min(40, level / 2))
    k.rect(0, -405, 260, 55, "second", round=16)
    k.rect(-105, -240, 24, 190, "paper", alpha=0.6, round=12)

    # bee
    flap = 10 * math.sin(t * 30)
    k.circle(bx - 8, by - 34 - flap, 22, "second", 0.6)
    k.circle(bx + 18, by - 32 + flap, 18, "second", 0.6)
    k.circle(bx, by, 34, "third")
    k.rect(bx - 6, by, 12, 64, "ink", round=6)
    k.rect(bx + 16, by, 10, 50, "ink", round=5)
    k.circle(bx - 34, by - 4, 21, "ink")
    k.circle(bx - 41, by - 9, 6, "paper")
