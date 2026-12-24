def draw(k, s, t, c):
    R = 355
    RX, RY = 425, 130
    p1 = clamp(s)
    p2 = clamp(s - 1)
    tilt = 30 * soft(p2)

    def point(u, deg):
        th = math.pi - 2 * math.pi * u
        a = math.radians(deg)
        x = RX * math.cos(th)
        y = RY * math.sin(th)
        return (x * math.cos(a) - y * math.sin(a),
                x * math.sin(a) + y * math.cos(a))

    def trail(progress, deg, front):
        n = 26
        for i in range(n):
            u0 = i / n
            u1 = min((i + 0.6) / n, progress)
            if u1 <= u0:
                continue
            is_front = (i + 0.3) / n < 0.5
            if is_front != front:
                continue
            um = (u0 + u1) / 2
            pts = [point(u0, deg), point(um, deg), point(u1, deg)]
            if front:
                for a, b in zip(pts, pts[1:]):
                    k.line(a[0], a[1], b[0], b[1], 42, "ink")
                for a, b in zip(pts, pts[1:]):
                    k.line(a[0], a[1], b[0], b[1], 26, "accent")
            else:
                for a, b in zip(pts, pts[1:]):
                    k.line(a[0], a[1], b[0], b[1], 22, "accent")

    # back halves, seen outside the globe
    trail(p1, tilt, False)
    trail(p2, -tilt, False)

    # globe
    k.circle(0, 0, R + 14, "ink")
    k.circle(0, 0, R, "second")
    k.poly([(-240, -220), (-150, -280), (-40, -270), (-20, -210), (-80, -170),
            (-70, -110), (-130, -80), (-160, -20), (-200, -60), (-270, -100),
            (-290, -150)], "third")
    k.poly([(-110, 20), (-30, 40), (20, 90), (-10, 150), (-50, 200),
            (-70, 280), (-110, 210), (-120, 130), (-150, 70)], "third")
    k.poly([(80, -250), (170, -270), (260, -200), (240, -150), (300, -90),
            (290, -20), (220, -40), (180, 10), (110, -20), (90, -90),
            (130, -140), (70, -190)], "third")
    k.poly([(150, 110), (230, 90), (280, 130), (240, 210), (170, 220),
            (130, 170)], "third")

    # back halves, faint through the globe
    for progress, deg in ((p1, tilt), (p2, -tilt)):
        for i in range(13, 26):
            u0 = i / 26
            u1 = min((i + 0.6) / 26, progress)
            if u1 <= u0:
                continue
            a, b = point(u0, deg), point(u1, deg)
            if math.hypot(a[0], a[1]) < R and math.hypot(b[0], b[1]) < R:
                k.line(a[0], a[1], b[0], b[1], 20, "accent", alpha=0.4)

    trail(p1, tilt, True)
    trail(p2, -tilt, True)

    # bee
    if s <= 1:
        u, deg = p1, tilt
    else:
        u, deg = p2, -tilt
    bx, by = point(u, deg)
    # resting spot sits on the globe's left edge
    bx += 55 * (1 - soft(clamp(s * 5)))
    by += 7 * math.sin(t * 3)
    size = 1 - 0.2 * max(0, math.sin(2 * math.pi * u - math.pi))

    def circ(dx, dy, r, col, alpha=1):
        k.circle(bx + dx * size, by + dy * size, r * size, col, alpha)

    flap = 5 * math.sin(t * 14)
    circ(-14, -45 - flap, 33, "ink")
    circ(-14, -45 - flap, 24, "paper")
    circ(22, -42 + flap, 29, "ink")
    circ(22, -42 + flap, 20, "paper")
    k.poly([(bx - 45 * size, by - 16 * size), (bx - 70 * size, by),
            (bx - 45 * size, by + 16 * size)], "ink")
    circ(-18, 0, 44, "ink")
    circ(18, 0, 44, "ink")
    circ(-18, 0, 34, "accent")
    circ(18, 0, 34, "accent")
    k.rect(bx, by, 36 * size, 68 * size, "accent")
    k.rect(bx - 16 * size, by, 17 * size, 70 * size, "ink", round=6)
    k.rect(bx + 14 * size, by, 17 * size, 70 * size, "ink", round=6)
    circ(36, -8, 10, "ink")