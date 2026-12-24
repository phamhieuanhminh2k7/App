import math

def draw(k, s, t, c):
    p1 = clamp(s)
    p2 = clamp(s - 1)
    turn1 = state(s, [0, 0, 30])
    turn2 = -30

    def P(u, turn):
        th = math.radians(180 - 360 * u)
        ex = 420 * math.cos(th)
        ey = 120 * math.sin(th)
        r = math.radians(turn)
        return (ex * math.cos(r) - ey * math.sin(r),
                20 + ex * math.sin(r) + ey * math.cos(r))

    def loop(p, turn, back):
        for i in range(32):
            u0 = i / 32
            u1 = min((i + 0.65) / 32, p)
            if u1 <= u0:
                continue
            is_back = math.sin(math.radians(180 - 360 * (i + 0.3) / 32)) < 0
            if is_back == back:
                a = P(u0, turn)
                b = P(u1, turn)
                k.line(a[0], a[1], b[0], b[1], 26, "accent")

    # BACK segments first
    loop(p1, turn1, True)
    loop(p2, turn2, True)

    # Globe
    k.circle(0, 20, 282, "paper")
    k.circle(0, 20, 270, "second")

    # Land
    k.poly([(-200, -120), (-110, -200), (-10, -180), (-40, -110),
            (10, -60), (-70, -20), (-120, -50), (-190, -40)], "third")
    k.poly([(-80, 30), (0, 40), (40, 100), (0, 160),
            (-20, 240), (-70, 170), (-100, 90)], "third")
    k.poly([(80, -170), (170, -140), (230, -50), (170, -20),
            (190, 60), (120, 100), (80, 20), (110, -40), (60, -90)], "third")

    # FRONT segments
    loop(p1, turn1, False)
    loop(p2, turn2, False)

    # Bee position
    A = P(p1, turn1)
    B = P(p2, turn2)
    m = clamp(p2 * 5)
    bx = lerp(A[0], B[0], m)
    by = lerp(A[1], B[1], m) + 6 * math.sin(t * 3)

    # Bee, size g
    g = 1.2

    def X(dx):
        return bx + g * dx

    def Y(dy):
        return by + g * dy

    k.circle(X(7), Y(-36), 26 * g, "paper")
    k.line(X(-12), by, X(19), by, 70 * g, "ink")
    k.line(X(-12), by, X(19), by, 55 * g, "accent")
    k.rect(X(-2), by, 12 * g, 55 * g, "ink")
    k.rect(X(22), by, 12 * g, 50 * g, "ink")
    k.circle(X(-43), by, 25 * g, "ink")
    k.circle(X(-50), Y(-7), 6 * g, "paper")