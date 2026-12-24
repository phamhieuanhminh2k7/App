import math
def draw(k, s, t, c):
    k.rect(0, 0, 1000, 1000, "paper")

    # a whole meadow that lights up flower by flower, seen as a field in rows
    rows = 11
    for r in range(rows):
        f = r / (rows - 1)
        y = -170 + 640 * f ** 1.35
        size = 9 + 34 * f
        n = int(17 - 10 * f)
        for i in range(n):
            x = -480 + 960 * (i + 0.5) / n + (20 + 20 * f) * math.sin(r * 2.7 + i * 1.9)
            sway = math.sin(t * 2 + i + r) * size * 0.12
            order = (i / n + r * 0.37 + i * 0.13) % 1
            on = max(0, min(1, (s * 1.15 - order) / 0.15))
            k.line(x, y, x + sway, y - size * 1.4, max(2, size * 0.18), "third")
            hx, hy = x + sway, y - size * 1.4
            colour = "accent" if (i + r) % 3 else "second"
            pr = size * (0.38 + 0.2 * on)
            for p in range(5):
                a = p * math.tau / 5 + r
                k.circle(hx + math.cos(a) * pr, hy + math.sin(a) * pr, pr * 0.75, colour, 0.3 + 0.7 * on)
            k.circle(hx, hy, pr * 0.6, "ink", 0.3 + 0.7 * on)

    # looping flight trail of the bee over the meadow
    def path(u):
        x = -410 + 820 * u
        y = -320 + 75 * math.sin(u * math.tau * 2.5)
        return x, y

    head = 0.04 + 0.92 * s
    steps = 60
    for i in range(steps):
        u = i / steps
        if u < head and i % 2 == 0:
            x1, y1 = path(u)
            x2, y2 = path(min(head, u + 1 / steps))
            k.line(x1, y1, x2, y2, 9, "ink")

    bx, by = path(head)
    by += math.sin(t * 9) * 6
    flap = math.sin(t * 30) * 14
    k.ring(bx - 14, by - 52 - flap, 25, 42, 8, "ink")
    k.ring(bx + 30, by - 50 + flap, 23, 38, 8, "ink")
    k.circle(bx, by, 43, "second")
    k.circle(bx - 25, by, 37, "second")
    k.rect(bx - 24, by, 16, 70, "ink", round=7)
    k.rect(bx + 6, by, 16, 76, "ink", round=7)
    k.circle(bx + 45, by - 5, 27, "ink")
    k.circle(bx + 53, by - 12, 7, "paper")
    k.poly([(bx - 58, by - 12), (bx - 88, by), (bx - 58, by + 12)], "ink")
