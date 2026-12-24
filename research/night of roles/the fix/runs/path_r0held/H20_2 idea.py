import math
def draw(k, s, t, c):
    # A big bell that swings and rings, then settles while a bird falls asleep on top.
    k.rect(0, 0, 1000, 1000, "paper")
    swing = math.sin(t * 9) * 0.28 * (1 - s)
    px, py = 0, -300

    def p(x, y):
        ca, sa = math.cos(swing), math.sin(swing)
        return (px + x * ca - y * sa, py + x * sa + y * ca)

    # beam
    k.rect(0, -340, 760, 50, "ink", round=20)
    # clapper
    cx, cy = p(math.sin(t * 9 + 1.3) * 90 * (1 - s), 610)
    ax, ay = p(0, 300)
    k.line(ax, ay, cx, cy, 24, "ink")
    k.circle(cx, cy, 55, "ink")
    # bell
    body = [(-70, 60), (70, 60), (150, 110), (185, 220), (205, 390), (245, 480), (320, 550),
            (-320, 550), (-245, 480), (-205, 390), (-185, 220), (-150, 110)]
    k.poly([p(x, y) for x, y in body], "accent")
    lx, ly = p(-340, 550)
    rx, ry = p(340, 550)
    k.line(lx, ly, rx, ry, 45, "accent")
    hx, hy = p(0, 30)
    k.line(px, py, hx, hy, 40, "ink")
    k.circle(hx, hy, 35, "ink")

    # sound marks that fade away by shrinking
    loud = 1 - s
    if loud > 0.03:
        for side in (-1, 1):
            for i in range(3):
                y = 30 + i * 100
                x = side * 340
                k.line(x, y + (i - 1) * 20, x + side * 120 * loud, y + (i - 1) * 55, 26 * loud, "second")

    # bird sitting on the beam
    bx, by = 230, -425 + 8 * math.sin(t * 2) * s
    by -= 25 * abs(math.sin(t * 9)) * (1 - s)
    k.circle(bx, by, 65, "third")
    k.circle(bx + 45, by - 40, 42, "third")
    k.poly([(bx + 80, by - 52), (bx + 125, by - 35), (bx + 80, by - 22)], "accent")
    k.poly([(bx - 45, by - 20), (bx - 130, by - 50), (bx - 50, by + 30)], "third")
    if s < 0.5:
        k.circle(bx + 55, by - 48, 11, "ink")
    else:
        k.line(bx + 40, by - 47, bx + 72, by - 47, 8, "ink")

    # sleepy z letters
    if s > 0.05:
        for i in range(3):
            zx = 320 + i * 60
            zy = -440 - i * 20 + 6 * math.sin(t * 2 + i)
            w = (16 + i * 7) * s
            k.line(zx - w, zy - w, zx + w, zy - w, 10 * s, "ink")
            k.line(zx + w, zy - w, zx - w, zy + w, 10 * s, "ink")
            k.line(zx - w, zy + w, zx + w, zy + w, 10 * s, "ink")