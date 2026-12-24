import math
def draw(k, s, t, c):
    # ground shadow
    k.ring(0, 340, 340, 45, 14, "ink")
    # stone rises from the ground as s goes 0 -> 1
    e = s * s * (3 - 2 * s)
    dy = (1 - e) * 120
    # outline
    k.circle(0, -170 + dy, 232, "ink")
    k.rect(0, 80 + dy, 464, 500, "ink")
    # face of stone
    k.circle(0, -170 + dy, 210, "second")
    k.rect(0, 75 + dy, 420, 490, "second")
    # cross
    k.rect(0, -190 + dy, 56, 210, "ink", round=14)
    k.rect(0, -225 + dy, 160, 56, "ink", round=14)
    # inscription lines
    k.line(-120, 10 + dy, 120, 10 + dy, 30, "ink")
    k.line(-80, 80 + dy, 80, 80 + dy, 30, "ink")
    # earth mound covering the base
    k.rect(0, 385, 800, 130, "ink", round=65)
    k.rect(0, 380, 760, 94, "third", round=47)
    # grass tufts
    for x in (-300, -250, 260, 310):
        sway = math.sin(t * 2 + x) * 10
        k.line(x, 345, x - 25 + sway, 275, 16, "ink")
        k.line(x, 345, x + 25 + sway, 285, 16, "ink")
    # a flower grows beside the stone
    if e > 0.01:
        sway = math.sin(t * 1.5) * 8
        fx, fy = 290 + sway, 340 - 150 * e
        k.line(290, 345, fx, fy, 14, "ink")
        for i in range(5):
            a = i * 2 * math.pi / 5
            k.circle(fx + 36 * e * math.cos(a), fy + 36 * e * math.sin(a), 30 * e, "accent")
        k.circle(fx, fy, 22 * e, "paper")