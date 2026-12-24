import math
def draw(k, s, t, c):
    def ease(a, b):
        u = min(1, max(0, (s - a) / (b - a)))
        return u * u * (3 - 2 * u)

    fall = ease(0.05, 0.55)
    level = ease(0.48, 0.82)
    wobble = 0.035 * math.sin(level * math.pi * 3) * (1 - level)
    a = 0.2 * (1 - level) - wobble
    py = -190
    dx = 290 * math.cos(a)
    dy = 290 * math.sin(a)

    k.rect(0, 130, 34, 640, "ink", round=12)
    k.rect(0, 450, 360, 50, "ink", round=20)

    ends = [(-dx, py + dy), (dx, py - dy)]
    k.line(ends[0][0], ends[0][1], ends[1][0], ends[1][1], 30, "ink")
    k.circle(0, py, 42, "ink")
    k.circle(0, py, 17, "paper")

    pans = []
    for x, y in ends:
        floor = y + 350
        pans.append((x, floor))
        k.line(x, y, x - 140, floor, 8, "ink")
        k.line(x, y, x + 140, floor, 8, "ink")
        k.rect(x, floor + 13, 320, 28, "ink", round=12)
        k.circle(x, y, 22, "ink")

    unit = 24
    x, base = pans[0]
    for n, col in [(1, "second"), (1, "third"), (2, "second"), (4, "third")]:
        h = n * unit
        k.rect(x, base - h / 2, 210, h - 5, col, round=6)
        base -= h

    x, base = pans[1]
    h = 8 * unit
    cy = base - h / 2 - (1 - fall) * 340
    k.rect(x, cy, 210, h - 5, "accent", round=10)

    pop = ease(0.82, 1)
    if pop > 0:
        r = pop * (1 + 0.04 * math.sin(t * 4))
        k.circle(0, -370, 100 * r, "accent")
        k.rect(0, -395, 105 * r, 26 * r, "paper", round=8)
        k.rect(0, -345, 105 * r, 26 * r, "paper", round=8)
