def draw(k, s, t, c):
    floor = 320
    w = state(s, [430, 190, 610, 610])
    h = state(s, [430, 125, 610, 610])
    edge = state(s, [22, 20, 48, 48])
    base_r = state(s, [0, 62, 0, 0])
    corner_r = state(s, [0, 62, 0, 190])
    low_r = state(s, [0, 30, 0, 0])
    pool = state(s, [0, 1, 0, 0])
    drip = state(s, [0, 0, 0, 1])

    def block(left, top, right, bottom, radii):
        tl, tr, br, bl = radii
        corners = [
            (left + tl, top + tl, tl, 180),
            (right - tr, top + tr, tr, 270),
            (right - br, bottom - br, br, 0),
            (left + bl, bottom - bl, bl, 90),
        ]
        points = []
        for x, y, r, start in corners:
            for i in range(13):
                a = math.radians(start + i * 7.5)
                points.append((x + r * math.cos(a), y + r * math.sin(a)))
        return points

    def oval(x, y, rx, ry):
        return [(x + rx * math.cos(i * math.pi / 32),
                 y + ry * math.sin(i * math.pi / 32)) for i in range(64)]

    k.line(-470, floor + 12, 470, floor + 12, 24, "ink")

    if pool > 0.005:
        rx = 430 * pool + 3 * math.sin(t * 2) * pool
        ry = 75 * pool
        k.poly(oval(0, floor + 8, rx + 20 * pool, ry + 20 * pool), "ink")
        k.poly(oval(0, floor + 8, rx, ry), "second")
        k.line(-320 * pool, floor + 14, -200 * pool, floor + 42 * pool,
               20 * pool, "paper", alpha=pool)

    left, right = -w / 2, w / 2
    bottom = floor + 12
    top = bottom - h
    radii = (base_r, corner_r, low_r, low_r)
    k.poly(block(left, top, right, bottom, radii), "ink")
    inner = tuple(max(r - edge, 0) for r in radii)
    k.poly(block(left + edge, top + edge, right - edge, bottom - edge, inner),
           "second")

    x = left + edge + w * 0.11
    y = top + edge + h * 0.11
    k.line(x, y + h * 0.08, x, y + h * 0.38, 28, "paper")
    k.line(x + w * 0.08, y, x + w * 0.27, y, 28, "paper")

    if drip > 0.005:
        dx = lerp(230, 405, drip)
        dy = lerp(-230, -80, drip) + 6 * math.sin(t * 2)
        r = 52 * drip

        def drop(radius, tip):
            k.poly([(dx, dy - tip),
                    (dx + radius * 0.88, dy - radius * 0.47),
                    (dx - radius * 0.88, dy - radius * 0.47)], colour)
            k.circle(dx, dy, radius, colour)

        colour = "ink"
        drop(r + 18 * drip, 2.3 * r + 30 * drip)
        colour = "second"
        drop(r, 2.3 * r)
        k.circle(dx - r * 0.35, dy + r * 0.1, r * 0.22, "paper")