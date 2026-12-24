import math

def draw(k, s, t, c):
    def BEE(cx, cy, g, f, a):
        if g < 0.05 or a <= 0:
            return
        k.circle(cx + 6*g, cy - 30*g*f, 22*g, "paper", alpha=a)
        for dx in (-12, 4, 20):
            k.line(cx + dx*g, cy + 18*g*f, cx + (dx+6)*g, cy + 44*g*f, 8*g, "ink", alpha=a)
        k.line(cx - 10*g, cy, cx + 16*g, cy, 58*g, "ink", alpha=a)
        k.line(cx - 10*g, cy, cx + 16*g, cy, 46*g, "accent", alpha=a)
        k.rect(cx - 2*g, cy, 10*g, 46*g, "ink", alpha=a)
        k.rect(cx + 18*g, cy, 10*g, 42*g, "ink", alpha=a)
        k.circle(cx - 36*g, cy, 21*g, "ink", alpha=a)
        k.circle(cx - 42*g, cy - 6*g*f, 5*g, "paper", alpha=a)

    w = 1.5 * math.sin(t * 2)
    p1 = clamp(s)
    p2 = clamp(s - 1)

    # Handle
    k.line(-20, 75, 455, 65, 46, "second")
    k.circle(455, 65, 34, "second")

    # Bowl
    bowl = [(-200 + 210*math.cos(math.radians(a)), 60 + 150*math.sin(math.radians(a)))
            for a in range(0, 181, 10)]
    k.poly(bowl, "second")

    # Rim
    k.line(-410, 60, 10, 60, 26, "paper")

    # Heap
    h = state(s, [1, 0, 0, 0])
    if h > 0.02:
        heap = [(-200 + 195*math.cos(math.radians(a)), 62 - 180*h*math.sin(math.radians(a)))
                for a in range(0, 181, 10)]
        k.poly(heap, "accent", alpha=h)
    k.circle(-215, 62 - 160*h, 55*h, "accent", alpha=h)
    k.line(-320, 0, -260, 62 - 135*h, 22, "paper", alpha=h)

    # Drip
    if h > 0.02:
        k.line(-330, 60, -330, 60 + 140*h, 36*h, "accent", alpha=h)
        k.circle(-330, 60 + 150*h, 32*h, "accent", alpha=h)

    # Eleven bees (bee number 1 skipped)
    for i in range(12):
        if i == 1:
            continue
        col = i % 6
        row = i // 6
        gx = -330 + 135*col + 40*row
        gy = 22 - 68*row
        sx = -320 + 22*i
        sy = 20 - (i % 3)*40
        if s <= 1:
            x = lerp(sx, gx, soft(p1))
            y = lerp(sy, gy, soft(p1))
            g = p1
            a = clamp(p1 * 2)
        else:
            x = lerp(gx, gx*1.1, p2)
            y = lerp(gy, -420, soft(p2))
            g = 1
            a = 1 - p2
        BEE(x, y + w, g, 1, a)

    # Gold drop
    r = state(s, [0, 0, 26, 26])
    if r > 1:
        k.circle(-75, 48, r, "accent")
        k.circle(-83, 40, r*0.3, "paper")

    # Big bee
    bx = state(s, [-290, -195, -200, -230])
    by = state(s, [20, 22, -180, 30])
    g = state(s, [0, 1, 2.6, 2.3])
    f = state(s, [1, 1, 1, -1])
    a = clamp(s * 2)
    BEE(bx, by + w*state(s, [1, 1, 4, 0]), g, f, a)