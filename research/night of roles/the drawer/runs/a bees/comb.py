def draw(k, s, t, c):
    R = 100

    def hexagon(x, y, r):
        return [(x + r * math.cos(math.radians(60 * i - 90)),
                 y + r * math.sin(math.radians(60 * i - 90))) for i in range(6)]

    cells = []
    for q in range(-2, 3):
        for r in range(-2, 3):
            ring = max(abs(q), abs(r), abs(q + r))
            if ring <= 2:
                x = math.sqrt(3) * R * (q + r / 2)
                y = 1.5 * R * r
                cells.append((x, y, ring))

    # empty outlines
    for x, y, ring in cells:
        pts = hexagon(x, y, 84)
        for i in range(6):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % 6]
            k.line(x1, y1, x2, y2, 20, "third")

    # gold spreads ring by ring
    for x, y, ring in cells:
        if ring == 0:
            p = 1
        else:
            p = soft(clamp((s - (ring - 1) * 0.46) / 0.54))
        if p > 0:
            k.poly(hexagon(x, y, 95 * p), "accent", alpha=clamp(p * 4))

    # bee
    by = math.sin(t * 2.2) * 4
    flap = math.sin(t * 9) * 3

    # wings
    for side in (-1, 1):
        wx = side * 40
        wy = by - 34 + flap
        k.circle(wx, wy, 31, "ink")
        k.circle(wx, wy, 22, "paper")

    # stinger
    k.poly([(-15, by + 48), (15, by + 48), (0, by + 74)], "ink")

    # body
    def oval(cx, cy, rx, ry):
        return [(cx + rx * math.cos(math.radians(a)),
                 cy + ry * math.sin(math.radians(a))) for a in range(0, 360, 10)]

    k.poly(oval(0, by + 10, 42, 50), "ink")

    # stripes
    k.line(-28, by + 6, 28, by + 6, 14, "paper")
    k.line(-24, by + 33, 24, by + 33, 14, "paper")

    # antennae
    for side in (-1, 1):
        k.line(side * 12, by - 55, side * 27, by - 76, 8, "ink")
        k.circle(side * 27, by - 76, 8, "ink")

    # head and eyes
    k.circle(0, by - 39, 29, "ink")
    for side in (-1, 1):
        k.circle(side * 11, by - 43, 8, "paper")
        k.circle(side * 11, by - 42, 4, "ink")