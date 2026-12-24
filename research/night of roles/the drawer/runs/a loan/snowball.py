def draw(k, s, t, c):
    def rgb(name):
        v = c.get(name)
        if isinstance(v, str) and v.startswith("#") and len(v) >= 7:
            return tuple(int(v[i:i + 2], 16) for i in (1, 3, 5))
        if isinstance(v, (tuple, list)) and len(v) >= 3:
            return tuple(v[:3])
        return (128, 128, 128)

    names = ["third", "second", "accent"]
    green = max(names, key=lambda n: rgb(n)[1] - (rgb(n)[0] + rgb(n)[2]) / 2)
    rest = [n for n in names if n != green]
    water = max(rest, key=lambda n: rgb(n)[2] - rgb(n)[0])
    sunny = [n for n in rest if n != water][0]

    def top(x):
        return 70 + 0.58 * x

    snow = state(s, [1, 1, 1, 0])

    # sun
    sun = state(s, [0, 0, 0, 1])
    if sun > 0.01:
        sx, sy = 260, -290
        for i in range(8):
            a = i * math.pi / 4 + 0.05 * math.sin(t)
            k.line(sx + math.cos(a) * 125 * sun, sy + math.sin(a) * 125 * sun,
                   sx + math.cos(a) * 170 * sun, sy + math.sin(a) * 170 * sun,
                   26 * sun, sunny, alpha=sun)
        k.circle(sx, sy, 95 * sun, sunny, alpha=sun)

    # hill: green underneath, snow on top that melts
    hill = [(-500, top(-500)), (500, top(500)), (500, 500), (-500, 500)]
    k.poly(hill, green)
    if snow > 0.01:
        k.poly(hill, "paper", alpha=snow)
        k.line(-480, top(-480), 480, top(480), 22, "ink", alpha=snow)

    r = state(s, [38, 170, 400, 0])
    cx = state(s, [-381, 25, 95, 180])
    cy = state(s, [-195, -112, 90, 350])

    # track behind the ball
    grow = state(s, [0, 1, 1, 0])
    if grow > 0.01:
        end = state(s, [-400, -60, 20, 20])
        w = state(s, [10, 100, 150, 150])
        k.poly([(-430, top(-430) + 14), (end, top(end) + 14),
                (end - 30, top(end - 30) + 14 + w), (-430, top(-430) + 34)],
               water, alpha=0.55 * grow)

    # puddle at top left
    p = state(s, [0, 0, 0, 1])
    if p > 0.01:
        ang = math.atan(0.58)
        pts = []
        for i in range(32):
            a = i * math.pi / 16
            u = math.cos(a) * 115 * p * (1 + 0.02 * math.sin(2 * t))
            v = math.sin(a) * 34 * p
            pts.append((-330 + u * math.cos(ang) - v * math.sin(ang),
                        top(-330) + 24 + u * math.sin(ang) + v * math.cos(ang)))
        k.poly(pts, water, alpha=p)
        k.line(-365, top(-365) + 14, -325, top(-325) + 14, 12, "paper", alpha=p)

    # snowball
    a = state(s, [1, 1, 1, 0])
    if r > 1 and a > 0.01:
        rr = r + 2 * math.sin(2 * t)
        k.circle(cx, cy, rr, "ink", alpha=a)
        k.circle(cx, cy, rr - min(22, rr * 0.25), "paper", alpha=a)
        roll = state(s, [0, 220, 390, 390])
        for off, dist, size in [(0, 0.60, 0.17), (130, 0.45, 0.12), (245, 0.66, 0.14)]:
            q = math.radians(roll + off)
            k.ring(cx + math.cos(q) * rr * dist, cy + math.sin(q) * rr * dist,
                   rr * size, rr * size, max(6, rr * 0.06), water,
                   part=0.45, start=roll + off - 80, alpha=a)

    if c["label"]:
        k.text(c["label"], -250, 420, 60, "ink")