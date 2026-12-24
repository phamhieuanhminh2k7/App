import math
def draw(k, s, t, c):
    k.rect(0, 0, 1000, 1000, "paper")

    def ease(a, b):
        u = max(0.0, min(1.0, (s - a) / (b - a)))
        return u * u * (3 - 2 * u)

    # Balance: the newest doubling (16) against all before it (1+2+4+8, plus 1 spare)
    tip = ease(0.55, 0.95)
    ang = -0.22 * (1 - tip)
    px, py = 0, -40
    L = 280
    dx, dy = L * math.cos(ang), L * math.sin(ang)
    k.poly([(0, -40), (-110, 360), (110, 360)], "ink")
    k.rect(0, 375, 420, 40, "ink", round=18)
    k.line(px - dx, py - dy, px + dx, py + dy, 24, "ink")
    k.circle(px, py, 30, "third")

    ends = [(px - dx, py - dy), (px + dx, py + dy)]
    for x, y in ends:
        base = y + 190
        k.line(x, y, x - 150, base, 8, "ink")
        k.line(x, y, x + 150, base, 8, "ink")
        k.rect(x, base + 12, 340, 24, "ink", round=12)
        k.circle(x, y, 16, "ink")

    def block(x, y, col):
        k.rect(x, y, 56, 56, col, round=12)

    # left pan: earlier groups 1, 2, 4, 8 and one starter
    lx, ly = ends[0]
    base = ly + 190
    cols = ["second"] + ["second"] + ["third"] * 2 + ["second"] * 4 + ["third"] * 8
    for i in range(16):
        col = i % 4
        row = i // 4
        block(lx - 96 + col * 64, base - 30 - row * 62, cols[i])

    # right pan: the doubling drops in as one equal group
    rx, ry = ends[1]
    base = ry + 190
    for i in range(16):
        col = i % 4
        row = i // 4
        d = ease(0.04 + row * 0.09, 0.34 + row * 0.09)
        tx, ty = rx - 96 + col * 64, base - 30 - row * 62
        y = -560 + (ty + 560) * d
        if d > 0:
            block(tx, y, "accent")

    # matching glow dots once level
    if tip > 0.98:
        r = 20 + 5 * math.sin(t * 4)
        k.rect(0, -360, 110, 26, "accent", round=13)
        k.rect(0, -305, 110, 26, "accent", round=13)
        k.circle(-160, -332, r, "third")
        k.circle(160, -332, r, "third")
