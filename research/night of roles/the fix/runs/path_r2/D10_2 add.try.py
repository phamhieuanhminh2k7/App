import math
def draw(k, s, t, c):
    # s: the clock goes from resting to glowing; the hands keep ticking, never tiring
    glow = s * s * (3 - 2 * s)
    k.rect(0, 0, 1000, 1000, "paper")

    # soft glow behind the clock
    if glow > 0:
        pulse = 1 + 0.03 * math.sin(t * 3)
        k.circle(0, 10, (360 + 100 * glow) * pulse, "accent", 0.18 * glow)
        k.circle(0, 10, (360 + 55 * glow) * pulse, "accent", 0.28 * glow)

    # feet
    k.line(-200, 260, -280, 410, 55, "ink")
    k.line(200, 260, 280, 410, 55, "ink")

    # bells and top knob
    k.circle(-245, -300, 105, "second")
    k.circle(245, -300, 105, "second")
    k.line(0, -340, 0, -415, 30, "ink")
    k.circle(0, -420, 35, "ink")

    # body and face
    k.circle(0, 10, 360, "ink")
    k.circle(0, 10, 315, "second")
    k.circle(0, 10, 285, "paper")

    # hour marks
    for i in range(12):
        a = i * math.pi / 6
        dx, dy = math.sin(a), -math.cos(a)
        inner = 220 if i % 3 == 0 else 240
        k.line(dx * inner, 10 + dy * inner, dx * 260, 10 + dy * 260,
               22 if i % 3 == 0 else 12, "ink")

    # the 7 mark lights up
    a7 = 7 * math.pi / 6
    k.circle(math.sin(a7) * 235, 10 - math.cos(a7) * 235, 18 + 24 * glow, "accent", glow)

    # hands
    hour = -math.pi / 3 + t * 0.05
    minute = math.pi / 3 + t * 0.6
    k.line(0, 10, math.sin(hour) * 140, 10 - math.cos(hour) * 140, 34, "ink")
    k.line(0, 10, math.sin(minute) * 215, 10 - math.cos(minute) * 215, 22, "ink")

    # second hand, ticking
    sec = math.floor(t) * math.pi / 30 + min(1, (t % 1) * 6) * math.pi / 30
    k.line(-math.sin(sec) * 45, 10 + math.cos(sec) * 45,
           math.sin(sec) * 235, 10 - math.cos(sec) * 235, 10, "accent")
    k.circle(0, 10, 30, "accent")
    k.circle(0, 10, 11, "paper")
