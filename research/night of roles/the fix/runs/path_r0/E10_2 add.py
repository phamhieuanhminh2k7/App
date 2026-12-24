import math
def draw(k, s, t, c):
    s = max(0.0, min(1.0, s))
    # shadow and body
    k.rect(18, 45, 720, 760, "ink", alpha=0.15, round=50)
    k.rect(0, 25, 720, 760, "ink", round=50)
    k.rect(0, 25, 690, 730, "paper", round=38)
    # header
    k.rect(0, -255, 690, 170, "accent", round=38)
    k.rect(0, -200, 690, 60, "accent")
    for x in (-200, 200):
        k.circle(x, -275, 34, "ink", 1)
        k.rect(x, -340, 34, 140, "ink", round=17)

    segs = {
        1: "bc", 2: "abged", 3: "abgcd",
        4: "fgbc", 5: "afgcd", 6: "afgedc",
    }
    shapes = {
        "a": (0, -180, 190, 56), "g": (0, 0, 190, 56), "d": (0, 180, 190, 56),
        "f": (-95, -90, 56, 180), "b": (95, -90, 56, 180),
        "e": (-95, 90, 56, 180), "c": (95, 90, 56, 180),
    }

    def digit(n, cy):
        for ch in segs[n]:
            x, y, w, h = shapes[ch]
            k.rect(x, y + cy, w, h, "ink", round=28)

    p = s * 5
    i = min(5, int(p))
    f = p - i
    month = i + 1 if f < 0.5 else min(6, i + 2)
    digit(month, 80)

    # six month markers
    for m in range(6):
        x = -250 + m * 100
        k.circle(x, 335, 24, "second" if m < month else "ink", 1 if m < month else 0.2)

    # torn pages flying off
    for j in range(5):
        a = p - j
        if 0 < a < 1:
            side = 1 if j % 2 == 0 else -1
            x = side * 330 * a
            y = 90 + 260 * a * a - 120 * math.sin(math.pi * a)
            w = 300 * (1 - 0.45 * a)
            h = 320 * (1 - 0.45 * a)
            turn = side * 35 * a
            alpha = min(1.0, a * 8) * (1 - a)
            k.rect(x, y, w, h, "third", turn=turn, alpha=alpha, round=20)