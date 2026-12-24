import math
def draw(k, s, t, c):
    # A little rooster believes its crow raises the sun
    e = s * s * (3 - 2 * s)
    k.rect(0, 0, 1000, 1000, "paper")

    # sun rises behind the hill
    sx, sy = 190, 330 - 500 * e
    for i in range(12):
        a = i * math.pi / 6 + t * 0.25
        r1 = 165
        r2 = 165 + 75 * e
        k.line(sx + r1 * math.cos(a), sy + r1 * math.sin(a),
               sx + r2 * math.cos(a), sy + r2 * math.sin(a), 18, "accent")
    k.circle(sx, sy, 140, "accent", 1)

    # hills
    k.poly([(-500, 260), (-250, 210), (0, 250), (250, 190), (500, 240), (500, 500), (-500, 500)], "third", 1)

    # fence post
    k.rect(-230, 360, 90, 280, "ink", round=12)

    # legs
    k.line(-260, 150, -260, 225, 14, "ink")
    k.line(-200, 150, -200, 225, 14, "ink")

    # tail
    puff = 1 + 0.08 * math.sin(t * 3)
    k.poly([(-300, 60), (-440 * puff, -100), (-370, -10), (-410 * puff, 40), (-350, 60), (-390, 130), (-280, 120)], "ink", 1)

    # body, chest swells with pride
    k.circle(-240, 70, 100, "second", 1)
    k.circle(-190, 40 - 10 * e, 70 + 35 * e, "second", 1)

    # head tips up
    hx, hy = -150 - 10 * e, -70 - 40 * e
    k.line(-200, 30, hx, hy, 80, "second")
    k.circle(hx, hy, 62, "second", 1)

    # comb
    for dx, dy, r in [(-35, -55, 24), (0, -68, 29), (34, -53, 22)]:
        k.circle(hx + dx, hy + dy, r, "accent", 1)

    # beak opens and tilts up
    lift = 55 * e
    k.poly([(hx + 45, hy - 28), (hx + 140, hy - 15 - lift), (hx + 55, hy + 2)], "ink", 1)
    k.poly([(hx + 50, hy + 6), (hx + 125, hy + 12 - lift * 0.2 + 25 * e), (hx + 42, hy + 32)], "ink", 1)

    # eye closed smugly
    k.line(hx - 2, hy - 12, hx + 18, hy - 22, 9, "ink")
    k.line(hx + 18, hy - 22, hx + 34, hy - 10, 9, "ink")

    # wing
    k.circle(-270, 80, 52, "ink", 1)

    # crow bursts
    if e > 0.05:
        pulse = 10 * math.sin(t * 8)
        for a in (-1.25, -0.85, -0.45):
            x0 = hx + 60 + 110 * math.cos(a)
            y0 = hy - 40 + 110 * math.sin(a)
            L = 80 * e + pulse * e
            k.line(x0, y0, x0 + L * math.cos(a), y0 + L * math.sin(a), 16, "ink")