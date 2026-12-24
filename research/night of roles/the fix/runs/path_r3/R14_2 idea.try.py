import math
def draw(k, s, t, c):
    # table
    k.rect(0, 440, 900, 24, "ink", round=12)
    # jar glass
    k.rect(0, 140, 560, 576, "ink", round=110)
    k.rect(0, 140, 524, 540, "paper", round=94)
    # honey rises as s goes from 0 to 1
    top = 250 - 330 * s
    bottom = 392
    k.rect(0, (top + bottom) / 2, 488, bottom - top, "accent", round=70)
    # wavy surface
    pts = []
    for i in range(25):
        x = -244 + i * 488 / 24
        pts.append((x, top + 10 * math.sin(x / 45 + t * 2)))
    pts += [(244, top + 60), (-244, top + 60)]
    k.poly(pts, "accent")
    # glass shine
    k.rect(-205, 120, 28, 340, "paper", alpha=0.6, round=14)
    # neck and rim
    k.rect(0, -166, 380, 60, "ink", round=16)
    k.rect(0, -166, 344, 28, "paper", round=10)
    # one falling drop
    p = (t * 0.8) % 1
    bx = 20 * math.sin(t * 1.7)
    by = -340 + 12 * math.sin(t * 4)
    start = by + 85
    y = start + (top - start) * p * p
    k.circle(bx, y, 20, "accent")
    k.poly([(bx - 18, y - 8), (bx, y - 46), (bx + 18, y - 8)], "accent")
    # ripple where drops land
    if p < 0.35:
        k.ring(0, top, 30 + 250 * p, 8 + 30 * p, 6, "paper")
    # the one bee
    flap = 18 * math.sin(t * 30)
    k.circle(bx - 15, by - 70 - flap, 46, "second", 0.6)
    k.circle(bx + 45, by - 66 + flap * 0.5, 38, "second", 0.6)
    k.poly([(bx - 80, by - 18), (bx - 126, by), (bx - 80, by + 18)], "ink")
    k.rect(bx, by, 180, 112, "accent", round=56)
    k.rect(bx - 40, by, 24, 108, "ink", round=8)
    k.rect(bx + 8, by, 24, 112, "ink", round=8)
    k.circle(bx + 92, by - 8, 48, "ink")
    k.circle(bx + 106, by - 20, 11, "paper")
    k.line(bx + 100, by - 50, bx + 125, by - 100, 8, "ink")
    k.circle(bx + 125, by - 100, 11, "ink")