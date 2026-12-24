import math
def draw(k, s, t, c):
    e = s * s * (3 - 2 * s)
    k.rect(0, 0, 1000, 1000, "paper")

    # sun rising behind the hill
    sx, sy = 220, 330 - 520 * e
    for i in range(12):
        a = i * math.pi / 6 + t * 0.15
        r1, r2 = 190, 190 + 85 * e
        k.line(sx + r1 * math.cos(a), sy + r1 * math.sin(a),
               sx + r2 * math.cos(a), sy + r2 * math.sin(a), 22, "accent")
    k.circle(sx, sy, 160, "accent", 1)

    # ground
    k.poly([(-500, 300), (-250, 240), (60, 290), (300, 235), (500, 280), (500, 500), (-500, 500)], "third", 1)

    # fence post
    k.rect(-160, 360, 110, 280, "ink", round=16)
    k.rect(-160, 222, 190, 36, "ink", round=12)

    puff = 1 + 0.18 * e
    bob = 4 * math.sin(t * 3)
    bx, by = -160, 60 + bob

    # tail
    for i, col in enumerate(["ink", "second", "ink"]):
        ex = -430 + i * 25
        ey = -130 + i * 80 - 40 * e
        k.poly([(bx - 70, by - 20), (ex, ey), (ex + 30, ey + 75), (bx - 60, by + 60)], col, 1)

    # legs
    for dx in (-35, 40):
        k.line(bx + dx, by + 80, bx + dx, 205, 16, "accent")
        k.line(bx + dx - 25, 205, bx + dx + 35, 205, 14, "accent")

    # body and chest
    k.circle(bx, by, 125, "second", 1)
    k.circle(bx + 55, by - 15, 100 * puff, "second", 1)

    # neck and head lift proudly
    hx, hy = bx + 110 - 25 * e, by - 160 - 45 * e
    k.poly([(bx - 10, by - 70), (hx - 55, hy), (hx + 55, hy + 10), (bx + 140, by - 30)], "second", 1)
    for dx, dy, r in [(-35, -65, 30), (5, -82, 36), (45, -65, 28)]:
        k.circle(hx + dx, hy + dy, r, "accent", 1)
    k.circle(hx, hy, 72, "second", 1)

    # beak opens to crow, then tilts up
    lift = 55 * e
    gap = 18 + 22 * e * abs(math.sin(t * 6))
    k.poly([(hx + 55, hy - 30), (hx + 155, hy - 10 - lift - gap), (hx + 68, hy + 5)], "accent", 1)
    k.poly([(hx + 62, hy + 8), (hx + 135, hy + 15 - lift * 0.4 + gap), (hx + 48, hy + 40)], "accent", 1)
    k.circle(hx + 40, hy + 68, 24, "accent", 1)

    # smug closed eye
    k.line(hx - 5, hy - 15, hx + 18, hy - 27, 10, "ink")
    k.line(hx + 18, hy - 27, hx + 42, hy - 15, 10, "ink")

    # wing
    k.poly([(bx - 80, by - 15), (bx + 70, by - 5), (bx + 20, by + 65), (bx - 55, by + 55)], "ink", 1)