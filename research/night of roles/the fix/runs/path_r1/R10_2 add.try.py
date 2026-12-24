import math
def draw(k, s, t, c):
    # ground shadow
    k.poly([(-430, 360), (-300, 320), (0, 305), (300, 320), (430, 360), (300, 405), (0, 420), (-300, 405)], "ink", 0.18)

    # stone rises a little from the ground
    dy = (1 - s) * 60

    # outline
    k.circle(0, -150 + dy, 254, "ink")
    k.rect(0, 100 + dy, 508, 500, "ink")
    # face
    k.circle(0, -150 + dy, 230, "second")
    k.rect(0, 93 + dy, 460, 486, "second")

    # cross
    k.rect(0, -170 + dy, 60, 220, "ink", round=14)
    k.rect(0, -205 + dy, 170, 60, "ink", round=14)

    # engraved lines
    k.line(-130, 30 + dy, 130, 30 + dy, 28, "ink")
    k.line(-90, 105 + dy, 90, 105 + dy, 28, "ink")

    # base and earth mound
    k.rect(0, 335, 620, 70, "ink", round=20)
    k.rect(0, 329, 580, 40, "second", round=14)
    k.poly([(-390, 410), (-300, 370), (-150, 355), (0, 365), (170, 352), (310, 372), (390, 410)], "third")
    k.line(-390, 410, 390, 410, 18, "ink")

    # grass tufts, gently swaying
    for i, x in enumerate((-350, -290, 300, 360)):
        sway = math.sin(t * 1.8 + i) * 10
        k.poly([(x - 30, 390), (x - 24 + sway, 320), (x - 4, 370), (x + 4 + sway, 295), (x + 12, 370), (x + 30 + sway, 325), (x + 32, 390)], "accent")

    # a flower laid on the grave appears
    if s > 0:
        fx, fy = 170, 320
        k.line(fx, fy, fx + 45 * s, fy + 65 * s, 12, "ink")
        for j in range(5):
            a = j * math.tau / 5
            k.circle(fx + math.cos(a) * 30 * s, fy + math.sin(a) * 30 * s, 25 * s, "accent")
        k.circle(fx, fy, 18 * s, "paper")
