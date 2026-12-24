import math
def draw(k, s, t, c):
    k.rect(0, 0, 1000, 1000, "paper")
    # honey jar outline, filled by a stream of tiny flowers
    k.rect(0, 80, 560, 660, "ink", round=110)
    k.rect(0, 80, 520, 620, "paper", round=95)
    k.rect(0, -290, 420, 90, "second", round=25)
    k.rect(0, -240, 460, 30, "ink", round=12)

    cols, rows = 9, 11
    total = cols * rows
    shown = s * total

    def flower(x, y, r, i):
        petal = "accent" if i % 3 else "third"
        for p in range(5):
            a = p * 2 * math.pi / 5 + i
            k.circle(x + math.cos(a) * r, y + math.sin(a) * r, r * 0.7, petal, 1)
        k.circle(x, y, r * 0.55, "second", 1)

    for i in range(total):
        row, col = divmod(i, cols)
        x = -216 + col * 54 + (8 if row % 2 else -8)
        y = 355 - row * 54
        f = max(0.0, min(1.0, shown - i))
        if f > 0:
            # drop in from the jar mouth to its place
            yy = -240 + (y + 240) * f * f
            flower(x * f, yy, 17, i)

    # bee circling the lid
    bx = 340 * math.cos(t * 1.4)
    by = -340 + 70 * math.sin(t * 2.8)
    flap = 10 * math.sin(t * 30)
    k.circle(bx - 18, by - 40 - flap, 27, "third", 0.7)
    k.circle(bx + 20, by - 40 + flap, 27, "third", 0.7)
    k.circle(bx, by, 40, "second", 1)
    k.rect(bx - 10, by, 13, 74, "ink", round=6)
    k.rect(bx + 16, by, 11, 62, "ink", round=5)
    side = -1 if math.sin(t * 1.4) > 0 else 1
    k.circle(bx + side * 40, by - 4, 22, "ink", 1)
