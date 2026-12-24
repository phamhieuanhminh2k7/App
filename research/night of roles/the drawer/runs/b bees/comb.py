def draw(k, s, t, c):
    R = 105
    p = clamp(s)

    def hexpts(x, y, r):
        return [(x + r * math.cos(math.radians(60 * i - 90)), y + r * math.sin(math.radians(60 * i - 90))) for i in range(6)]

    cells = []
    for q in range(-2, 3):
        for r in range(-2, 3):
            if abs(q + r) <= 2:
                ring = max(abs(q), abs(r), abs(q + r))
                cells.append((math.sqrt(3) * R * (q + r / 2), 1.5 * R * r, ring))

    for x, y, ring in cells:
        pts = hexpts(x, y, R - 4)
        for i in range(6):
            a, b = pts[i], pts[(i + 1) % 6]
            k.line(a[0], a[1], b[0], b[1], 20, "third")

    for x, y, ring in cells:
        q = 1 if ring == 0 else soft(clamp(p * 2.4 - (ring - 1) * 1.1 - 0.1))
        if q > 0:
            k.poly(hexpts(x, y, (R - 13) * q), "accent")
            k.line(x - 45 * q, y - 30 * q, x - 45 * q, y + 5 * q, 16 * q, "paper", alpha=0.6 * q)

    y = math.sin(t * 2.5) * 4
    k.circle(-20, y - 40, 27, "paper")
    k.circle(12, y - 38, 22, "paper")
    k.rect(-5, y, 112, 80, "ink", round=40)
    k.rect(-5, y, 92, 60, "accent", round=30)
    k.rect(-22, y, 15, 60, "ink")
    k.rect(6, y, 15, 60, "ink")
    k.circle(48, y - 3, 27, "ink")
    k.circle(56, y - 10, 7, "paper")