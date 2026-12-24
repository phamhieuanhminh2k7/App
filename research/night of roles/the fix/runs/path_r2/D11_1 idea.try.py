import math
def draw(k, s, t, c):
    def ease(v):
        v = max(0.0, min(1.0, v))
        return v * v * (3 - 2 * v)

    fall = max(0.0, min(1.0, s / 0.6))
    fall = fall * fall
    tip = ease((s - 0.6) / 0.4)
    a = -0.17 + 0.20 * tip

    px, py, arm = 0, 250, 270
    dx, dy = arm * math.cos(a), arm * math.sin(a)
    lx, ly = px - dx, py - dy
    rx, ry = px + dx, py + dy

    # stand
    k.poly([(0, 250), (-110, 440), (110, 440)], "ink")
    k.rect(0, 450, 420, 30, "ink", round=15)

    # beam
    k.line(lx, ly, rx, ry, 28, "ink")
    k.circle(px, py, 30, "third")
    k.circle(px, py, 10, "ink")

    # plates on posts
    for x, y in ((lx, ly), (rx, ry)):
        k.line(x, y, x, y - 40, 22, "ink")
        k.rect(x, y - 45, 300, 22, "ink", round=11)
        k.circle(x, y, 18, "ink")

    # left: all the earlier folds, biggest at the bottom
    base = ly - 56
    heights = [160, 80, 40, 20, 10]
    for i, h in enumerate(heights):
        colour = "second" if i % 2 == 0 else "third"
        k.rect(lx, base - h / 2, 220, h, colour)
        base -= h

    # right: the last fold alone, dropping in
    bottom = (ry - 56) - 260 * (1 - fall)
    k.rect(rx, bottom - 160, 220, 320, "accent", round=6)

    # impact marks
    if 0.6 < s < 0.85:
        grow = (s - 0.6) / 0.25
        for side in (-1, 1):
            x = rx + side * (125 + 45 * grow)
            y = ry - 70
            k.line(x, y, x + side * 35 * (1 - grow), y - 30 * (1 - grow), 12, "accent")
