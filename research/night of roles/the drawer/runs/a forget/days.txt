def draw(k, s, t, c):
    p = soft(clamp(s))
    q = soft(clamp(s - 1))

    big = 720
    small = 240
    spots = [(-270, -270), (0, -270), (270, -270),
             (-270, 0), (0, 0), (270, 0),
             (-270, 270)]

    size = lerp(big, small, q)
    round_ = lerp(70, 34, q)
    count = 7 if s > 1 else 1
    pulse = 1 + 0.025 * math.sin(t * 2)

    for i in range(count - 1, -1, -1):
        x = lerp(0, spots[i][0], q)
        y = lerp(0, spots[i][1], q)

        if p < 1:
            k.rect(x, y, size, size, "ink", round=round_)
            k.rect(x, y, size - 56, size - 56, "ground", round=max(0, round_ - 28))
        k.rect(x, y, size, size, "third", alpha=p, round=round_)

        if p > 0:
            a = clamp(p * 2.5)
            grow = lerp(0.35, 1, p)
            sy = y + size * 0.24 * (1 - p)
            unit = size * grow
            thick = max(20 * grow, unit * 0.055)
            k.circle(x, sy, unit * 0.19, "accent", alpha=a)
            for n in range(8):
                ang = math.radians(n * 45)
                dx = math.cos(ang)
                dy = math.sin(ang)
                r1 = unit * 0.27
                r2 = unit * 0.37 * pulse
                k.line(x + dx * r1, sy + dy * r1,
                       x + dx * r2, sy + dy * r2,
                       thick, "accent", alpha=a)