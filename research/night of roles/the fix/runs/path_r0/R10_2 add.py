import math
def draw(k, s, t, c):
    # ground shadow and mound
    k.poly([(-430, 400), (-340, 330), (-180, 290), (0, 280), (180, 290), (340, 330), (430, 400)], "third")

    # the stone rises from the ground as s goes 0 -> 1
    dy = (1 - s) * 90

    # outline
    k.circle(0, -130 + dy, 250, "ink")
    k.rect(0, 100 + dy, 500, 460, "ink")

    # stone face
    k.circle(0, -130 + dy, 225, "second")
    k.rect(0, 95 + dy, 450, 450, "second")

    # cross
    k.rect(0, -170 + dy, 56, 220, "ink", round=12)
    k.rect(0, -200 + dy, 170, 56, "ink", round=12)

    # engraved lines
    k.line(-130, 20 + dy, 130, 20 + dy, 28, "ink")
    k.line(-90, 90 + dy, 90, 90 + dy, 28, "ink")

    # front earth covers the base
    k.rect(0, 375, 760, 110, "ink", round=55)

    # grass tufts that sway gently
    for x in (-320, -250, 250, 320):
        sway = 10 * math.sin(2 * t + x)
        k.poly([(x - 35, 340), (x - 25 + sway, 265), (x - 5, 325),
                (x + sway, 240), (x + 10, 325), (x + 30 + sway, 270), (x + 35, 340)], "accent")

    # a little flower that blooms
    r = 14 + 16 * s
    k.line(170, 330, 170, 260, 12, "accent")
    for i in range(5):
        a = i * 2 * math.pi / 5 - math.pi / 2
        k.circle(170 + r * math.cos(a), 250 + r * math.sin(a), r * 0.75, "paper")
    k.circle(170, 250, r * 0.6, "accent")
