import math
def draw(k, s, t, c):
    # Calm clock: the hands keep moving steadily and never tire; s wakes up a glow.
    e = s * s * (3 - 2 * s)

    # glow
    if e > 0:
        k.circle(0, 20, 340 + 90 * e + 8 * math.sin(t * 3), "third", 0.3 * e)

    # feet
    k.line(-190, 270, -270, 390, 50, "ink")
    k.line(190, 270, 270, 390, 50, "ink")
    k.circle(-270, 390, 25, "ink", 1)
    k.circle(270, 390, 25, "ink", 1)

    # bells and top knob
    for side in (-1, 1):
        k.circle(side * 230, -270, 110, "second", 1)
        k.circle(side * 230, -270, 30, "ink", 1)
    k.line(0, -300, 0, -380, 30, "ink")
    k.circle(0, -390, 35, "ink", 1)

    # body and face
    k.circle(0, 40, 340, "ink", 1)
    k.circle(0, 40, 310, "accent", 1)
    k.circle(0, 40, 260, "paper", 1)

    # hour marks
    for i in range(12):
        a = i * math.pi / 6
        dx, dy = math.sin(a), -math.cos(a)
        inner = 195 if i % 3 == 0 else 215
        k.line(dx * inner, 40 + dy * inner, dx * 235, 40 + dy * 235,
               20 if i % 3 == 0 else 10, "ink")

    # hands
    m = t * 0.9 + e * math.pi * 2
    h = -math.pi / 3 + t * 0.075 + e * math.pi / 6
    k.line(0, 40, 125 * math.sin(h), 40 - 125 * math.cos(h), 32, "ink")
    k.line(0, 40, 195 * math.sin(m), 40 - 195 * math.cos(m), 20, "ink")
    sec = t * math.pi * 2 / 6
    k.line(0, 40, 210 * math.sin(sec), 40 - 210 * math.cos(sec), 8, "accent")
    k.circle(0, 40, 28, "ink", 1)
    k.circle(0, 40, 11, "third", 1)