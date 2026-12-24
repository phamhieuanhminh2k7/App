def draw(k, s, t, c):
    q = soft(clamp(s))
    p = soft(clamp(s - 1))
    side = lerp(640, 240, p)
    th = lerp(32, 22, p)
    spots = [(-280, -280), (0, -280), (280, -280),
             (-280, 0), (0, 0), (280, 0),
             (-280, 280)]

    def sun(x, y, m, a):
        pulse = 1 + 0.04 * math.sin(t * 2)
        for i in range(8):
            g = math.radians(i * 45)
            u, v = math.cos(g), math.sin(g)
            k.line(x + u * 165 * m * pulse, y + v * 165 * m * pulse,
                   x + u * 225 * m * pulse, y + v * 225 * m * pulse, 44 * m, "accent", alpha=a)
        k.circle(x, y, 120 * m, "accent", alpha=a)

    for i in range(6, -1, -1):
        if i > 0 and p <= 0:
            continue
        x = lerp(0, spots[i][0], p)
        y = lerp(0, spots[i][1], p)
        k.rect(x, y, side, side, "ink", round=side * 0.08)
        k.rect(x, y, side - 2 * th, side - 2 * th, "ground", round=side * 0.05)
        k.rect(x, y, side - 2 * th, side - 2 * th, "paper", alpha=q, round=side * 0.05)
        if q > 0:
            sun(x, y + lerp(380, 0, q) * (1 - p), side / 640 * lerp(0.6, 1, q), q)