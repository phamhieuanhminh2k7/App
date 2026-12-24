import math
def draw(k, s, t, c):
    s = max(0.0, min(1.0, s))

    def ease(v):
        v = max(0.0, min(1.0, v))
        return v * v * (3 - 2 * v)

    # night window with moon
    k.rect(-250, -250, 360, 320, "ink", round=40)
    mx = -340 + 150 * s
    my = -270 - 50 * math.sin(math.pi * s)
    k.circle(mx, my, 55, "paper")
    k.circle(mx + 26, my - 16, 48, "ink")
    for i, (x, y) in enumerate([(-380, -350), (-130, -360), (-110, -200), (-370, -160), (-230, -140)]):
        k.circle(x, y, 7 + 3 * math.sin(t * 2 + i * 1.7), "paper")

    # floor
    k.line(-480, 390, 480, 390, 16, "ink")

    # bed and sleeper
    breath = 8 * math.sin(t * 1.8)
    k.rect(-450, 240, 36, 300, "ink", round=16)
    k.rect(-250, 320, 400, 70, "ink", round=20)
    k.rect(-355, 250, 130, 70, "second", round=30)
    k.circle(-340, 205, 58, "third")
    k.line(-370, 205, -348, 213, 8, "ink")
    k.line(-348, 213, -326, 205, 8, "ink")
    k.rect(-180, 260 - breath / 2, 270, 100 + breath, "accent", round=45)

    # Zzz
    for i in range(3):
        p = (t * 0.35 + i / 3) % 1
        x = -290 + 130 * p
        y = 130 - 180 * p
        r = 14 + 20 * p
        w = 7 + 4 * p
        k.line(x - r, y - r, x + r, y - r, w, "second")
        k.line(x + r, y - r, x - r, y + r, w, "second")
        k.line(x - r, y + r, x + r, y + r, w, "second")

    # tower of finished blocks
    colours = ["accent", "second", "third", "accent", "second", "third"]
    top = 390
    for i in range(6):
        a = ease(s * 6 - i + 1) if i > 0 else 1.0
        if a > 0:
            y = 345 - i * 95
            drop = (1 - a) * 90
            k.rect(370, y - drop, 150, 87, colours[i], alpha=min(1.0, a * 3), round=14)
            top = y - drop

    # robot on a lift, rising with the tower
    ry = 220 - 440 * ease(s)
    bob = 6 * math.sin(t * 5)
    k.line(130, ry + 90, 130, 370, 22, "ink")
    k.rect(130, 370, 150, 36, "ink", round=16)
    k.rect(130, ry + 40 + bob, 140, 120, "second", round=30)
    k.rect(130, ry - 70 + bob, 130, 90, "ink", round=30)
    k.circle(105, ry - 70 + bob, 14, "paper")
    k.circle(155, ry - 70 + bob, 14, "paper")
    k.line(130, ry - 115 + bob, 130, ry - 145 + bob, 8, "ink")
    k.circle(130, ry - 155 + bob, 16, "accent")
    reach = 20 * math.sin(t * 5)
    k.line(180, ry + 30 + bob, 285 + reach, ry + 10, 24, "ink")
    k.circle(285 + reach, ry + 10, 24, "third")