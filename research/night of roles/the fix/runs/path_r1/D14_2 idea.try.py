import math
def draw(k, s, t, c):
    e = s * s * (3 - 2 * s)

    # moon, the place the pile is heading
    k.circle(310, -350, 95, "third", 1)
    k.circle(280, -375, 22, "paper", 0.5)
    k.circle(340, -320, 15, "paper", 0.5)

    # head in profile, facing right
    k.rect(-150, 410, 190, 180, "ink")
    k.circle(-90, 210, 220, "ink", 1)
    k.poly([(105, 150), (200, 270), (110, 285)], "ink", 1)
    k.poly([(0, 300), (125, 295), (110, 390), (-20, 420)], "ink", 1)

    # closed eye: imagining
    k.line(45, 180, 75, 196, 12, "paper")
    k.line(75, 196, 108, 180, 12, "paper")

    # window into the mind
    k.circle(-120, 165, 135, "paper", 1)

    # folded pile: grows from a thin sheet up out of the head
    base = 230
    top = 180 - e * 640
    height = base - top
    sway = math.sin(t * 2) * 14 * e
    step = 26
    n = int(height / step) + 1
    for i in range(n):
        low = i * step
        h = min(step, height - low)
        if h <= 0:
            continue
        f = (low + h / 2) / height
        x = -120 + sway * f * f
        y = base - low - h / 2
        col = "accent" if i % 2 == 0 else "second"
        k.rect(x, y, 170, h + 1, col, 0, 1, 4)

    # top sheet, folded corner
    x = -120 + sway
    k.rect(x, top, 190, 16, "accent", 0, 1, 6)
    k.poly([(x + 45, top - 8), (x + 95, top - 8), (x + 95, top - 45)], "second", 1)

    # sparks of thought beside the pile
    for j in range(3):
        a = e * (0.6 + 0.4 * math.sin(t * 4 + j * 2))
        yy = top + 40 + j * 75
        side = -1 if j % 2 == 0 else 1
        k.line(x + side * 125, yy, x + side * (125 + 55 * a), yy - 20 * a, 12 * a, "third")