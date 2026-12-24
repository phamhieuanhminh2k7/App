def draw(k, s, t, c):
    def ell(x, y, rx, ry, col, a=0, ox=0, oy=0, al=1):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        pts = []
        for i in range(24):
            q = i * math.pi / 12
            px, py = ox + rx * math.cos(q), oy + ry * math.sin(q)
            pts.append((x + px * ca - py * sa, y + px * sa + py * ca))
        k.poly(pts, col, alpha=al)
    def bee(x, y, u, a, al):
        if u < 2 or al <= 0:
            return
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        def P(px, py):
            return (x + (px * ca - py * sa) * u, y + (px * sa + py * ca) * u)
        for lx in (-0.5, 0, 0.5):
            p, q = P(lx, 0.4), P(lx + 0.15, 1.1)
            k.line(p[0], p[1], q[0], q[1], u * 0.14, "paper", alpha=al)
        flap = math.sin(t * 6) * 0.05
        ell(x, y, 0.38 * u, 0.6 * u, "paper", a, -0.3 * u, -(0.8 + flap) * u, al)
        ell(x, y, 1.08 * u, 0.73 * u, "ink", a, al=al)
        ell(x, y, u, 0.65 * u, "accent", a, al=al)
        for sx in (-0.45, 0.1):
            k.poly([P(sx, -0.57), P(sx + 0.25, -0.62), P(sx + 0.25, 0.62), P(sx, 0.57)], "ink", alpha=al)
        h = P(1.0, -0.05)
        k.circle(h[0], h[1], 0.42 * u, "ink", alpha=al)
        e = P(1.12, -0.15)
        k.circle(e[0], e[1], 0.11 * u, "paper", alpha=al)

    g = soft(clamp(s))
    f = soft(clamp(s - 1))
    d = soft(clamp(s - 2))

    k.line(-80, 90, 450, 30, 48, "third")
    k.circle(440, 31, 36, "third")
    ell(-240, 60, 200, 38, "paper")

    h = 1 - g
    if h > 0.01:
        pts = [(-240 + 185 * math.cos(math.pi + i * math.pi / 20) * (0.4 + 0.6 * h),
                65 + 190 * h * math.sin(math.pi + i * math.pi / 20)) for i in range(21)]
        k.poly(pts, "accent")
        ell(-300, 65 - 120 * h, 45 * h, 18 * h, "paper", -25)

    big_x = lerp(-280, -230, f)
    big_y = lerp(lerp(-70, -180, f), 5, d)
    if d > 0:
        bee(lerp(-230, -260, d), big_y, 95, 180 * d, 1)

    k.poly([(-440, 60)] + [(-240 - 200 * math.cos(i * math.pi / 20), 60 + 150 * math.sin(i * math.pi / 20)) for i in range(21)] + [(-40, 60)], "third")
    k.line(-435, 62, -45, 62, 20, "paper")

    if h > 0.01:
        k.line(-410, 65, -410, 65 + 110 * h, 34 * h, "accent")
        k.circle(-410, 75 + 110 * h + 4 * math.sin(t * 2), 34 * h, "accent")

    if f > 0:
        dy = lerp(big_y if s < 2 else -180, 45, soft(clamp(f * 1.5 - 0.5)))
        ell(-95, dy, 28 * f, 30 * f, "accent")
        k.poly([(-95 - 22 * f, dy - 14 * f), (-95, dy - 58 * f), (-95 + 22 * f, dy - 14 * f)], "accent")
        k.circle(-103, dy - 6, 7 * f, "paper")

    if s < 2:
        for i in range(12):
            col, row = i % 6, i // 6
            tx, ty = -350 + 140 * col, -180 + 110 * row
            x, y = lerp(-240, tx, g), lerp(0, ty, g) + math.sin(t * 2 + i) * 5 * g
            u = 42 * g
            al = clamp(g * 3)
            if i == 6:
                x, y, u = lerp(x, -230, f), lerp(y, -180, f), lerp(u, 95, f)
            else:
                x, y = lerp(x, tx * 1.2, f), lerp(y, -420, f)
                al *= 1 - f
            bee(x, y, u, 0, al)
    elif d <= 0:
        bee(-230, -180 + math.sin(t * 2) * 6, 95, 0, 1)