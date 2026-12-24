import math
def draw(k, s, t, c):
    # bells
    k.circle(-240, -330, 110, "second", 1)
    k.circle(240, -330, 110, "second", 1)
    k.line(0, -360, 0, -440, 30, "ink")
    k.circle(0, -445, 35, "ink", 1)

    # feet
    k.line(-220, 300, -300, 430, 55, "ink")
    k.line(220, 300, 300, 430, 55, "ink")

    # body and face
    k.circle(0, 30, 390, "ink", 1)
    k.circle(0, 30, 360, "accent", 1)
    k.circle(0, 30, 295, "paper", 1)

    # hour marks
    for i in range(12):
        a = i * math.pi / 6
        inner = 225 if i % 3 == 0 else 250
        width = 26 if i % 3 == 0 else 14
        k.line(inner * math.sin(a), 30 - inner * math.cos(a),
               270 * math.sin(a), 30 - 270 * math.cos(a), width, "ink")

    # hands: time sweeps forward as s goes from 0 to 1
    minute = s * math.pi * 6
    hour = -math.pi / 3 + s * math.pi / 2
    k.line(0, 30, 150 * math.sin(hour), 30 - 150 * math.cos(hour), 40, "ink")
    k.line(0, 30, 225 * math.sin(minute), 30 - 225 * math.cos(minute), 26, "ink")

    # ticking second hand
    sec = math.floor(t) * math.pi / 30
    k.line(0, 30, 240 * math.sin(sec), 30 - 240 * math.cos(sec), 10, "third")

    k.circle(0, 30, 36, "third", 1)
    k.circle(0, 30, 14, "paper", 1)
