def draw(k, s, t, c):
    def sin(a):
        a = (a + 3.14159265) % 6.2831853 - 3.14159265
        y = 1.27323954 * a - 0.405284735 * a * abs(a)
        return 0.225 * (y * abs(y) - y) + y

    # sky disc
    k.circle(0, 0, 470, "paper")
    k.circle(260, -270, 110, "third")
    k.circle(310, -305, 95, "paper")
    # wire: trembling while chirping, then still
    amp = (1 - s) * 14
    wy = 180
    pts = []
    for i in range(21):
        x = -500 + i * 50
        y = wy + 40 * (1 - (x / 500) ** 2) + amp * sin(t * 18 + i * 0.9) * (1 - (x / 500) ** 2)
        pts.append((x, y))
    for i in range(20):
        k.line(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], 14, "ink")
    bob = (1 - s) * abs(sin(t * 7)) * 35 - s * 6 * sin(t * 1.6)
    by = 50 - bob + s * 20
    # legs
    k.line(-45, by + 110, -45, 218, 16, "ink")
    k.line(45, by + 110, 45, 218, 16, "ink")
    # tail
    k.poly([(-110, by + 20), (-270, by + 90), (-240, by + 130), (-80, by + 90)], "second")
    # body
    k.circle(0, by, 150 + s * 15, "accent")
    k.circle(20, by + 45, 85, "paper")
    # wing
    flap = (1 - s) * sin(t * 14) * 40
    k.poly([(-120, by - 20), (10, by + 10), (-90, by + 90 - flap)], "second")
    # eye: open, then closed
    if s < 0.5:
        r = 24 * (1 - s * 1.6)
        k.circle(65, by - 50, max(r, 5), "ink")
    else:
        k.line(38, by - 50, 65, by - 38, 10, "ink")
        k.line(65, by - 38, 92, by - 50, 10, "ink")
    # beak: chirping, then shut
    gap = (1 - s) * (12 + 26 * abs(sin(t * 9)))
    k.poly([(125, by - 35), (240, by - 10 - gap), (140, by - 5)], "third")
    k.poly([(125, by), (225, by + 5 + gap), (135, by - 10)], "third")
    # chirp marks fade out
    a = 1 - s
    if a > 0.01:
        for i in range(3):
            p = (t * 1.3 + i / 3) % 1
            x = 270 + p * 140
            y = by - 60 - (i - 1) * 90 * p
            k.circle(x, y, 22 * (1 - p) + 8, "ink", a)
    # little z's appear
    if s > 0.05:
        for i in range(3):
            p = (t * 0.35 + i / 3) % 1
            x = 110 + p * 140
            y = by - 180 - p * 190
            w = (25 + 35 * p) * s
            k.line(x - w, y - w, x + w, y - w, 12, "ink")
            k.line(x + w, y - w, x - w, y + w, 12, "ink")
            k.line(x - w, y + w, x + w, y + w, 12, "ink")