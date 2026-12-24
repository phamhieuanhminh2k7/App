import math
def draw(k, s, t, c):
    # ground shadow and mound
    k.poly([(-440, 390), (-330, 320), (-150, 290), (150, 290), (330, 320), (440, 390)], "third")
    k.rect(0, 405, 900, 40, "ink", round=20)

    # stone rises gently from the ground
    e = s * s * (3 - 2 * s)
    dy = (1 - e) * 90

    # stone outline
    k.circle(0, -150 + dy, 250, "ink")
    k.rect(0, 85 + dy, 500, 470, "ink")
    # stone face
    k.circle(0, -150 + dy, 225, "second")
    k.rect(0, 72 + dy, 450, 445, "second")

    # cross
    k.rect(0, -190 + dy, 52, 210, "ink", round=12)
    k.rect(0, -225 + dy, 150, 52, "ink", round=12)

    # engraved lines
    k.rect(0, 0 + dy, 270, 36, "ink", round=18)
    k.rect(0, 80 + dy, 200, 36, "ink", round=18)

    # crack
    k.line(150, -300 + dy, 110, -240 + dy, 12, "ink")
    k.line(110, -240 + dy, 145, -190 + dy, 12, "ink")

    # base slab
    k.rect(0, 325, 620, 90, "ink", round=20)
    k.rect(0, 320, 580, 54, "paper", round=14)

    # grass tufts
    sway = math.sin(t * 2) * 8
    for x in (-370, -310, 320, 385):
        k.poly([(x - 30, 385), (x - 25 + sway, 300), (x, 360), (x + 8 + sway, 275),
                (x + 18, 360), (x + 40 + sway, 310), (x + 35, 385)], "accent")
