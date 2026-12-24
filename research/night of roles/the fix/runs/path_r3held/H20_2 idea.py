import math
def draw(k, s, t, c):
    s = max(0.0, min(1.0, s))
    loud = 1 - s
    a = 0.3 * loud * math.sin(t * 10)
    px, py = 0, -360

    def rot(x, y):
        dx, dy = x - px, y - py
        return (px + dx * math.cos(a) - dy * math.sin(a),
                py + dx * math.sin(a) + dy * math.cos(a))

    # hanger
    k.rect(0, -415, 420, 45, "ink", round=20)
    k.line(0, -400, px, py, 30, "ink")

    # clapper
    cx, cy = rot(70 * loud * math.sin(t * 10 + 1.5), 250)
    k.circle(cx, cy, 65, "ink")

    # bell body
    right = [(60, -300), (135, -255), (180, -170), (200, -20),
             (220, 90), (265, 160), (320, 200)]
    pts = right + [(-x, y) for x, y in reversed(right)]
    k.poly([rot(x, y) for x, y in pts], "accent")
    k.circle(*rot(0, -300), 62, "accent")
    x1, y1 = rot(-320, 215)
    x2, y2 = rot(320, 215)
    k.line(x1, y1, x2, y2, 55, "second")

    # eyes close as it falls quiet
    for side in (-1, 1):
        ex = side * 80
        if s < 0.6:
            r = 32 * (1 - s / 0.6) + 6
            k.circle(*rot(ex, -40), r, "ink")
        else:
            p = [rot(ex - 45, -45), rot(ex, -20), rot(ex + 45, -45)]
            k.line(*p[0], *p[1], 18, "ink")
            k.line(*p[1], *p[2], 18, "ink")

    # mouth
    k.circle(*rot(0, 60), 18 + 27 * loud, "ink")

    # ringing marks shrink away
    if loud > 0.05:
        for side in (-1, 1):
            for dy, dx in ((-110, 320), (0, 350), (110, 390)):
                x = side * dx
                k.line(x, dy, x + side * 90 * loud, dy * (1 + 0.5 * loud),
                       28 * loud, "ink")

    # sleepy Zs drift up
    if s > 0.3:
        grow = (s - 0.3) / 0.7
        for i in range(3):
            size = (35 + 18 * i) * grow
            x = 250 + 70 * i
            y = -110 - 115 * i + 12 * math.sin(t * 2 + i)
            w = 18 * grow
            k.line(x - size, y - size, x + size, y - size, w, "third")
            k.line(x + size, y - size, x - size, y + size, w, "third")
            k.line(x - size, y + size, x + size, y + size, w, "third")
