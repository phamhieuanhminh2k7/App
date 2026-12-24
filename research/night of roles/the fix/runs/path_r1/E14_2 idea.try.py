import math
def draw(k, s, t, c):
    e = s * s * (3 - 2 * s)

    # wall and floor
    k.rect(0, -80, 960, 760, "third", 0, 0.35, 40)
    k.rect(0, 390, 960, 180, "second", 0, 1, 30)

    # shadow grows up the wall from the person's feet
    h = 1 + 1.25 * e
    bx = -90 + 190 * e
    base = 330

    def P(x, y):
        return (bx + x * h, base + y * h)

    k.poly([P(-75, 0), P(-55, -170), P(-25, -195), P(25, -195), P(55, -170), P(75, 0)], "ink", 0.8)
    hx, hy = P(0, -250)
    k.circle(hx, hy, 62 * h, "ink", 0.8)

    # the shadow gets a crown
    if e > 0.02:
        g = e
        def C(x, y):
            return P(x * g, -302 + y * g)
        k.poly([C(-55, 0), C(-70, -70), C(-28, -35), C(0, -90), C(28, -35), C(70, -70), C(55, 0)], "ink", 0.8)

    # small real person in front
    bob = 4 * math.sin(t * 2.5)
    x = -250
    k.line(x - 25, 350, x - 25, 420, 28, "ink")
    k.line(x + 25, 350, x + 25, 420, 28, "ink")
    k.rect(x, 300 + bob, 110 + 20 * e, 130, "accent", 0, 1, 45)
    hy2 = 190 + bob - 12 * e
    k.circle(x, hy2, 52, "paper", 1)
    k.ring(x, hy2, 52, 52, 9, "ink")
    # proud closed eyes and smile
    k.line(x - 25, hy2 - 8, x - 10, hy2 - 12, 7, "ink")
    k.line(x + 10, hy2 - 12, x + 25, hy2 - 8, 7, "ink")
    k.line(x - 18, hy2 + 18, x, hy2 + 25, 7, "ink")
    k.line(x, hy2 + 25, x + 18, hy2 + 18, 7, "ink")

    # lamp on the floor, throwing the light
    k.poly([(-440, 390), (-300, 250), (-330, 420)], "paper", 0.35)
    k.circle(-420, 400, 38, "ink", 1)
    k.circle(-405, 385, 22, "paper", 1)