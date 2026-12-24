import math
def draw(k, s, t, c):
    # ground shadow and mound
    k.poly([(-430, 400), (-330, 340), (-180, 315), (0, 305), (180, 315), (330, 340), (430, 400)], "third")

    # stone rises gently from the ground
    dy = (1 - s) * 60

    # side depth
    k.circle(30, -150 + dy, 240, "ink")
    k.rect(30, 90 + dy, 480, 480, "ink")

    # front face
    k.circle(0, -160 + dy, 240, "ink")
    k.rect(0, 80 + dy, 480, 480, "ink")
    k.circle(0, -160 + dy, 215, "second")
    k.rect(0, 80 + dy, 430, 480, "second")

    # cross
    k.rect(0, -190 + dy, 52, 200, "ink", round=12)
    k.rect(0, -220 + dy, 150, 52, "ink", round=12)

    # engraved lines
    k.line(-130, -20 + dy, 130, -20 + dy, 26, "ink")
    k.line(-90, 50 + dy, 90, 50 + dy, 26, "ink")

    # crack
    k.line(150, -270 + dy, 110, -200 + dy, 12, "ink")
    k.line(110, -200 + dy, 145, -150 + dy, 12, "ink")

    # front mound hides the base
    k.poly([(-400, 420), (-310, 340), (-170, 300), (0, 320), (170, 295), (320, 340), (400, 420)], "third")
    k.rect(0, 420, 860, 50, "ink", round=25)

    # grass tufts
    sway = math.sin(t * 2) * 8
    for x in (-300, -230, 250, 320):
        k.line(x, 370, x - 25 + sway, 300, 14, "ink")
        k.line(x, 370, x + sway, 280, 14, "ink")
        k.line(x, 370, x + 25 + sway, 305, 14, "ink")

    # a flower laid by the stone, blooming as s goes to 1
    fx, fy = 150, 340
    r = 18 + 14 * s
    k.line(fx - 70, fy + 40, fx, fy, 12, "ink")
    for i in range(5):
        a = i * 2 * math.pi / 5
        k.circle(fx + math.cos(a) * r, fy + math.sin(a) * r, r * 0.8, "accent")
    k.circle(fx, fy, r * 0.6, "paper")
