import math
def draw(k, s, t, c):
    s = max(0.0, min(1.0, s))
    e = s * s * (3 - 2 * s)

    # jar glass
    k.rect(0, 160, 540, 600, "ink", round=110)
    k.rect(0, 160, 504, 564, "paper", round=94)

    # honey rising
    bottom = 424
    top = 130 - 190 * e
    h = bottom - top
    k.rect(0, top + h / 2, 472, h, "accent", round=70)

    # wavy surface
    for i in range(7):
        x = -186 + i * 62
        y = top + 6 * math.sin(t * 3 + i)
        k.circle(x, y + 8, 34, "accent", 1)

    # jar neck and rim
    k.rect(0, -153, 390, 50, "ink", round=18)
    k.rect(0, -153, 354, 18, "paper", round=8)

    # label with a heart
    k.rect(0, 250, 250, 170, "paper", round=30)
    k.circle(-30, 232, 36, "second", 1)
    k.circle(30, 232, 36, "second", 1)
    k.poly([(-63, 247), (63, 247), (0, 312)], "second", 1)

    # glass shine
    k.line(-220, 0, -220, 300, 18, "paper")

    # falling drops
    for i in range(3):
        p = (t * 0.7 + i / 3) % 1
        y = -250 + (top + 250) * p * p
        k.circle(0, y, 20, "accent", 1)
        k.poly([(-17, y - 9), (17, y - 9), (0, y - 48)], "accent", 1)

    # small bee carrying the drop
    bx = 8 * math.sin(t * 2)
    by = -340 + 10 * math.sin(t * 4)
    flap = 12 * math.sin(t * 25)
    k.circle(bx - 20, by - 58 - flap, 38, "third", 0.8)
    k.circle(bx + 30, by - 58 + flap, 38, "third", 0.8)
    k.rect(bx, by, 150, 96, "ink", round=48)
    k.rect(bx, by, 134, 80, "accent", round=40)
    k.rect(bx - 18, by, 22, 82, "ink")
    k.rect(bx + 24, by, 22, 78, "ink")
    k.circle(bx - 80, by - 4, 38, "ink", 1)
    k.circle(bx - 92, by - 14, 8, "paper", 1)
    k.poly([(bx + 72, by - 14), (bx + 104, by), (bx + 72, by + 14)], "ink", 1)

    # sparkles when full
    if e > 0.05:
        for x, y in [(-370, -60), (370, 40), (-390, 300), (380, -260)]:
            r = e * (34 + 8 * math.sin(t * 5 + x))
            k.poly([(x, y - r), (x + r * 0.25, y - r * 0.25), (x + r, y),
                    (x + r * 0.25, y + r * 0.25), (x, y + r),
                    (x - r * 0.25, y + r * 0.25), (x - r, y),
                    (x - r * 0.25, y - r * 0.25)], "accent", 1)
