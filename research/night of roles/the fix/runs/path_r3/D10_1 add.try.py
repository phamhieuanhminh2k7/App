import math
def draw(k, s, t, c):
    # s: the clock stays calm and tireless; its face glows and the hands keep turning
    glow = max(0.0, min(1.0, s))

    # soft glow behind
    if glow > 0:
        k.circle(0, 20, 340 + 70 * glow, "third", 0.25 * glow)
        k.circle(0, 20, 340 + 35 * glow, "third", 0.35 * glow)

    # feet
    k.line(-170, 260, -250, 390, 46, "ink")
    k.line(170, 260, 250, 390, 46, "ink")

    # bells and hammer
    for side in (-1, 1):
        k.line(side * 150, -220, side * 230, -320, 30, "ink")
        k.circle(side * 235, -310, 105, "second", 1)
        k.circle(side * 260, -345, 24, "paper", 0.8)
    k.line(0, -270, 0, -385, 24, "ink")
    k.circle(0, -390, 36, "ink", 1)

    # body
    k.circle(0, 20, 330, "ink", 1)
    k.circle(0, 20, 304, "accent", 1)
    k.circle(0, 20, 250, "paper", 1)
    if glow > 0:
        k.circle(0, 20, 250, "third", 0.3 * glow)

    # hour marks
    for i in range(12):
        a = i * math.pi / 6
        dx, dy = math.sin(a), -math.cos(a)
        inner = 190 if i % 3 == 0 else 208
        k.line(dx * inner, 20 + dy * inner, dx * 228, 20 + dy * 228,
               22 if i % 3 == 0 else 12, "ink")

    # hands, never stopping
    m = t * 1.2
    h = -math.pi / 3 + t * 0.1
    k.line(0, 20, math.sin(h) * 120, 20 - math.cos(h) * 120, 32, "ink")
    k.line(0, 20, math.sin(m) * 180, 20 - math.cos(m) * 180, 20, "ink")
    sec = t * 2 * math.pi / 4
    k.line(0, 20, math.sin(sec) * 205, 20 - math.cos(sec) * 205, 8, "accent")
    k.circle(0, 20, 28, "accent", 1)
    k.circle(0, 20, 10, "paper", 1)