import math

def draw(k, s, t, c):
    top = state(s, [380, -330, 143])

    def hw(y):
        if y <= -188:
            return 175
        return math.sqrt(max(0, 320 * 320 - (y - 80) ** 2))

    # Gold
    if 380 - top > 2:
        ys = [top + (380 - top) * j / 30 for j in range(31)]
        pts = [(-hw(y), y) for y in ys] + [(hw(y), y) for y in reversed(ys)]
        k.poly(pts, "accent", alpha=clamp((380 - top) / 30))

    # Gold surface highlight
    k.line(-hw(top) + 30, top + 18, hw(top) - 30, top + 18 + 3 * math.sin(t * 2),
           20, "paper", alpha=clamp((380 - top) / 60) * 0.7)

    # Glass side points (right side)
    right = [(195, -340), (195, -198)]
    for y in [-170, -130, -80, -20, 40, 80, 140, 200, 260, 320, 370, 400]:
        right.append((math.sqrt(340 * 340 - (y - 80) ** 2), y))

    for i in range(len(right) - 1):
        x1, y1 = right[i]
        x2, y2 = right[i + 1]
        k.line(x1, y1, x2, y2, 28, "paper")

    # Mirrored left side
    for i in range(len(right) - 1):
        x1, y1 = right[i]
        x2, y2 = right[i + 1]
        k.line(-x1, y1, -x2, y2, 28, "paper")

    # Bottom
    k.line(-115, 400, 115, 400, 28, "paper")

    # Rim
    k.rect(0, -345, 450, 42, "paper", round=20)

    # Glint
    k.line(-250, -40, -275, 80, 24, "paper", alpha=0.6)
    k.circle(-272, 135, 13, "paper", alpha=0.6)

    # Dead bees
    a = clamp((s - 1.4) / 0.6)
    if a > 0:
        for (cx, cy) in [(-385, 435), (-255, 440), (340, 437)]:
            k.circle(cx + 6, cy + 26, 20, "paper", alpha=a)
            for dx in (-12, 4, 20):
                k.line(cx + dx, cy - 16, cx + dx + 8, cy - 50, 9, "third", alpha=a)
            k.line(cx - 10, cy, cx + 16, cy, 58, "paper", alpha=a)
            k.line(cx - 10, cy, cx + 16, cy, 46, "accent", alpha=a)
            k.rect(cx - 2, cy, 10, 46, "ink", alpha=a)
            k.rect(cx + 18, cy, 10, 42, "ink", alpha=a)
            k.circle(cx - 36, cy, 23, "paper", alpha=a)
            k.circle(cx - 36, cy, 18, "ink", alpha=a)
            k.line(cx - 44, cy + 3, cx - 32, cy + 3, 6, "paper", alpha=a)