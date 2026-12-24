import math
def draw(k, s, t, c):
    def oval(x, y, rx, ry, a, colour, alpha=1):
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for i in range(24):
            u = i * math.tau / 24
            px, py = rx * math.cos(u), ry * math.sin(u)
            pts.append((x + px * ca - py * sa, y + px * sa + py * ca))
        k.poly(pts, colour, alpha)

    def bee(x, y, a, size, flap):
        ca, sa = math.cos(a), math.sin(a)
        def at(px, py):
            return (x + (px * ca - py * sa) * size, y + (px * sa + py * ca) * size)
        for side in (-1, 1):
            wx, wy = at(-4, side * (34 + 5 * flap))
            oval(wx, wy, 22 * size, 30 * size, a - side * 0.4, "third", 0.75)
        oval(x, y, 48 * size, 31 * size, a, "ink")
        oval(x, y, 42 * size, 25 * size, a, "accent")
        for px in (-17, 7):
            k.line(*at(px, -23), *at(px, 23), 10 * size, "ink")
        k.circle(*at(43, 0), 19 * size, "ink")

    R = 275
    k.circle(0, 0, R + 18, "ink", 1)
    k.circle(0, 0, R + 6, "paper", 1)

    for i in range(12):
        a0 = -math.pi / 2 + i * math.tau / 12
        mid = a0 + math.pi / 12
        p = min(1, max(0, s * 12 - i))
        e = p * p * (3 - 2 * p)

        if e > 0:
            r = R * e
            pts = [(0, 0)]
            for j in range(9):
                u = a0 + j * math.tau / 96
                pts.append((r * math.cos(u), r * math.sin(u)))
            k.poly(pts, "accent", 1)

        k.line(0, 0, R * math.cos(a0), R * math.sin(a0), 7, "ink")

        x, y = 395 * math.cos(mid), 395 * math.sin(mid)
        if p < 1:
            bob = 7 * math.sin(t * 4 + i)
            bee(x + bob * math.cos(mid), y + bob * math.sin(mid),
                mid + math.pi, 1 - 0.25 * e, math.sin(t * 22 + i))
        else:
            # the bee has given her share: only a small mark remains
            k.ring(x, y, 20, 20, 6, "ink")

    k.circle(0, 0, 24, "ink", 1)