def draw(k, s, t, c):
    top, bottom = -305, 380

    def half(y):
        if y <= -190:
            return 190
        return math.sqrt(max(0, 330 * 330 - (y - 80) ** 2))

    if s <= 1:
        level = lerp(bottom, top, soft(clamp(s)))
    else:
        level = lerp(top, 152, soft(clamp((s - 1) / 0.7)))

    def side(y0):
        ys = [y0 + (bottom - y0) * i / 40 for i in range(41)]
        right = [(half(y), y) for y in ys]
        left = [(-half(y), y) for y in reversed(ys)]
        return right + left

    # honey
    if bottom - level > 1:
        k.poly(side(level), "accent")
        w = half(level)
        k.line(-w + 22, level + 10, w - 22, level + 10, 20, "paper",
               alpha=0.55 * clamp((bottom - level) / 60))

    # glass outline
    pts = side(top)
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        k.line(x1, y1, x2, y2, 26, "ink")
    k.line(pts[-1][0], pts[-1][1], pts[0][0], pts[0][1], 26, "ink")

    # open rim
    k.ring(0, -320, 208, 34, 24, "ink")

    # shine
    k.line(-255, -20, -275, 80, 30, "paper", alpha=0.8)
    k.line(-275, 80, -258, 165, 30, "paper", alpha=0.8)
    k.line(-145, -260, -145, -205, 24, "paper", alpha=0.8)

    # three bees on their backs
    a = clamp((s - 1.7) / 0.3)
    if a > 0:
        for n, x in enumerate([-300, 275, 420]):
            y = 358
            wave = 5 * math.sin(t * 2 + n * 2)

            # wings spread under the body
            k.circle(x - 5, y + 30, 22, "third", alpha=a)
            k.circle(x + 30, y + 28, 19, "third", alpha=a)

            # legs up
            for j, dx in enumerate([-24, 4, 32]):
                bend = wave if j != 1 else -wave
                k.line(x + dx, y - 20, x + dx + bend, y - 72, 11, "ink", alpha=a)
                k.line(x + dx + bend, y - 72, x + dx + bend + 16, y - 80, 11, "ink", alpha=a)

            body = [(x + 50 * math.cos(math.radians(d)),
                     y + 35 * math.sin(math.radians(d))) for d in range(0, 360, 15)]
            k.poly(body, "accent", alpha=a)
            k.line(x - 5, y - 27, x - 5, y + 27, 15, "ink", alpha=a)
            k.line(x + 23, y - 24, x + 23, y + 24, 15, "ink", alpha=a)
            k.ring(x, y, 50, 35, 9, "ink", alpha=a)
            k.circle(x - 53, y + 6, 25, "ink", alpha=a)

            # closed eye
            k.line(x - 65, y - 2, x - 49, y + 12, 6, "paper", alpha=a)
            k.line(x - 49, y - 2, x - 65, y + 12, 6, "paper", alpha=a)