import math
def draw(k, s, t, c):
    s = max(0.0, min(1.0, s))
    e = s * s * (3 - 2 * s)

    def pt(a, r):
        return (r * math.sin(a), -r * math.cos(a))

    # feet
    k.line(-220, 270, -300, 420, 55, "ink")
    k.line(220, 270, 300, 420, 55, "ink")

    # bells on top
    for side in (-1, 1):
        k.line(side * 170, -250, side * 260, -360, 35, "ink")
        k.circle(side * 270, -340, 95, "second", 1)
    k.circle(0, -395, 35, "ink", 1)
    k.line(0, -390, 0, -320, 24, "ink")

    # body and face
    k.circle(0, 40, 350, "accent", 1)
    k.circle(0, 40, 285, "paper", 1)
    k.ring(0, 40, 285, 285, 14, "ink")

    # hour marks
    for i in range(12):
        a = i * math.pi / 6
        x1, y1 = pt(a, 225)
        x2, y2 = pt(a, 258)
        k.line(x1, y1 + 40, x2, y2 + 40, 22 if i % 3 == 0 else 12, "ink")

    # the seventh hour glows as s goes to 1
    gx, gy = pt(7 * math.pi / 6, 242)
    gy += 40
    if e > 0:
        pulse = 1 + 0.08 * math.sin(t * 3)
        k.circle(gx, gy, 75 * e * pulse, "third", 0.35)
        k.circle(gx, gy, 45 * e, "third", 1)

    # hands: the second hand never stops
    hx, hy = pt(7 * math.pi / 6, 135)
    k.line(0, 40, hx, hy + 40, 34, "ink")
    mx, my = pt(0, 205)
    k.line(0, 40, mx, my + 40, 24, "ink")
    sx, sy = pt(t * math.pi / 3, 220)
    k.line(0, 40, sx, sy + 40, 10, "accent")
    k.circle(0, 40, 30, "ink", 1)
    k.circle(0, 40, 11, "paper", 1)
