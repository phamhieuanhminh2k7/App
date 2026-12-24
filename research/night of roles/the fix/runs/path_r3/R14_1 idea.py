import math
def draw(k, s, t, c):
    def clamp(v):
        return max(0.0, min(1.0, v))

    def oval(x, y, rx, ry, colour, alpha=1):
        k.poly([(x + rx * math.cos(i * math.pi / 16), y + ry * math.sin(i * math.pi / 16)) for i in range(32)], colour, alpha)

    def path(u):
        x = -410 + 800 * u
        y = -90 - 170 * abs(math.sin(u * math.pi * 4)) - 60 * u
        return x, y

    s = clamp(s)
    k.rect(0, 405, 1000, 130, "second", round=40)

    heights = [150, 70, 180, 90, 140]
    for i in range(5):
        x = -360 + 180 * i
        top = 340 - heights[i] - 60
        sway = 7 * math.sin(t * 1.6 + i)
        open_ = clamp((s * 1.15 - i * 0.22) * 4)
        fx = x + sway
        k.line(x, 345, fx, top, 16, "ink")
        oval(x + 30, 300, 34, 15, "ink")
        r = 24 + 30 * open_
        if open_ > 0:
            for j in range(6):
                a = j * math.pi / 3 + open_ * 0.8
                k.circle(fx + r * math.cos(a) * open_, top + r * math.sin(a) * open_, 36 * open_, "accent" if i % 2 == 0 else "third")
        k.circle(fx, top, 26 + 6 * open_, "ink")
        k.circle(fx, top, 17 + 5 * open_, "accent" if open_ < 0.05 else "paper")

    for i in range(36):
        u = i / 36
        if u < s - 0.03:
            px, py = path(u)
            k.circle(px, py, 7, "ink", 0.45)

    bx, by = path(s)
    by += 8 * math.sin(t * 5)
    flap = math.sin(t * 28)
    oval(bx - 20, by - 62 - 8 * flap, 32, 48 + 8 * flap, "third", 0.8)
    oval(bx + 28, by - 56 + 6 * flap, 28, 42 - 6 * flap, "third", 0.8)
    k.poly([(bx - 70, by - 16), (bx - 108, by), (bx - 70, by + 16)], "ink")
    oval(bx, by, 80, 56, "ink")
    oval(bx, by, 70, 46, "accent")
    k.rect(bx - 28, by, 20, 82, "ink")
    k.rect(bx + 10, by, 20, 90, "ink")
    k.circle(bx + 70, by - 8, 36, "ink")
    k.circle(bx + 82, by - 18, 10, "paper")
    k.line(bx + 75, by - 40, bx + 92, by - 80, 8, "ink")
    k.circle(bx + 92, by - 80, 10, "ink")