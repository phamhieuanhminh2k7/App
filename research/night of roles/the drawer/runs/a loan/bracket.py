def draw(k, s, t, c):
    p = soft(clamp(s))
    left, width = -180, 580
    mid = left + width / 2
    slab_top, split, bottom = -270, -130, 430
    bob = 3 * math.sin(t * 2)

    # thick bottom bundle
    h = bottom - split - 12
    cy = split + 12 + h / 2
    k.rect(mid, cy, width, h, "third", round=24)
    k.rect(mid, cy, width, h, "accent", alpha=p, round=24)
    for i in range(1, 6):
        y = split + 12 + i * h / 6
        k.line(left + 30, y, left + width - 30, y, 10, "ink", alpha=0.3)
    k.rect(mid, cy, 150, h, "paper")
    k.ring(mid, cy, 42, 60, 20, "ink")

    # thin slab on top
    sh = split - slab_top
    k.rect(mid, slab_top + sh / 2 + bob * (1 - p), width, sh, "accent", round=24)
    k.rect(mid, slab_top + sh / 2 + bob * (1 - p), 150, sh, "paper")

    # side bracket
    top = lerp(split + 12, slab_top, p)
    thick = lerp(28, 48, p)
    x, tip = -310, -225
    k.line(x, top, x, bottom, thick, "ink")
    k.line(x, top, tip, top, thick, "ink")
    k.line(x, bottom, tip, bottom, thick, "ink")

    if c["label"]:
        k.text(c["label"], mid, -385, 140, "ink")