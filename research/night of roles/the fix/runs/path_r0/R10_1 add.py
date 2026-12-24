import math
def draw(k, s, t, c):
    # ground shadow
    k.rect(0, 390, 920, 90, "third", round=45)

    # stone rises gently from the ground as s goes 0 -> 1
    d = (1 - s) * 60

    # side edge for depth
    k.circle(30, -150 + d, 260, "ink")
    k.rect(30, 105 + d, 520, 510, "ink")

    # stone face
    k.circle(0, -160 + d, 260, "ink")
    k.rect(0, 95 + d, 520, 510, "ink")
    k.circle(0, -160 + d, 235, "second")
    k.rect(0, 95 + d, 470, 510, "second")

    # cross
    k.rect(0, -190 + d, 60, 220, "ink", round=16)
    k.rect(0, -225 + d, 170, 60, "ink", round=16)

    # engraved lines
    k.line(-140, 30 + d, 140, 30 + d, 34, "ink")
    k.line(-100, 110 + d, 100, 110 + d, 34, "ink")

    # crack
    k.line(160, -250 + d, 120, -180 + d, 12, "ink")
    k.line(120, -180 + d, 155, -130 + d, 12, "ink")

    # earth mound in front
    k.rect(0, 370, 720, 110, "ink", round=55)

    # grass tufts, swaying
    for x in (-390, -300, 300, 390):
        sway = math.sin(t * 2 + x) * 10
        k.poly([(x - 45, 380), (x - 30 + sway, 290), (x - 10, 350),
                (x + sway, 260), (x + 12, 350), (x + 32 + sway, 295),
                (x + 45, 380)], "accent")