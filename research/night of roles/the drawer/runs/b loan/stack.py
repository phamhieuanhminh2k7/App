def draw(k, s, t, c):
    W, H, base, x0 = 460, 140, 440, -40

    def bundle(x, y, w, h, alpha=1):
        k.rect(x, y, w, h, "ink", alpha=alpha, round=16)
        k.rect(x, y, w - 24, h - 24, "second", alpha=alpha, round=8)
        k.rect(x, y, w * 0.24, h - 24, "paper", alpha=alpha)
        k.circle(x, y, h * 0.2, "ink", alpha=alpha)

    def slab(x, y, w, h, alpha):
        k.rect(x, y, w, h, "ink", alpha=alpha, round=10)
        k.rect(x, y, w - 14, h - 12, "accent", alpha=alpha, round=6)

    k.line(-440, base + 14, 440, base + 14, 24, "ink")
    p = clamp(s - 2)
    grow = soft(clamp(p / 0.35))
    bundle(x0, base - H / 2, W, H)
    top = base - H
    for i, (start, h0, w0) in enumerate([(0, 28, W), (1, 38, W + 36)]):
        q = clamp(s - start)
        if q <= 0:
            continue
        h = lerp(h0, H, grow)
        w = lerp(w0, W, grow)
        x = x0 + lerp(i * 18, 5 * (i + 1) ** 2, grow)
        land = top - h / 2
        y = lerp(-420, land, q * q)
        a = clamp(q * 4)
        slab(x, y, w, h, a)
        if grow > 0:
            bundle(x, y, w, h, grow)
        top -= h
    for j in range(3):
        q = clamp((p - 0.3 - 0.18 * j) / 0.34)
        if q > 0:
            i = j + 3
            land = base - H * (i + 0.5)
            bundle(x0 + 5 * i * i + math.sin(t * 1.5) * j * q, lerp(-425, land, q * q), W, H, clamp(q * 4))