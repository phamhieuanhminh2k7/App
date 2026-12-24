import math
def draw(k, s, t, c):
    # ground shadow
    k.poly([(-420, 360), (-300, 320), (0, 305), (300, 320), (420, 360), (300, 400), (0, 415), (-300, 400)], "ink", 0.15)

    # stone rises from the ground
    e = s * s * (3 - 2 * s)
    dy = (1 - e) * 120

    # outline
    k.circle(0, -150 + dy, 256, "ink")
    k.rect(0, 100 + dy, 512, 500, "ink")
    # stone face
    k.circle(0, -150 + dy, 232, "second")
    k.rect(0, 95 + dy, 464, 490, "second")

    # cross
    k.rect(0, -190 + dy, 54, 210, "ink", round=12)
    k.rect(0, -225 + dy, 160, 54, "ink", round=12)

    # engraved lines
    k.rect(0, 0 + dy, 290, 32, "ink", round=16)
    k.rect(0, 75 + dy, 210, 32, "ink", round=16)

    # earth mound covers the base
    k.poly([(-400, 370), (-330, 300), (-200, 265), (0, 250), (200, 265), (330, 300), (400, 370), (300, 450), (-300, 450)], "third")
    k.line(-400, 370, 400, 370, 18, "ink")

    # grass tufts
    for x in (-340, -280, 270, 340):
        sway = 8 * math.sin(t * 2 + x)
        for d in (-30, 0, 30):
            k.line(x, 370, x + d + sway, 310 + abs(d) * 0.5, 16, "accent")

    # flower
    fx, fy = 170, 300
    k.line(fx, 390, fx, fy, 14, "ink")
    r = 16 + 14 * e
    for i in range(5):
        a = i * 2 * math.pi / 5 - math.pi / 2
        k.circle(fx + r * math.cos(a), fy + r * math.sin(a), r * 0.8, "accent")
    k.circle(fx, fy, r * 0.6, "paper")
