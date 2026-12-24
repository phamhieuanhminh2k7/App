def draw(k, s, t, c):
    p1 = clamp(s)
    p2 = clamp(s - 1)
    tilt1 = 35 * soft(clamp(p2 * 2))

    def pt(a, tilt, rx=420):
        q, r = math.radians(a), math.radians(tilt)
        x, y = rx * math.cos(q), 115 * math.sin(q)
        return (x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r))

    def loop(p, tilt, front):
        n = 22
        for i in range(n):
            a0 = i / n
            a1 = min((i + 0.62) / n, p)
            if a1 <= a0:
                continue
            mid = 180 - 360 * (i + 0.31) / n
            if (math.sin(math.radians(mid)) >= 0) != front:
                continue
            prev = pt(180 - 360 * a0, tilt)
            for j in range(1, 4):
                cur = pt(180 - 360 * lerp(a0, a1, j / 3), tilt)
                k.line(prev[0], prev[1], cur[0], cur[1], 28, "accent")
                prev = cur

    loop(p1, tilt1, False)
    loop(p2, -35, False)

    k.circle(0, 0, 320, "second")
    lands = [
        [(-230, -170), (-130, -250), (-30, -220), (-60, -140), (-10, -90), (-100, -40), (-150, -80), (-240, -90)],
        [(-90, 30), (10, 50), (50, 110), (0, 170), (-30, 260), (-80, 180), (-120, 90)],
        [(80, -240), (180, -200), (260, -100), (200, -50), (230, 40), (140, 90), (90, 0), (110, -80), (50, -150)],
        [(180, 160), (250, 130), (230, 200), (160, 230)]]
    for land in lands:
        k.poly(land, "third")

    loop(p1, tilt1, True)
    loop(p2, -35, True)

    x, y = pt(180 - 360 * p1, tilt1, lerp(340, 420, clamp(p1 * 4)))
    if p2 > 0:
        nx, ny = pt(180 - 360 * p2, -35)
        m = soft(clamp(p2 * 5))
        x, y = lerp(x, nx, m), lerp(y, ny, m)
    y += math.sin(t * 3) * 5

    k.circle(x - 18, y - 48, 32, "paper")
    k.circle(x + 18, y - 46, 26, "paper")
    k.rect(x, y, 124, 86, "ink", round=43)
    k.rect(x, y, 106, 68, "accent", round=34)
    k.rect(x - 18, y, 16, 68, "ink")
    k.rect(x + 12, y, 16, 68, "ink")
    k.circle(x + 58, y - 3, 30, "ink")
    k.circle(x + 66, y - 10, 8, "paper")