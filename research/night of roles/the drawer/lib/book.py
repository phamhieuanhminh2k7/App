def draw(k, s, t, c):
    p = soft(clamp(s))
    q = clamp(s - 1)
    sx = lerp(0, 220, p)
    cy = state(s, [0, 0, 200])
    h = 240
    W = 440

    k.rect(sx - W / 2 - 8, cy + 14, W + 36, 2 * h + 44, "ink", round=24)
    k.rect(sx - W / 2 - 4, cy, W + 14, 2 * h + 20, "accent", round=16)
    k.rect(sx - W / 2 + 6, cy - 6, W - 30, 2 * h - 26, "paper", round=10)
    for i in range(5):
        y = cy - 150 + i * 72
        k.line(sx - W + 70, y, sx - 60, y, 20, "ink", alpha=0.35)

    co = math.cos(math.pi * p)
    edge = sx + W * co
    lift = -70 * math.sin(math.pi * p)

    def leaf(a, b, pad, col, alpha=1):
        xa = sx + (edge - sx) * a
        xb = sx + (edge - sx) * b
        k.poly([(xa, cy - h - pad + lift * a), (xb, cy - h - pad + lift * b),
                (xb, cy + h + pad + lift * b), (xa, cy + h + pad + lift * a)], col, alpha=alpha)

    leaf(0, 1.035, 24, "ink")
    leaf(0, 1.015, 10, "accent")
    if co >= 0:
        leaf(0.015, 0.95, -16, "paper")
        for i in range(5):
            y = -150 + i * 72
            k.line(sx + (edge - sx) * 0.13, cy + y + lift * 0.13,
                   sx + (edge - sx) * 0.84, cy + y + lift * 0.84, 20, "ink", alpha=0.35 * co)
    else:
        leaf(0.87, 0.9, 10, "ink", 0.5)
    k.line(sx, cy - h - 10, sx, cy + h + 10, 22, "ink")

    if q > 0:
        e = ease_out(q)
        x = 0
        y = lerp(cy, -250, e) + 8 * math.sin(t * 2) * q
        m = lerp(0.2, 1, e)
        lit = clamp(q * 2 - 1)
        k.circle(x, y, 185 * m, "second", alpha=0.25 * lit)
        for a in (-180, -135, -90, -45, 0):
            u, v = math.cos(math.radians(a)), math.sin(math.radians(a))
            k.line(x + u * 155 * m, y + v * 155 * m, x + u * 205 * m, y + v * 205 * m,
                   24 * m, "second", alpha=lit)
        k.circle(x, y, 128 * m, "ink", alpha=q)
        k.rect(x, y + 130 * m, 120 * m, 110 * m, "ink", alpha=q, round=20 * m)
        k.circle(x, y, 106 * m, "paper", alpha=q)
        k.circle(x, y, 106 * m, "second", alpha=lit)
        k.rect(x, y + 112 * m, 76 * m, 40 * m, "paper", alpha=q)
        k.line(x - 75 * m, y - 20 * m, x - 35 * m, y - 70 * m, 22 * m, "paper", alpha=q)
        k.line(x - 40 * m, y + 148 * m, x + 40 * m, y + 148 * m, 20 * m, "paper", alpha=q)