def draw(k, s, t, c):
    melt = soft(clamp(s - 2))
    m = max(0, min(s, 2))

    hill = [(-500, 40), (-430, -60), (-360, -160), (-310, -205), (-260, -220),
            (-200, -200), (-110, -120), (20, -20), (180, 60), (340, 110),
            (500, 140), (500, 500), (-500, 500)]
    k.poly(hill, "second")
    k.poly(hill, "paper", alpha=1 - melt)

    if melt > 0:
        sy = lerp(-200, -300, melt) + math.sin(t) * 4
        k.circle(240, sy, 95 * melt, "accent", alpha=melt)
        for i in range(8):
            a = i * math.pi / 4 + t * 0.1
            k.line(240 + 125 * melt * math.cos(a), sy + 125 * melt * math.sin(a),
                   240 + 165 * melt * math.cos(a), sy + 165 * melt * math.sin(a),
                   24, "accent", alpha=melt)

    def spot(u):
        return (state(u, [-265, -40, 75]),
                state(u, [-220, 40, 75]),
                state(u, [40, 170, 420]))

    # the track comes down the face of the hill toward us, widening
    trail = clamp(m * 3) * (1 - melt)
    if trail > 0:
        left, right = [], []
        for i in range(25):
            x, y, r = spot(m * i / 24)
            foot = y + r * 0.8
            half = r * 0.6
            left.append((x - half, foot))
            right.append((x + half, foot))
        k.poly(left + right[::-1], "third", alpha=trail)
        for side in (-0.3, 0.3):
            for i in range(12):
                x1, y1, r1 = spot(m * i / 12)
                x2, y2, r2 = spot(m * (i + 0.6) / 12)
                k.line(x1 + side * r1, y1 + r1 * 0.8, x2 + side * r2, y2 + r2 * 0.8,
                       20, "paper", alpha=trail)

    if melt > 0:
        def oval(px, py, rx, ry):
            pts = [(px + rx * math.cos(i * math.pi / 12),
                    py + ry * math.sin(i * math.pi / 12)) for i in range(24)]
            k.poly(pts, "third", alpha=melt)

        oval(-255, -135, 90 * melt, 34 * melt)
        oval(-190, -122, 45 * melt, 20 * melt)
        k.line(-295, -142, -250, -150, 20, "paper", alpha=melt)

    if melt < 1:
        x, y, r = spot(m)
        rr = r * (1 - melt)
        cy = y + (r - rr) * 0.8 + math.sin(t * 2) * 3 * (1 - melt)
        a = 1 - clamp((melt - 0.6) / 0.4)
        k.circle(x, cy, rr, "ink", alpha=a)
        edge = min(16, rr * 0.2)
        k.circle(x, cy, max(0, rr - edge), "third", alpha=a)
        k.circle(x - rr * 0.08, cy - rr * 0.09, rr * 0.8, "paper", alpha=a)

        # clumps roll over the front of the ball, top to bottom
        roll = state(m, [0, 4.5, 8.5])
        for start, side, size in [(0, -0.45, 0.14), (1.3, 0.3, 0.11), (2.5, -0.1, 0.09),
                                  (3.7, 0.52, 0.13), (5.0, -0.55, 0.08)]:
            phi = start + roll
            front = math.cos(phi)
            if front > 0:
                px = x + rr * side
                py = cy + rr * 0.7 * math.sin(phi)
                pts = [(px + rr * size * math.cos(i * math.pi / 8),
                        py + rr * size * front * math.sin(i * math.pi / 8)) for i in range(16)]
                k.poly(pts, "third", alpha=a * clamp(front * 3))