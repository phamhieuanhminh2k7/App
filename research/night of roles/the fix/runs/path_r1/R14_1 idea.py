import math
def draw(k, s, t, c):
    # background
    k.rect(0, 0, 1000, 1000, "paper")
    # jar body
    k.rect(0, 110, 540, 640, "ink", round=110)
    k.rect(0, 110, 500, 600, "paper", round=92)
    # honey already there, rising a tiny bit with the one new drop
    land = max(0.0, min(1.0, (s - 0.6) / 0.4))
    top = 150 - 40 * land
    k.rect(0, (top + 390) / 2, 460, 390 - top, "accent", round=60)
    # wavy surface
    pts = []
    for i in range(24):
        x = -230 + 20 * i
        pts.append((x, top + 9 * math.sin(i * 0.6 + t * 2)))
    pts += [(230, top + 60), (-230, top + 60)]
    k.poly(pts, "accent")
    # neck and rim
    k.rect(0, -230, 400, 60, "ink", round=20)
    k.rect(0, -230, 360, 26, "second", round=12)
    # label: one small gold drop mark
    k.circle(0, 280, 45, "paper")
    k.poly([(-32, 262), (0, 205), (32, 262)], "paper")
    # the one drop falling from above
    fall = min(1.0, s / 0.6)
    y = -370 + (top + 370) * fall * fall
    if s < 0.6:
        k.circle(0, y, 34, "accent")
        k.poly([(-30, y - 15), (0, y - 80), (30, y - 15)], "accent")
    # ripples after landing
    if 0 < land:
        k.ring(0, top, 40 + 150 * land, 8 + 20 * land, 10 * (1 - land) + 3, "ink")
    # the little bee hovering above
    bx = 150 + 25 * math.sin(t * 1.7)
    by = -370 + 15 * math.sin(t * 3)
    flap = 14 * math.sin(t * 25)
    k.circle(bx - 18, by - 50 - flap, 34, "third", 0.8)
    k.circle(bx + 28, by - 48 + flap, 30, "third", 0.8)
    k.circle(bx, by, 48, "accent")
    k.rect(bx - 6, by, 18, 90, "ink", round=8)
    k.rect(bx + 24, by, 16, 72, "ink", round=8)
    k.circle(bx - 52, by - 4, 30, "ink")
    k.circle(bx - 62, by - 12, 7, "paper")