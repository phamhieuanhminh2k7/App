import math
def draw(k, s, t, c):
    e = s * s * (3 - 2 * s)

    k.rect(0, 0, 1000, 1000, "paper")

    # moon waiting at the top
    mx, my = -30, -405
    k.circle(mx, my, 80, "third", 1)
    k.circle(mx - 30, my - 20, 17, "paper", 0.6)
    k.circle(mx + 28, my + 12, 24, "paper", 0.6)

    # stars
    for i, (x, y) in enumerate([(-380, -360), (-270, -230), (260, -380), (390, -220), (-420, -60), (410, 40)]):
        r = 14 + 6 * math.sin(t * 3 + i * 1.7)
        k.line(x - r, y, x + r, y, 6, "ink")
        k.line(x, y - r, x, y + r, 6, "ink")

    # head in profile, facing right
    k.poly([(-200, 250), (60, 250), (80, 500), (-230, 500)], "accent", 1)
    k.circle(-40, 110, 270, "accent", 1)
    k.poly([(200, 40), (310, 180), (215, 200)], "accent", 1)
    k.poly([(100, 200), (222, 190), (205, 325), (60, 360)], "accent", 1)

    # closed eye and smile: imagining
    k.line(130, 75, 160, 92, 12, "ink")
    k.line(160, 92, 192, 78, 12, "ink")
    k.line(130, 265, 170, 275, 12, "ink")
    k.line(170, 275, 205, 258, 12, "ink")

    # the mind's space
    k.circle(-70, 80, 180, "paper", 1)

    # folded stack: it doubles and shoots out of the head
    bottom = 210
    height = 55 + 490 * e * e + 30 * e
    top = bottom - height
    sway = math.sin(t * 2) * 8 * e

    n = 2 ** (1 + int(min(s, 0.999) * 4))
    h = height / n
    for i in range(n):
        f = (i + 0.5) / n
        x = -70 + 40 * f * e + sway * f * f
        y = bottom - (i + 0.5) * h
        w = 210 - 110 * f * e
        k.rect(x, y, w + 14, h + 2, "ink")
        k.rect(x, y, w, h * 0.62, "second" if i % 2 == 0 else "paper")

    # flag on the tip
    tx = -70 + 40 * e + sway
    k.line(tx, top, tx, top - 60, 8, "ink")
    wave = math.sin(t * 6) * 8
    k.poly([(tx, top - 60), (tx + 65, top - 45 + wave), (tx, top - 26)], "third" if s < 0.5 else "accent", 1)