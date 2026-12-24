import math
def draw(k, s, t, c):
    # soft glow that grows with s
    k.circle(0, 20, 390 + 60 * s + 8 * s * math.sin(t * 3), "third", 0.35 * s)

    # feet
    k.line(-210, 290, -280, 420, 50, "ink")
    k.line(210, 290, 280, 420, 50, "ink")

    # bells
    for side in (-1, 1):
        k.circle(side * 250, -310, 100, "second")
        k.circle(side * 250, -310, 30, "ink")

    # body and face
    k.circle(0, 20, 375, "ink")
    k.circle(0, 20, 340, "accent")
    k.circle(0, 20, 285, "paper")

    # hour marks
    for i in range(12):
        a = i * math.pi / 6
        inner = 215 if i % 3 == 0 else 238
        k.line(inner * math.sin(a), 20 - inner * math.cos(a),
               260 * math.sin(a), 20 - 260 * math.cos(a),
               22 if i % 3 == 0 else 12, "ink")

    # hands: steady, never stopping
    minute = math.pi / 3 + t * 1.2
    hour = -math.pi / 3 + t * 0.1
    k.line(0, 20, 140 * math.sin(hour), 20 - 140 * math.cos(hour), 36, "ink")
    k.line(0, 20, 220 * math.sin(minute), 20 - 220 * math.cos(minute), 24, "ink")
    k.circle(0, 20, 34, "accent")
    k.circle(0, 20, 12, "ink")

    # top button
    k.rect(0, -385, 50, 70, "ink", round=15)
    k.rect(0, -425, 120, 40, "second", round=20)