import math
def draw(k, s, t, c):
    # s: 0 = calm clock, 1 = the 7 glows (numbers never get tired)
    g = max(0.0, min(1.0, s))
    g = g * g * (3 - 2 * g)

    # feet
    k.line(-210, 290, -290, 430, 56, "ink")
    k.line(210, 290, 290, 430, 56, "ink")

    # body
    k.circle(0, 0, 390, "ink", 1)
    k.circle(0, 0, 350, "second", 1)
    k.circle(0, 0, 300, "paper", 1)

    # top knob
    k.rect(0, -420, 110, 60, "ink", 0, 1, 20)

    # hour ticks (7 is drawn separately)
    for i in range(12):
        if i == 7:
            continue
        a = i * math.pi / 6
        dx, dy = math.sin(a), -math.cos(a)
        inner = 230 if i % 3 == 0 else 250
        k.line(dx * inner, dy * inner, dx * 275, dy * 275, 24 if i % 3 == 0 else 14, "ink")

    # glow behind the 7
    a = 7 * math.pi / 6
    sx, sy = math.sin(a) * 225, -math.cos(a) * 225
    pulse = 1 + 0.06 * math.sin(t * 3)
    if g > 0:
        k.circle(sx, sy, 110 * g * pulse, "accent", 0.25 * g)
        k.circle(sx, sy, 75 * g * pulse, "accent", 0.5 * g)

    # hands: steady, never tiring
    minute = t * 0.8
    hour = -math.pi / 3 + t * 0.8 / 12
    k.line(0, 0, math.sin(hour) * 140, -math.cos(hour) * 140, 34, "ink")
    k.line(0, 0, math.sin(minute) * 215, -math.cos(minute) * 215, 20, "third")
    k.circle(0, 0, 32, "ink", 1)
    k.circle(0, 0, 12, "paper", 1)

    # the figure 7, growing slightly as it lights up
    z = 1 + 0.25 * g
    def seven(width, colour):
        k.line(sx - 30 * z, sy - 42 * z, sx + 30 * z, sy - 42 * z, width, colour)
        k.line(sx + 30 * z, sy - 42 * z, sx - 10 * z, sy + 45 * z, width, colour)

    seven(30 * z, "ink")
    if g > 0:
        seven(14 * z * g, "paper")