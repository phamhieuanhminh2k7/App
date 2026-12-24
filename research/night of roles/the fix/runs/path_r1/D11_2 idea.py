import math
def draw(k, s, t, c):
    k.rect(0, 0, 960, 960, "ink", round=90)
    # each doubling copies the whole patch, so the last one copies half the pond
    for i in range(64):
        col = (i & 1) + ((i >> 2) & 1) * 2 + ((i >> 4) & 1) * 4
        row = ((i >> 1) & 1) + ((i >> 3) & 1) * 2 + ((i >> 5) & 1) * 4
        x = -392 + col * 112
        y = 392 - row * 112
        new = i >= 32
        r = 50
        colour = "second"
        if new:
            delay = (col + (row - 4)) / 10 * 0.3
            p = max(0, min(1, (s - delay) / 0.7))
            if p <= 0:
                k.ring(x, y, 14 + 3 * math.sin(t * 2 + i), 8, 3, "paper")
                continue
            e = p * p * (3 - 2 * p)
            y += 448 * (1 - e)
            r = 50 * (0.4 + 0.6 * e)
            colour = "accent"
        y += 3 * math.sin(t * 1.6 + col * 0.8 + row * 0.5)
        k.circle(x, y, r, colour)
        a = -0.8 + 0.12 * math.sin(t + i)
        k.poly([(x, y),
                (x + 1.15 * r * math.cos(a - 0.3), y + 1.15 * r * math.sin(a - 0.3)),
                (x + 1.15 * r * math.cos(a + 0.3), y + 1.15 * r * math.sin(a + 0.3))], "ink")
        if i % 13 == 5:
            k.circle(x - 12, y + 8, r * 0.3, "paper")
            k.circle(x - 12, y + 8, r * 0.13, "third")