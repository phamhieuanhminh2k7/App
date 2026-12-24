import math
def draw(k, s, t, c):
    k.rect(0, -30, 920, 900, "second", round=60)

    def pad(x, y, col, a):
        k.circle(x, y, 49, col)
        k.poly([(x, y),
                (x + 56 * math.cos(a - 0.3), y + 56 * math.sin(a - 0.3)),
                (x + 56 * math.cos(a + 0.3), y + 56 * math.sin(a + 0.3))], "second")
        k.circle(x, y, 7, "paper")

    def ease(u):
        u = max(0, min(1, u))
        return u * u * (3 - 2 * u)

    cells = [(i, j) for j in range(8) for i in range(4)]

    for i, j in cells:
        a = -1.2 + 0.12 * math.sin(t * 1.5 + i + j)
        pad(-385 + i * 110, -415 + j * 110, "third", a)

    for i, j in cells:
        u = ease((s - 0.04 * j - 0.03 * (3 - i)) / 0.62)
        if u > 0:
            x = -385 + i * 110 + 440 * u
            y = -415 + j * 110 - 35 * math.sin(math.pi * u)
            a = -1.2 + 0.12 * math.sin(t * 1.5 + i + j + 4)
            pad(x, y, "accent", a)

    def bracket(x1, x2, col):
        k.line(x1, 450, x2, 450, 16, col)
        k.line(x1, 450, x1, 428, 16, col)
        k.line(x2, 450, x2, 428, 16, col)

    bracket(-430, -12, "third")
    g = ease((s - 0.7) / 0.3)
    if g > 0:
        bracket(12, 12 + 418 * g, "accent")
