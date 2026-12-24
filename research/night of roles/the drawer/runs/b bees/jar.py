def draw(k, s, t, c):
    def half(y):
        w = math.sqrt(max(0, 360 ** 2 - (y - 60) ** 2))
        return max(w, 200) if y < 60 else w

    level = state(s, [390, -310, 153])
    if level < 388:
        ys = [level + (390 - level) * i / 30 for i in range(31)]
        pts = [(-half(y), y) for y in ys] + [(half(y), y) for y in reversed(ys)]
        k.poly(pts, "accent")
        w = half(level)
        k.line(-w + 20, level + 6 + math.sin(t * 2) * 3, w - 20, level + 6 - math.sin(t * 2) * 3, 16, "paper", alpha=0.6)

    ys = [-320 + 710 * i / 40 for i in range(41)]
    for side in (-1, 1):
        for i in range(40):
            k.line(side * half(ys[i]), ys[i], side * half(ys[i + 1]), ys[i + 1], 26, "paper")
    k.line(-half(390), 390, half(390), 390, 26, "paper")
    k.rect(0, -345, 460, 56, "paper", round=28)
    k.rect(0, -345, 390, 16, "third", round=8)
    k.line(-290, -10, -300, 110, 28, "paper", alpha=0.55)
    k.line(-285, 165, -270, 200, 28, "paper", alpha=0.55)

    al = clamp(state(s, [0, 0, 1]) * 1.5 - 0.5)
    if al > 0:
        for x, y, side in ((-350, 410, 1), (270, 415, -1), (410, 395, 1)):
            for lx in (-22, 2, 26):
                k.line(x + lx, y - 10, x + lx + 8 * side, y - 58 + math.sin(t * 3 + lx) * 3, 10, "paper", alpha=al)
            k.circle(x - 25 * side, y + 20, 24, "paper", alpha=al)
            k.rect(x, y, 100, 66, "accent", alpha=al, round=33)
            k.rect(x - 16 * side, y, 16, 62, "ink", alpha=al)
            k.rect(x + 14 * side, y, 16, 62, "ink", alpha=al)
            k.circle(x + 52 * side, y + 3, 25, "third", alpha=al)