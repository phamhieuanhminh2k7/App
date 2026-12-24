def draw(k, s, t, c):
    ground_y = 440
    k.line(-430, ground_y + 12, 430, ground_y + 12, 24, "ink")

    # bundle size shrinks as the tower forms
    p = soft(clamp(s - 2))
    W = lerp(620, 400, p)
    H = lerp(180, 138, p)

    def bundle(x, y, w, h, turn=0, alpha=1):
        # x, y = middle of the bundle
        a = math.radians(turn)

        def at(dx, dy):
            return (x + dx * math.cos(a) - dy * math.sin(a),
                    y + dx * math.sin(a) + dy * math.cos(a))

        k.rect(x, y, w, h, "ink", turn=turn, alpha=alpha, round=18)
        k.rect(x, y, w - 20, h - 20, "second", turn=turn, alpha=alpha, round=10)
        # sheet edges
        for f in (-0.22, 0.22):
            x1, y1 = at(-w / 2 + 24, f * h)
            x2, y2 = at(w / 2 - 24, f * h)
            k.line(x1, y1, x2, y2, 6, "third", alpha=alpha)
        # paper band
        k.rect(x, y, w * 0.24, h - 4, "paper", turn=turn, alpha=alpha)
        k.circle(x, y, h * 0.2, "accent", alpha=alpha)

    # base bundle
    base_y = ground_y - H / 2
    bundle(0, base_y, W, H)
    top = ground_y - H

    # five more bundles pile up between s=2 and s=3
    lean = [0, 14, 30, 50, 74, 102]
    turns = [0, 1.5, -1, 2.5, 1, 4]
    for i in range(1, 6):
        q = clamp((s - 2 - (i - 1) * 0.14) / 0.44)
        if q <= 0:
            continue
        final_y = ground_y - H / 2 - i * H
        y = lerp(-500 + H / 2 + 20, final_y, q * q)
        sway = math.sin(t * 1.3) * i * 0.7 * q
        bundle(lean[i] * q + sway, y, W, H, turn=turns[i] * q,
               alpha=clamp(q * 4))

    # two bright slabs, which ride into the tower and fade as bundles cover them
    fade = 1 - clamp((s - 2) / 0.3)

    def slab(start, x_end, y_end, w, h):
        q = clamp(s - start)
        if q <= 0 or fade <= 0:
            return
        y = lerp(-440, y_end, q * q)
        a = clamp(q * 4) * fade
        k.rect(x_end, y, w, h, "ink", alpha=a, round=12)
        k.rect(x_end, y, w - 14, h - 14, "accent", alpha=a, round=7)

    slab(0, 0, top - 18, 620, 36)
    slab(1, 34, top - 36 - 25, 640, 50)