import math
def draw(k, s, t, c):
    # Idea: imagination. A big head in profile; inside it, the paper's thickness
    # doubles as a tower that climbs out of the skull toward the moon.
    def ease(a, b):
        u = max(0.0, min(1.0, (s - a) / (b - a)))
        return u * u * (3 - 2 * u)

    k.rect(0, 0, 1000, 1000, "paper")

    # moon
    glow = ease(0.6, 1.0)
    k.circle(270, -360, 85 + 25 * glow + 4 * math.sin(t * 2), "third", 0.3)
    k.circle(270, -360, 72, "third", 1)
    k.circle(245, -378, 15, "paper", 0.6)
    k.circle(292, -340, 10, "paper", 0.6)

    # head in profile, facing right
    k.circle(-80, 150, 270, "ink", 1)
    k.poly([(150, 70), (255, 220), (170, 240), (160, 340), (60, 390), (0, 300)], "ink", 1)
    k.poly([(-260, 320), (30, 340), (50, 500), (-280, 500)], "ink", 1)

    # closed eye, thinking
    k.line(75, 130, 105, 145, 10, "paper")
    k.line(105, 145, 140, 130, 10, "paper")

    # thought window inside the head
    k.circle(-110, 110, 170, "paper", 1)

    # stack that doubles step by step and breaks out of the head
    base = 230
    heights = [14, 28, 56, 112, 224, 440]
    for i, h in enumerate(heights):
        g = ease(i * 0.13, i * 0.13 + 0.3)
        if i == 0:
            g = 1.0
        if g <= 0:
            continue
        x = -235 + i * 68
        hh = h * g
        col = "accent" if i % 2 == 0 else "second"
        k.rect(x, base - hh / 2, 58, hh, col, 0, 1, 6)
        n = min(2 ** i, 16)
        for j in range(1, n):
            y = base - hh * j / n
            k.line(x - 25, y, x + 25, y, 3, "paper")

    # little climber hopping to the top of the tallest built step
    p = ease(0.0, 0.95) * 5
    i = min(int(p), 4)
    f = p - i
    x = -235 + (i + f) * 68
    y0 = base - heights[i]
    y1 = base - heights[i + 1]
    y = y0 + (y1 - y0) * f - 24 - 50 * math.sin(math.pi * f)
    k.circle(x, y, 22, "third", 1)
    k.circle(x + 7, y - 4, 4, "ink", 1)

    # sparkles near the moon
    for j, (sx, sy) in enumerate([(140, -430), (400, -280), (390, -440)]):
        r = (14 + 6 * math.sin(t * 3 + j * 2)) * glow
        if r > 1:
            k.line(sx - r, sy, sx + r, sy, 6, "accent")
            k.line(sx, sy - r, sx, sy + r, 6, "accent")
