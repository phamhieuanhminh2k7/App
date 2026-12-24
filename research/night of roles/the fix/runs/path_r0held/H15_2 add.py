import math
def draw(k, s, t, c):
    # feet and bells
    k.line(-200, 300, -280, 430, 50, "ink")
    k.line(200, 300, 280, 430, 50, "ink")
    k.circle(-240, -300, 110, "second", 1)
    k.circle(240, -300, 110, "second", 1)
    k.line(0, -340, 0, -420, 30, "ink")
    k.circle(0, -430, 38, "ink", 1)
    # body
    k.circle(0, 30, 370, "accent", 1)
    k.circle(0, 30, 300, "paper", 1)
    # hour marks
    for i in range(12):
        a = i * math.pi / 6
        r = 225 if i % 3 == 0 else 245
        k.line(math.sin(a) * r, 30 - math.cos(a) * r,
               math.sin(a) * 270, 30 - math.cos(a) * 270,
               22 if i % 3 == 0 else 12, "ink")
    # hands
    m = s * 2 * math.pi
    h = -math.pi / 3 + s * math.pi / 3
    k.line(0, 30, math.sin(h) * 140, 30 - math.cos(h) * 140, 36, "ink")
    k.line(0, 30, math.sin(m) * 220, 30 - math.cos(m) * 220, 24, "ink")
    sec = int(t) * math.pi / 30
    k.line(0, 30, math.sin(sec) * 240, 30 - math.cos(sec) * 240, 8, "third")
    k.circle(0, 30, 32, "third", 1)
