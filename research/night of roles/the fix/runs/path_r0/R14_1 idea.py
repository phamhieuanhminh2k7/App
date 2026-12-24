import math
def draw(k, s, t, c):
    import math

    cx, top, a, b = -80, 130, 300, 260

    def half(d):
        return a * math.sqrt(max(0, 1 - (d / b) ** 2))

    def band(d0, d1, colour, alpha=1):
        right = []
        left = []
        for j in range(7):
            d = d0 + (d1 - d0) * j / 6
            right.append((cx + half(d), top + d))
            left.append((cx - half(d), top + d))
        k.poly(right + left[::-1], colour, alpha)

    # spoon
    k.rect(345, top + 22, 290, 52, "ink", turn=0, round=26)
    band(0, b, "ink")
    inner = b - 22
    k.poly([(cx + (a - 22) * math.cos(math.pi * j / 30), top + inner * math.sin(math.pi * j / 30)) for j in range(31)], "paper")

    # honey, one twelfth per bee
    a, b = a - 22, inner
    step = b / 12
    total = max(0, min(1, s)) * 12
    for i in range(12):
        p = max(0, min(1, total - i))
        if p > 0:
            d1 = b - i * step
            d0 = d1 - step * p
            band(d0, d1, "accent")
            if p > 0.95:
                k.line(cx - half(d0) + 4, top + d0, cx + half(d0) - 4, top + d0, 3, "paper")

    # bees
    for i in range(12):
        p = max(0, min(1, total - i))
        x = -400 + (i % 6) * 160
        y = -370 + (i // 6) * 190
        alive = 1 - p
        y += math.sin(t * 4 + i) * 9 * alive + 25 * p
        flap = math.sin(t * 22 + i) * 7
        if alive > 0:
            k.circle(x - 14, y - 45 - flap, 27, "third", alive * 0.8)
            k.circle(x + 22, y - 43 + flap, 23, "third", alive * 0.8)
        body = [(x + 58 * math.cos(math.pi * j / 12), y + 40 * math.sin(math.pi * j / 12)) for j in range(24)]
        k.poly(body, "ink", 0.22 + 0.78 * alive)
        if alive > 0:
            k.poly([(x + 52 * math.cos(math.pi * j / 12), y + 34 * math.sin(math.pi * j / 12)) for j in range(24)], "accent", alive)
            k.rect(x - 8, y, 15, 66, "ink", alpha=alive)
            k.rect(x + 22, y, 15, 56, "ink", alpha=alive)
        k.circle(x - 55, y - 4, 25, "ink", 0.22 + 0.78 * alive)
        k.circle(x - 63, y - 11, 6, "paper")
        if 0 < p < 1:
            level = top + b - i * step
            dy = y + 45 + (level - y - 45) * min(1, p * 1.4)
            k.circle(x + (cx - x) * min(1, p * 1.4), dy, 20, "accent")