import math
def draw(k, s, t, c):
    # Idea: a side-view head whose thought is a paper stack doubling into a tower that reaches the moon
    def ease(a, b):
        u = max(0.0, min(1.0, (s - a) / (b - a)))
        return u * u * (3 - 2 * u)

    k.rect(0, 0, 1000, 1000, "paper")

    # the camera pulls back as the tower grows
    grow = ease(0.0, 1.0)

    # head, big and friendly, at the bottom
    k.circle(-60, 330, 190, "third")
    k.poly([(100, 270), (175, 360), (105, 375)], "third")
    k.rect(-100, 480, 170, 100, "third")
    # closed thinking eye and smile
    k.line(30, 310, 55, 325, 10, "ink")
    k.line(55, 325, 80, 310, 10, "ink")
    k.line(40, 420, 90, 412, 10, "ink")
    k.circle(-90, 340, 34, "accent", 0.6)

    # open top of the head
    k.rect(-60, 175, 250, 36, "ink", round=18)

    # moon waiting at the top
    mx, my = 300, -370
    k.circle(mx, my, 90, "second")
    k.circle(mx - 30, my - 20, 18, "paper", 0.6)
    k.circle(mx + 30, my + 30, 25, "paper", 0.6)

    # tower of folded layers: rises from the head, zigzagging like a paper spring
    height = 60 + 560 * (grow ** 1.6)
    n = 2 + int(14 * grow)
    frac = 2 + 14 * grow - n
    total = n + frac
    step = height / total
    base = 165
    sway = math.sin(t * 2) * 14
    px, py = -60, base
    for i in range(n + 1):
        part = 1.0 if i < n else frac
        if part <= 0.01:
            break
        y = py - step * part
        u = (base - y) / 620
        side = 1 if i % 2 == 0 else -1
        x = -60 + 260 * u * u + side * 75 * (1 - 0.5 * u) * part + sway * u
        col = "accent" if i % 2 == 0 else "ink"
        w = 24 * (1 - 0.35 * u)
        k.line(px, py, x, y, w, col)
        k.circle(x, y, w / 2, col)
        px, py = x, y

    # little flag at the tip
    k.line(px, py, px, py - 60, 8, "ink")
    wave = math.sin(t * 5) * 8
    k.poly([(px, py - 60), (px + 60, py - 45 + wave), (px, py - 25)], "accent")

    # sparkles when the tip nears the moon
    a = ease(0.75, 1.0)
    if a > 0:
        for j in range(6):
            ang = j * math.pi / 3 + t
            r1, r2 = 110, 110 + 40 * a
            k.line(mx + r1 * math.cos(ang), my + r1 * math.sin(ang),
                   mx + r2 * math.cos(ang), my + r2 * math.sin(ang), 12 * a, "accent")
