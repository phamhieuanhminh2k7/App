import math
def draw(k, s, t, c):
    k.rect(0, 0, 940, 860, "ink", round=110)
    k.rect(0, 0, 908, 828, "third", round=96)

    # halfway marker
    for i in range(12):
        k.rect(0, -374 + i * 68, 10, 36, "paper", alpha=0.8, round=5)

    def pad(x, y, r, colour, turn):
        k.circle(x, y, r, colour)
        k.poly([(x, y),
                (x + r * 1.1 * math.cos(turn - 0.3), y + r * 1.1 * math.sin(turn - 0.3)),
                (x + r * 1.1 * math.cos(turn + 0.3), y + r * 1.1 * math.sin(turn + 0.3))],
               "third")
        k.circle(x - r * 0.35, y - r * 0.3, r * 0.13, "paper", 0.6)

    def spot(col, row):
        x = -382 + col * 108
        y = -346 + row * 99
        return x, y + 3 * math.sin(t * 2 + col + row * 1.7)

    # the pads already there
    for row in range(8):
        for col in range(4):
            x, y = spot(col, row)
            pad(x, y, 47, "accent", -1.2 + (col * 2 + row) * 0.9)

    # each pad buds a twin that slides across to the empty half
    if s > 0.001:
        for row in range(8):
            for col in range(3, -1, -1):
                delay = (3 - col) * 0.06 + row * 0.01
                p = max(0.0, min(1.0, (s - delay) / (1 - 0.25)))
                if p > 0:
                    e = p * p * (3 - 2 * p)
                    x, y = spot(col, row)
                    r = 47 * (0.65 + 0.35 * e)
                    pad(x + 440 * e, y, r, "second", -1.2 + (col * 2 + row) * 0.9)

    # a frog on the first pad, watching the water vanish
    fx, fy = spot(1, 5)
    hop = 4 * math.sin(t * 3)
    k.circle(fx, fy + hop, 40, "ink")
    for side in (-1, 1):
        k.circle(fx + side * 24, fy - 34 + hop, 20, "ink")
        k.circle(fx + side * 24, fy - 36 + hop, 13, "paper")
        k.circle(fx + side * 24 + 6 * s, fy - 36 + hop, 6, "ink")
    k.line(fx - 18, fy + 8 + hop, fx, fy + 18 + hop, 6, "paper")
    k.line(fx, fy + 18 + hop, fx + 18, fy + 8 + hop, 6, "paper")