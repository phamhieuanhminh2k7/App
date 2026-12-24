import math
def draw(k, s, t, c):
    # A songbird that was chirping falls asleep: the chirps fade and its eye shuts.
    k.rect(0, 0, 1000, 1000, "paper")

    # branch and leaves
    k.line(-500, 270, 420, 230, 46, "ink")
    k.line(230, 238, 340, 130, 22, "ink")
    k.poly([(340, 130), (370, 55), (450, 50), (420, 120)], "third")
    k.poly([(-360, 270), (-420, 350), (-500, 370), (-450, 290)], "third")

    breathe = math.sin(t * 2) * 6 * s
    puff = 20 * s

    # tail
    k.poly([(-150, 90), (-370, 190), (-340, 250), (-100, 170)], "ink")

    # feet
    k.line(-40, 200, -50, 260, 16, "ink")
    k.line(60, 200, 60, 256, 16, "ink")

    # body
    k.circle(0, 60, 180 + puff + breathe, "accent")

    # head droops as it falls asleep
    hx = 80 - 15 * s
    hy = -110 + 55 * s + breathe
    k.circle(hx, hy, 125, "accent")

    # wing
    k.poly([(-140, 30), (20, 20), (90, 100), (-20, 170), (-170, 130)], "second")

    # beak opens and closes while singing, then stays shut
    gap = (1 - s) * (22 + 18 * math.sin(t * 9))
    bx = hx + 110
    k.poly([(bx, hy - 30), (bx + 110, hy - gap), (bx, hy + 5)], "ink")
    k.poly([(bx, hy + 5), (bx + 95, hy + 8 + gap), (bx - 5, hy + 40)], "ink")

    # eye: open, then a closed curve
    ex, ey = hx + 45, hy - 30
    if s < 0.6:
        k.circle(ex, ey, 24 * (1 - s), "ink")
    else:
        k.line(ex - 30, ey - 4, ex, ey + 12, 12, "ink")
        k.line(ex, ey + 12, ex + 30, ey - 4, 12, "ink")

    # music notes drift away and shrink to nothing
    size = 1 - s
    if size > 0.02:
        for i, (nx, ny) in enumerate([(280, -250), (370, -130), (180, -370)]):
            y = ny + math.sin(t * 3 + i * 2) * 18 - 60 * s
            k.circle(nx, y, 36 * size, "ink")
            k.line(nx + 30 * size, y, nx + 30 * size, y - 110 * size, 14 * size, "ink")
            k.line(nx + 30 * size, y - 110 * size, nx + 75 * size, y - 80 * size, 18 * size, "ink")
