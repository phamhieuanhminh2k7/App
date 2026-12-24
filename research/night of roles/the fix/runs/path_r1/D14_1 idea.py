import math
def draw(k, s, t, c):
    e = s * s * (3 - 2 * s)

    # night sky
    k.rect(0, 0, 1000, 1000, "ink")
    for i in range(28):
        x = (i * 373) % 960 - 480
        y = (i * 211) % 760 - 480
        r = 3 + (i % 3) * 2
        k.circle(x, y + e * 60, r, "paper", 0.5 + 0.4 * math.sin(t * 2 + i))

    # moon
    mx, my = 250, -330
    k.circle(mx, my, 105 + 10 * e, "third", 1)
    k.circle(mx - 35, my - 25, 22, "paper", 0.5)
    k.circle(mx + 30, my + 30, 32, "paper", 0.5)
    k.circle(mx + 40, my - 40, 13, "paper", 0.5)

    # ground
    k.rect(0, 440, 1000, 120, "second")

    # tower of folded layers, doubling upward toward the moon
    base = 380
    height = 50 + 620 * e * e
    n = 2 + int(e * 28)
    h = height / n
    sway = math.sin(t * 1.6) * 18 * e
    for i in range(n):
        f = (i + 1) / n
        x = -90 + 250 * e * f * f + sway * f * f
        y = base - h * (i + 0.5)
        k.rect(x, y, 230 - 90 * f * e, h * 0.86 + 1, "paper" if i % 2 == 0 else "accent", 0, 1, 4)

    # tiny person watching, head tipping up
    px, py = -340, 300
    k.line(px - 20, 380, px, py + 20, 18, "paper")
    k.line(px + 20, 380, px, py + 20, 18, "paper")
    k.line(px, py + 25, px, py - 40, 24, "paper")
    hx, hy = px - 8 * e, py - 85
    k.circle(hx, hy, 42, "paper", 1)
    k.circle(hx + 20, hy - 4 - 18 * e, 7, "ink", 1)
    k.line(px, py - 25, px + 55, py - 20 - 55 * e, 16, "paper")

    # thought bubbles: folding in the head
    k.circle(hx - 10, hy - 65, 10, "paper", 1)
    k.circle(hx - 30, hy - 100, 17, "paper", 1)
    bx, by = -320, -10 + math.sin(t * 2) * 6
    k.ring(bx, by, 105, 75, 10, "paper")
    w = 100 - 50 * e
    th = 12 + 40 * e
    k.rect(bx, by, w, th, "accent", 0, 1, 5)
    for j in range(1, int(1 + e * 4)):
        yy = by - th / 2 + th * j / (1 + int(e * 4))
        k.line(bx - w / 2, yy, bx + w / 2, yy, 3, "paper")
