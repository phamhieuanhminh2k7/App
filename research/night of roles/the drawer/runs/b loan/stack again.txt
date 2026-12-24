def draw(k, s, t, c):
    base = 450
    p = clamp(s - 2)
    grow = soft(clamp(p / 0.35))
    W, H = lerp(660, 420, grow), lerp(220, 150, grow)
    x0 = lerp(0, -80, grow)

    def bundle(x, y, w, h, alpha=1):
        k.rect(x, y, w, h, "ink", alpha=alpha, round=16)
        k.rect(x, y, w - 24, h - 24, "second", alpha=alpha, round=8)
        k.rect(x, y, w * 0.24, h - 24, "paper", alpha=alpha)
        k.circle(x, y, h * 0.2, "ink", alpha=alpha)

    def slab(x, y, w, h, alpha):
        k.rect(x, y, w, h, "accent", alpha=alpha, round=10)
        k.ring(x, y, w * 0.05, h * 0.22, 6, "ink", alpha=alpha)

    k.line(-440, base + 14, 440, base + 14, 24, "ink")
    bundle(x0, base - H / 2, W, H)
    top = base - H
    for i, (start, h0, extra) in enumerate([(0, 46, 0), (1, 58, 44)]):
        q = clamp(s - start)
        if q <= 0:
            continue
        h = lerp(h0, H, grow)
        w = W + lerp(extra, 0, grow)
        x = x0 + lerp(i * 20, 7 * (i + 1) ** 2, grow)
        y = lerp(-420, top - h / 2, q * q)
        a = clamp(q * 4)
        slab(x, y, w, h, a * (1 - grow))
        if grow > 0:
            bundle(x, y, w, h, a * grow)
        top -= h
    for j in range(3):
        q = clamp((p - 0.3 - 0.18 * j) / 0.34)
        if q > 0:
            i = j + 3
            land = base - 150 * (i + 0.5)
            x = x0 + 7 * i * i + math.sin(t * 1.5) * (j + 1) * 2 * q
            bundle(x, lerp(-425, land, q * q), 420, 150, clamp(q * 4))