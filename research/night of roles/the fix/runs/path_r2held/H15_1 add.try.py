import math
def draw(k, s, t, c):
    # feet
    k.line(-200, 300, -280, 430, 50, "ink")
    k.line(200, 300, 280, 430, 50, "ink")
    # bells
    for side in (-1, 1):
        k.circle(side * 250, -300, 110, "second", 1)
        k.line(side * 200, -250, side * 280, -350, 25, "ink")
    k.line(0, -340, 0, -430, 30, "ink")
    k.circle(0, -430, 35, "ink", 1)
    # body
    k.circle(0, 40, 370, "accent", 1)
    k.circle(0, 40, 300, "paper", 1)
    k.ring(0, 40, 300, 300, 18, "ink")
    # hour marks
    for i in range(12):
        a = i * math.pi / 6
        r1 = 230 if i % 3 == 0 else 250
        k.line(r1 * math.sin(a), 40 - r1 * math.cos(a),
               275 * math.sin(a), 40 - 275 * math.cos(a),
               22 if i % 3 == 0 else 12, "ink")
    # hands: move from first state to second
    m = s * 2 * math.pi + t * 0.1
    h = -math.pi / 3 + s * math.pi / 6 + t * 0.1 / 12
    k.line(0, 40, 140 * math.sin(h), 40 - 140 * math.cos(h), 40, "ink")
    k.line(0, 40, 225 * math.sin(m), 40 - 225 * math.cos(m), 24, "ink")
    sec = t * math.pi / 30
    k.line(0, 40, 240 * math.sin(sec), 40 - 240 * math.cos(sec), 10, "third")
    k.circle(0, 40, 30, "third", 1)
