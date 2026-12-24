import math
def draw(k, s, t, c):
    # night wall and floor
    k.rect(0, 0, 1000, 1000, "ink", round=60)
    k.rect(0, 420, 1000, 160, "third")

    # moon and stars
    k.circle(-360, -350, 70, "paper")
    k.circle(-325, -375, 62, "ink")
    for i, (x, y) in enumerate([(-200, -420), (-430, -190), (420, -130), (-390, 40)]):
        k.circle(x, y, 8 + 4 * math.sin(t * 2 + i * 1.7), "paper")

    # washing machine, shaking gently as it works
    j = 4 * s * math.sin(t * 23)
    k.rect(-70 + j, 95, 520, 620, "paper", round=50)
    k.rect(-70 + j, -145, 450, 80, "second", round=20)
    k.circle(-230 + j, -145, 26, "ink")
    k.circle(-160 + j, -145, 26, "ink")
    k.circle(100 + j, -145, 16, "accent", 0.3 + 0.7 * s)

    # drum
    cx, cy = -70 + j, 160
    k.circle(cx, cy, 200, "ink")
    k.circle(cx, cy, 165, "second")
    a = t * 3.5 * s
    for i, col in enumerate(["accent", "third", "paper", "accent"]):
        b = a + i * math.pi / 2
        r = 80 + 15 * math.sin(t * 4 + i) * s
        x = cx + r * math.cos(b) * s + (i - 1.5) * 55 * (1 - s)
        y = cy + r * math.sin(b) * s + 100 * (1 - s)
        k.circle(x, y, 58, col)
    k.ring(cx, cy, 182, 182, 24, "third")

    # sleeping cat on top
    breathe = 8 * math.sin(t * 1.8)
    k.circle(-90 + j, -240, 75 + breathe * 0.4, "accent")
    k.rect(-30 + j, -225 - breathe / 2, 210, 100 + breathe, "accent", round=50)
    hx, hy = -160 + j, -250
    k.poly([(hx - 60, hy - 20), (hx - 48, hy - 100), (hx - 5, hy - 55)], "accent")
    k.poly([(hx + 5, hy - 55), (hx + 48, hy - 100), (hx + 60, hy - 20)], "accent")
    k.circle(hx, hy, 66, "accent")
    for side in (-1, 1):
        k.line(hx + side * 38, hy - 8, hx + side * 14, hy - 4, 8, "ink")
    k.line(50 + j, -200, 150 + j, -185, 30, "accent")

    # Z's drifting up
    for i in range(3):
        p = (t * 0.35 + i / 3) % 1
        x = 40 + 230 * p
        y = -320 - 130 * p
        w = 18 + 24 * p
        if s > i * 0.2:
            k.line(x - w, y - w, x + w, y - w, 11, "paper")
            k.line(x + w, y - w, x - w, y + w, 11, "paper")
            k.line(x - w, y + w, x + w, y + w, 11, "paper")
