import math
def draw(k, s, t, c):
    # ground shadow and mound
    k.poly([(-450, 420), (-360, 360), (-220, 330), (0, 320), (220, 330), (360, 360), (450, 420)], "third")
    k.rect(0, 440, 900, 50, "third", round=25)

    # stone rises slightly into place
    y = 60 * (1 - s)

    # outline
    k.circle(0, -170 + y, 254, "ink")
    k.rect(0, 100 + y, 508, 540, "ink")
    # face
    k.circle(0, -170 + y, 230, "second")
    k.rect(0, 100 + y, 460, 540, "second")

    # cross
    k.rect(0, -200 + y, 50, 210, "ink", round=12)
    k.rect(0, -235 + y, 150, 50, "ink", round=12)

    # engraved lines
    k.line(-130, 0 + y, 130, 0 + y, 30, "ink")
    k.line(-90, 80 + y, 90, 80 + y, 30, "ink")

    # base
    k.rect(0, 350, 620, 90, "ink", round=20)
    k.rect(0, 350, 580, 52, "second", round=12)

    # grass tufts
    sway = math.sin(t * 2) * 8
    for x in (-370, -310, 320, 385):
        k.line(x, 400, x - 28 + sway, 325, 18, "ink")
        k.line(x, 400, x + sway, 300, 18, "ink")
        k.line(x, 400, x + 28 + sway, 325, 18, "ink")

    # flower appears
    g = max(0.0, min(1.0, s))
    if g > 0:
        fx, fy = 270, 400 - 130 * g
        k.line(270, 400, fx, fy, 14, "ink")
        for i in range(5):
            a = i * math.tau / 5 - math.pi / 2
            k.circle(fx + math.cos(a) * 38 * g, fy + math.sin(a) * 38 * g, 30 * g, "accent")
        k.circle(fx, fy, 24 * g, "paper")
