def draw(k, s, t, c):
    w = state(s, [420, 230, 600, 600])
    h = state(s, [420, 130, 580, 580])
    th = state(s, [22, 22, 48, 48])
    radii = [
        state(s, [0, 100, 0, 0]),
        state(s, [0, 100, 0, 170]),
        state(s, [0, 40, 0, 0]),
        state(s, [0, 40, 0, 0]),
    ]
    floor = 300

    def shape(x0, y0, x1, y1, rs):
        limit = min(x1 - x0, y1 - y0) / 2
        corners = [(x0, y0, 1, 1, 180), (x1, y0, -1, 1, 270),
                   (x1, y1, -1, -1, 0), (x0, y1, 1, -1, 90)]
        pts = []
        for (x, y, dx, dy, a), r in zip(corners, rs):
            r = max(0, min(r, limit))
            for i in range(9):
                q = math.radians(a + i * 90 / 8)
                pts.append((x + dx * r + r * math.cos(q), y + dy * r + r * math.sin(q)))
        return pts

    k.line(-460, floor, 460, floor, 22, "ink")
    pw = state(s, [0, 410, 0, 0])
    ph = state(s, [0, 60, 0, 0])
    if pw > 1:
        for grow, col in ((16, "ink"), (0, "second")):
            k.poly([((pw + grow) * math.cos(i * math.pi / 30),
                     floor + 15 + (ph + grow) * math.sin(i * math.pi / 30)) for i in range(60)], col)

    bottom = floor + state(s, [0, 20, 0, 0])
    x0, x1, y0 = -w / 2, w / 2, bottom - h
    k.poly(shape(x0, y0, x1, bottom, radii), "ink")
    k.poly(shape(x0 + th, y0 + th, x1 - th, bottom - th, [r - th for r in radii]), "paper")
    shine = 0.9 + 0.1 * math.sin(t * 2)
    k.line(x0 + w * 0.2, y0 + h * 0.3, x0 + w * 0.2, y0 + h * 0.62, w * 0.06, "second", alpha=shine)
    k.line(x0 + w * 0.2, y0 + h * 0.76, x0 + w * 0.2, y0 + h * 0.78, w * 0.06, "second", alpha=shine)

    d = clamp(s - 2)
    if d > 0:
        x, y, r = 400, 80 + 6 * math.sin(t * 2), 48 * d
        k.poly([(x, y - r * 2.3), (x + r * 0.95, y - r * 0.35), (x - r * 0.95, y - r * 0.35)], "second", alpha=d)
        k.circle(x, y, r, "second", alpha=d)