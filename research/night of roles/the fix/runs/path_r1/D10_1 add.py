import math
def draw(k, s, t, c):
    # s: 0 = calm clock, 1 = "never tired" (glowing, hands still running)
    bob = math.sin(t * 2) * 4

    # glow behind the face
    if s > 0:
        pulse = 1 + 0.03 * math.sin(t * 5)
        k.circle(0, 20 + bob, (330 + 90 * s) * pulse, "third", 0.18 * s)
        k.circle(0, 20 + bob, (310 + 50 * s) * pulse, "third", 0.35 * s)

    # feet
    k.line(-170, 260 + bob, -250, 420, 55, "ink")
    k.line(170, 260 + bob, 250, 420, 55, "ink")

    # bells and hammer
    for side in (-1, 1):
        k.line(side * 150, -220 + bob, side * 220, -300 + bob, 30, "ink")
        k.circle(side * 230, -300 + bob, 95, "accent")
        k.circle(side * 255, -330 + bob, 22, "paper", 0.7)
    k.line(0, -260 + bob, 0, -360 + bob, 24, "ink")
    k.circle(0, -370 + bob, 34, "ink")

    # body and face
    k.circle(0, 20 + bob, 310, "ink")
    k.circle(0, 20 + bob, 280, "second")
    k.circle(0, 20 + bob, 245, "paper")

    # hour ticks
    for i in range(12):
        a = i * math.pi / 6
        dx, dy = math.sin(a), -math.cos(a)
        r = 180 if i % 3 == 0 else 200
        k.line(dx * r, 20 + bob + dy * r, dx * 220, 20 + bob + dy * 220,
               18 if i % 3 == 0 else 10, "ink")

    # hands: always turning, never tiring
    for speed, start, length, width, colour in (
            (0.12, -1.05, 120, 30, "ink"),
            (1.4, 1.05, 180, 20, "ink"),
            (math.pi, 3.14, 195, 8, "accent")):
        a = start + t * speed
        k.line(0, 20 + bob, math.sin(a) * length,
               20 + bob - math.cos(a) * length, width, colour)

    k.circle(0, 20 + bob, 28, "accent")
    k.circle(0, 20 + bob, 10, "paper")

    # sparks of energy
    if s > 0:
        for side in (-1, 1):
            for dy, ey in ((-20, -70), (60, 60), (140, 190)):
                k.line(side * 360, dy + bob,
                       side * (360 + 90 * s), dy + (ey - dy) * s + bob,
                       22 * s, "accent")
