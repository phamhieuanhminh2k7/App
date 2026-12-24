import math
def draw(k, s, t, c):
    # bells / hanger
    k.circle(0, -420, 40, "ink", 1)
    k.circle(0, -420, 18, "paper", 1)
    # body
    k.circle(0, 20, 430, "ink", 1)
    k.circle(0, 20, 395, "accent", 1)
    k.circle(0, 20, 335, "paper", 1)
    # ticks
    for i in range(12):
        a = i * math.pi / 6
        inner = 255 if i % 3 == 0 else 280
        width = 28 if i % 3 == 0 else 14
        k.line(math.sin(a) * inner, 20 - math.cos(a) * inner,
               math.sin(a) * 305, 20 - math.cos(a) * 305, width, "ink")
    # hands: time sweeps forward as s goes 0 -> 1
    m = s * math.pi * 6
    h = -math.pi / 3 + m / 12
    k.line(0, 20, math.sin(h) * 170, 20 - math.cos(h) * 170, 36, "ink")
    k.line(0, 20, math.sin(m) * 265, 20 - math.cos(m) * 265, 22, "ink")
    # ticking second hand
    q = math.floor(t) * math.pi / 30
    k.line(-math.sin(q) * 50, 20 + math.cos(q) * 50,
           math.sin(q) * 280, 20 - math.cos(q) * 280, 8, "second")
    k.circle(0, 20, 32, "second", 1)
    k.circle(0, 20, 12, "paper", 1)
