import math
def draw(k, s, t, c):
    import math
    # bells
    k.circle(-230, -300, 100, "accent", 1)
    k.circle(230, -300, 100, "accent", 1)
    k.line(-230, -300, 230, -300, 24, "ink")
    k.circle(0, -370, 40, "ink", 1)
    # feet
    k.line(-220, 280, -300, 420, 50, "ink")
    k.line(220, 280, 300, 420, 50, "ink")
    # body
    k.circle(0, 40, 350, "ink", 1)
    k.circle(0, 40, 320, "second", 1)
    k.circle(0, 40, 270, "paper", 1)
    # hour marks
    for i in range(12):
        a = i * math.pi / 6
        x, y = math.sin(a), -math.cos(a)
        inner = 205 if i % 3 == 0 else 230
        k.line(x*inner, 40 + y*inner, x*250, 40 + y*250, 18 if i % 3 == 0 else 10, "ink")
    # hands
    m = s * 2 * math.pi
    h = math.pi * 5 / 3 + s * math.pi / 6
    k.line(0, 40, 130*math.sin(h), 40 - 130*math.cos(h), 34, "ink")
    k.line(0, 40, 210*math.sin(m), 40 - 210*math.cos(m), 22, "ink")
    sec = t * math.pi / 30
    k.line(0, 40, 220*math.sin(sec), 40 - 220*math.cos(sec), 8, "accent")
    k.circle(0, 40, 26, "accent", 1)