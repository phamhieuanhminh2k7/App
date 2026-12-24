import math
def draw(k, s, t, c):
    s = max(0.0, min(1.0, s))

    # jar glass
    k.rect(0, 150, 600, 620, "ink", round=110)
    k.rect(0, 150, 556, 576, "paper", round=90)

    # honey: the level rises a little once the drop lands
    land = max(0.0, min(1.0, (s - 0.6) / 0.4))
    top = 70 - 50 * land
    bottom = 420
    k.rect(0, (top + bottom) / 2, 520, bottom - top, "accent", round=70)
    k.rect(0, top + 40, 520, 80, "accent")

    # wavy surface
    pts = [(-260, top + 30)]
    for i in range(27):
        x = -260 + i * 20
        pts.append((x, top + 7 * math.sin(i * 0.6 + t * 2)))
    pts.append((260, top + 30))
    k.poly(pts, "accent")

    # glass shine
    k.rect(-225, 190, 26, 330, "paper", alpha=0.6, round=13)
    k.circle(-225, -20, 13, "paper", 0.6)

    # jar mouth
    k.rect(0, -170, 470, 56, "ink", round=28)
    k.rect(0, -170, 420, 16, "second", round=8)

    # ripples after landing
    if land > 0:
        for j in range(3):
            p = max(0.0, min(1.0, land * 1.6 - j * 0.3))
            if 0 < p < 1:
                k.ring(0, top, 40 + 200 * p, 8 + 26 * p, 10 * (1 - p) + 2, "paper")

    # falling drop
    if s < 0.6:
        f = s / 0.6
        y = -255 + (70 + 255) * f * f
        r = 30
        k.poly([(-r * 0.9, y - r * 0.4), (0, y - r * 2.4), (r * 0.9, y - r * 0.4)], "accent")
        k.circle(0, y, r, "accent", 1)
        k.circle(-10, y - 6, 7, "paper", 0.9)

    # small bee
    bx = 90 * land
    by = -350 + 8 * math.sin(t * 5) - 40 * land
    flap = 12 * math.sin(t * 30)
    k.circle(bx - 20, by - 55 - flap, 36, "third", 0.8)
    k.circle(bx + 30, by - 50 + flap, 30, "third", 0.8)
    k.circle(bx, by, 52, "ink", 1)
    k.circle(bx, by, 44, "accent", 1)
    k.rect(bx - 8, by, 17, 90, "ink", round=8)
    k.rect(bx + 22, by, 15, 72, "ink", round=7)
    k.circle(bx - 58, by - 4, 30, "ink", 1)
    k.circle(bx - 68, by - 12, 7, "paper", 1)
    k.poly([(bx + 48, by - 12), (bx + 80, by), (bx + 48, by + 12)], "ink")
