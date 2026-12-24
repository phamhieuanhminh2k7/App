def draw(k, s, t, c):
    blobs = [(-220, -100, 150), (-90, -200, 170), (110, -200, 170), (240, -90, 145),
             (120, 0, 140), (-110, -10, 150), (0, -100, 220), (220, 50, 95)]
    k.line(80, 60, 120, 210, 100, "ink")
    for x, y, r in blobs:
        k.circle(x, y, r + 22, "ink")
    k.line(80, 60, 120, 210, 60, "paper")
    for x, y, r in blobs:
        k.circle(x, y, r, "paper")

    for x, y, r, a in [(-250, -130, 85, 160), (-100, -255, 90, 200), (120, -255, 90, 230),
                       (260, -110, 80, 280), (-150, 40, 75, 40)]:
        k.ring(x, y, r, r * 0.8, 20, "third", part=0.4, start=a)
    k.ring(215, 70, 65, 40, 20, "third", part=0.55, start=0)

    stay = [(-260, -110), (-160, -230), (10, -290), (180, -240), (280, -110)]
    fall = [(-230, 20), (-120, 40), (-10, 40), (110, 20), (210, -30)]
    ends = [(-310, 300), (-180, 390), (-50, 300), (220, 390), (320, 270)]

    def grey(x, y, i, a):
        if a <= 0:
            return
        a *= 0.5
        if i % 3 == 0:
            k.circle(x, y, 34, "ink", alpha=a)
        elif i % 3 == 1:
            k.rect(x, y, 60, 60, "ink", turn=20 + 30 * i, alpha=a, round=8)
        else:
            k.poly([(x, y - 40), (x + 38, y + 28), (x - 38, y + 28)], "ink", alpha=a)

    for i, (x, y) in enumerate(stay):
        grey(x, state(s, [y, y, 440]) + 3 * math.sin(t * 2 + i), i, state(s, [1, 1, 0]))
    for i, (x, y) in enumerate(fall):
        ex, ey = ends[i]
        grey(state(s, [x, ex, ex]), state(s, [y, ey, 455]), i + 1, state(s, [1, 1, 0]))

    r = state(s, [80, 90, 170]) * (1 + 0.04 * math.sin(t * 3))
    cy = -110

    def star(rad, col):
        pts = []
        for i in range(10):
            q = math.radians(-90 + i * 36)
            d = rad if i % 2 == 0 else rad * 0.48
            pts.append((d * math.cos(q), cy + d * math.sin(q)))
        k.poly(pts, col)

    star(r + 18, "ink")
    star(r, "accent")