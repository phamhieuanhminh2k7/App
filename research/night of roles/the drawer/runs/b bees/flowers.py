def draw(k, s, t, c):
    p = clamp(s)

    def flower(x, y, r, col, turn):
        if r < 2:
            return
        for i in range(6):
            a = math.radians(i * 60 + turn)
            k.circle(x + 0.6 * r * math.cos(a), y + 0.6 * r * math.sin(a), 0.4 * r, col)
        k.circle(x, y, 0.52 * r, col)
        k.circle(x, y, 0.34 * r, "accent")

    cols = ["paper", "second", "third"]
    for row in range(7):
        for col in range(7):
            if row == 3 and col == 3:
                continue
            x = (col - 3) * 140 + (10 if row % 2 else -10)
            y = (row - 3) * 140
            far = math.hypot(col - 3, row - 3)
            q = clamp(p * 2.2 - far * 0.25)
            if q > 0:
                flower(x, y, 60 * back(q), cols[(col + 2 * row) % 3], row * 17 + col * 29)

    z = ease_out(p)
    flower(lerp(0, -10, z), 0, lerp(370, 66, z), "paper", math.sin(t) * 3)

    u = lerp(95, 28, z)
    x = lerp(0, -10, z)
    y = math.sin(t * 3) * u * 0.08
    k.circle(x - 0.35 * u, y - 0.75 * u, 0.5 * u, "paper")
    k.circle(x + 0.2 * u, y - 0.72 * u, 0.4 * u, "paper")
    k.rect(x, y, 2.3 * u, 1.55 * u, "ink", round=0.77 * u)
    k.rect(x, y, 1.95 * u, 1.2 * u, "accent", round=0.6 * u)
    k.rect(x - 0.35 * u, y, 0.28 * u, 1.2 * u, "ink")
    k.rect(x + 0.2 * u, y, 0.28 * u, 1.2 * u, "ink")
    k.circle(x + 1.05 * u, y - 0.05 * u, 0.5 * u, "ink")
    k.circle(x + 1.2 * u, y - 0.2 * u, 0.12 * u, "paper")