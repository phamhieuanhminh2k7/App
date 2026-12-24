import math
def draw(k, s, t, c):
    # A big notification bell that swings, then settles and dozes off.
    import math
    k.rect(0, 0, 1000, 1000, "paper")
    swing = math.sin(t * 7) * (1 - s) * 0.25
    tilt = swing + 0.22 * s
    px, py = 0, -330

    def p(x, y):
        a = math.cos(tilt)
        b = math.sin(tilt)
        return (px + x * a - y * b, py + x * b + y * a)

    k.line(-420, -380, 420, -380, 36, "ink")
    k.line(0, -380, px, py, 24, "ink")

    cx, cy = p(-swing * 220, 560)
    k.circle(cx, cy, 75, "ink")

    body = [(-70, 40), (-150, 90), (-200, 190), (-220, 380), (-310, 500),
            (310, 500), (220, 380), (200, 190), (150, 90), (70, 40), (0, 25)]
    k.poly([p(x, y) for x, y in body], "accent")
    a = p(-310, 500)
    b = p(310, 500)
    k.line(a[0], a[1], b[0], b[1], 50, "ink")

    # eyes close as it goes quiet
    for side in (-1, 1):
        ex, ey = p(side * 90, 270)
        h = 70 * (1 - s) + 12
        k.rect(ex, ey, 60, h, "ink", turn=0, round=min(30, h / 2))

    # ringing marks fade out
    if s < 1:
        w = 22 * (1 - s)
        for side in (-1, 1):
            k.line(side * 330, -60, side * 430, -110, w, "second")
            k.line(side * 350, 50, side * 465, 50, w, "second")
            k.line(side * 330, 160, side * 430, 210, w, "second")

    # Z's drift up once quiet
    for i in range(3):
        g = max(0, min(1, s * 3 - i))
        if g > 0:
            size = (35 + i * 20) * g
            x = 240 + i * 80
            y = -90 - i * 110 + math.sin(t * 2 + i) * 10
            k.line(x - size, y - size, x + size, y - size, 20 * g, "third")
            k.line(x + size, y - size, x - size, y + size, 20 * g, "third")
            k.line(x - size, y + size, x + size, y + size, 20 * g, "third")