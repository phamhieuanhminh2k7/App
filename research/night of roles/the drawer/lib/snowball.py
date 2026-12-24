def draw(k, s, t, c):
    melt = soft(clamp(s - 2))

    def surf(x):
        return 100 + 0.6 * x

    hill = [(-500, surf(-500)), (500, surf(500)), (500, 500), (-500, 500)]
    k.poly(hill, "second")
    k.poly(hill, "paper", alpha=1 - melt)

    sun = melt
    if sun > 0:
        y = lerp(-240, -310, sun) + math.sin(t) * 4
        k.circle(230, y, 105 * sun, "accent", alpha=sun)
        for i in range(8):
            a = i * math.pi / 4
            k.line(230 + 135 * sun * math.cos(a), y + 135 * sun * math.sin(a),
                   230 + 170 * sun * math.cos(a), y + 170 * sun * math.sin(a),
                   22, "accent", alpha=sun)

    m = min(s, 2)
    x = state(m, [-418, -10, 160])
    y = state(m, [-196, -80, 150])
    r = state(m, [48, 167, 335])

    end = state(m, [-430, -90, 250])
    wide = state(m, [22, 90, 120])
    off = wide * 0.58
    if end > -429:
        k.line(-430, surf(-430) + off, end, surf(end) + off, wide, "third",
               alpha=clamp(s * 3) * (1 - melt))

    if melt > 0:
        px = -350
        pts = []
        for i in range(24):
            a = i * math.pi / 12
            u = 105 * melt * math.cos(a)
            v = 32 * melt * math.sin(a)
            pts.append((px + u * 0.857 - v * 0.514, surf(px) + 30 + u * 0.514 + v * 0.857))
        k.poly(pts, "third", alpha=melt)
        k.line(px - 35, surf(px) + 12, px + 5, surf(px) + 36, 20, "paper", alpha=melt)

    if melt < 1:
        rr = r * (1 - melt)
        cy = y + (r - rr) * 0.8
        a = 1 - clamp((melt - 0.6) / 0.4)
        k.circle(x, cy, rr, "ink", alpha=a)
        k.circle(x, cy, rr * 0.91, "paper", alpha=a)
        roll = state(m, [0, 4.2, 6.8])
        for da, d, size in [(0, 0.55, 0.13), (2.2, 0.45, 0.09), (4.1, 0.6, 0.11)]:
            k.circle(x + rr * d * math.cos(roll + da), cy + rr * d * math.sin(roll + da),
                     rr * size, "third", alpha=a)