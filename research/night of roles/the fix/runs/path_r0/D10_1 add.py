import math
def draw(k, s, t, c):
    # s: 0 = hands at rest, 1 = the clock has ticked on, calm and tireless, with a glow
    e = s * s * (3 - 2 * s)

    # feet
    k.line(-220, 300, -290, 430, 55, "ink")
    k.line(220, 300, 290, 430, 55, "ink")

    # bells
    for side in (-1, 1):
        k.circle(side * 260, -300, 105, "second", 1)
        k.line(side * 200, -240, side * 260, -300, 30, "ink")
    k.line(0, -360, 0, -430, 30, "ink")
    k.circle(0, -435, 35, "ink", 1)

    # glow
    if e > 0:
        k.circle(0, 20, 380 + 60 * e + 6 * math.sin(t * 3), "third", 0.3 * e)

    # body
    k.circle(0, 20, 370, "accent", 1)
    k.circle(0, 20, 305, "paper", 1)

    # hour marks
    for i in range(12):
        a = i * math.pi / 6
        dx, dy = math.sin(a), -math.cos(a)
        inner = 230 if i % 3 == 0 else 252
        thick = 26 if i % 3 == 0 else 14
        k.line(dx * inner, 20 + dy * inner, dx * 275, 20 + dy * 275, thick, "ink")

    # hands
    m = math.radians(60 + 360 * e)
    h = math.radians(-60 + 30 * e)
    k.line(0, 20, 150 * math.sin(h), 20 - 150 * math.cos(h), 36, "ink")
    k.line(0, 20, 230 * math.sin(m), 20 - 230 * math.cos(m), 24, "ink")

    # steady second hand
    a = t * math.pi / 3
    k.line(-50 * math.sin(a), 20 + 50 * math.cos(a),
           240 * math.sin(a), 20 - 240 * math.cos(a), 10, "accent")
    k.circle(0, 20, 30, "ink", 1)
    k.circle(0, 20, 12, "accent", 1)
