def draw(k, s, t, c):
    p = soft(clamp(s))
    spread = lerp(1.9, 1.0, ease_out(p))

    def flower(x, y, r, petal, turn):
        for i in range(6):
            a = math.radians(turn + i * 60)
            k.circle(x + math.cos(a) * r * 0.62, y + math.sin(a) * r * 0.62, r * 0.38, petal)
        k.circle(x, y, r * 0.48, petal)
        k.circle(x, y, r * 0.36, "accent" if petal != "accent" else "paper")

    colours = ["paper", "second", "third"]
    spots = []
    for j in range(-3, 4):
        odd = j % 2
        for i in range(-4, 4):
            x = i * 145 + (72 if odd else 0)
            y = j * 144
            if abs(x) > 440 or (i == 0 and j == 0):
                continue
            spots.append((x, y, 66, colours[(i + 2 * j) % 3]))
    for j in range(-3, 3):
        for i in range(-3, 4):
            x = i * 145 + (0 if j % 2 else 72)
            y = j * 144 + 72
            if abs(x) < 460:
                spots.append((x, y, 30, colours[(i + j + 1) % 3]))

    for n, (x, y, r, col) in enumerate(spots):
        delay = 0.05 + 0.5 * min(1.0, math.hypot(x, y) / 620)
        q = clamp((p - delay) / 0.4)
        if q <= 0:
            continue
        px = x * spread
        py = y * spread
        size = min(r * back(q), 498 - max(abs(px), abs(py)))
        if size > 1:
            flower(px, py, size, col, n * 23 + math.sin(t * 1.2 + n) * 4)

    zoom = ease_out(p)
    big = lerp(440, 72, zoom)
    flower(0, 0, big, "paper", -90 + math.sin(t * 0.8) * 3)

    b = lerp(1.0, 0.3, zoom)
    bx = math.sin(t * 1.7) * 8 * b
    by = -10 * b + math.sin(t * 2.6) * 10 * b

    def oval(x, y, rx, ry, colour, alpha=1):
        pts = []
        for i in range(32):
            a = i * math.pi / 16
            pts.append((bx + (x + math.cos(a) * rx) * b, by + (y + math.sin(a) * ry) * b))
        k.poly(pts, colour, alpha=alpha)

    flap = math.sin(t * 14) * 8
    # wings
    for wx, wy in ((-30, -100), (50, -95)):
        oval(wx, wy + flap, 54, 70, "ink")
        oval(wx, wy + flap, 38, 54, "paper")
    # sting
    k.poly([(bx - 135 * b, by - 28 * b), (bx - 185 * b, by), (bx - 135 * b, by + 28 * b)], "ink")
    # body
    oval(-10, 0, 140, 100, "ink")
    oval(-10, 0, 122, 82, "accent")
    for sx, h in ((-70, 68), (-5, 82)):
        k.rect(bx + sx * b, by, 30 * b, h * 2 * b, "ink", round=10 * b)
    # head
    oval(112, -10, 70, 70, "ink")
    oval(132, -26, 20, 20, "paper")
    oval(137, -26, 9, 9, "ink")
    for ex, ey in ((125, -125), (185, -100)):
        k.line(bx + 120 * b, by - 65 * b, bx + ex * b, by + ey * b, 14 * b, "ink")
        k.circle(bx + ex * b, by + ey * b, 15 * b, "ink")