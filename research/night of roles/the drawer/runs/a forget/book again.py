def draw(k, s, t, c):
    p = soft(clamp(s))
    q = clamp(s - 1)
    theta = p * math.pi
    co, si = math.cos(theta), math.sin(theta)

    # the shut book is large, then settles lower to make room for the bulb
    wide = state(s, [380, 540, 380])
    half = state(s, [225, 360, 225])
    cy = state(s, [180, 0, 180])
    sx, sy = wide / 380, half / 225
    spine = p * wide / 2
    top = cy - half

    # left half: back board and page
    k.rect(spine - wide / 2, cy, wide, half * 2, "accent", round=18)
    k.rect(spine - 180 * sx, cy, 350 * sx, 406 * sy, "paper", round=10)
    for i in range(5):
        y = cy + (-130 + i * 65) * sy
        k.line(spine - 310 * sx, y, spine - 55 * sx, y, 20, "ink", alpha=0.3)

    # right half swinging over the spine
    def point(u, v):
        return (spine + u * wide * co, cy + v * (half + 45 * si * u))

    k.poly([point(0, -1), point(1, -1), point(1, 1), point(0, 1)], "accent")
    if co > 0:
        k.poly([point(0, -0.9), point(0.94, -0.9), point(0.94, 0.9), point(0, 0.9)], "paper")
        for i in range(5):
            v = (-130 + i * 65) / 225
            x1, y1 = point(0.14, v)
            x2, y2 = point(0.82, v)
            k.line(x1, y1, x2, y2, 20, "ink", alpha=0.3 * clamp(co * 3))
    else:
        k.poly([point(0, -1), point(1, -1), point(1, 1), point(0, 1)], "ink", alpha=0.25 * si)

    # spine
    k.rect(spine, cy, lerp(14, 40 * sx, p), half * 2, "accent", round=10)
    k.rect(spine, cy, lerp(14, 40 * sx, p), half * 2, "ink", alpha=0.25, round=10)

    # bulb rising from the cover
    if q > 0:
        grow = soft(clamp(q * 1.6))
        light = soft(clamp((q - 0.45) / 0.55))
        x = spine - wide / 2
        y = lerp(cy, -250, soft(q)) + 8 * math.sin(t * 2) * q
        r = 115 * grow

        k.circle(x, y, r * 1.75, "second", alpha=0.18 * light)
        k.circle(x, y, r * 1.38, "second", alpha=0.28 * light)
        for a in (-180, -135, -90, -45, 0):
            dx, dy = math.cos(math.radians(a)), math.sin(math.radians(a))
            k.line(x + dx * r * 1.45, y + dy * r * 1.45,
                   x + dx * r * 1.95, y + dy * r * 1.95,
                   24 * grow, "second", part=light, alpha=light)

        neck = [(x - r * 0.72, y + r * 0.65), (x + r * 0.72, y + r * 0.65),
                (x + r * 0.45, y + r * 1.22), (x - r * 0.45, y + r * 1.22)]
        k.circle(x, y, r, "paper", alpha=grow)
        k.poly(neck, "paper", alpha=grow)
        k.circle(x, y, r, "second", alpha=light)
        k.poly(neck, "second", alpha=light)

        # filament
        k.line(x - r * 0.3, y + r * 0.05, x, y + r * 0.35, 20 * grow, "ink", alpha=grow)
        k.line(x, y + r * 0.35, x + r * 0.3, y + r * 0.05, 20 * grow, "ink", alpha=grow)
        k.line(x, y + r * 0.35, x, y + r * 1.15, 20 * grow, "ink", alpha=grow)

        # screw base
        k.rect(x, y + r * 1.37, r * 0.92, r * 0.3, "ink", alpha=grow, round=r * 0.1)
        k.rect(x, y + r * 1.66, r * 0.68, r * 0.22, "ink", alpha=grow, round=r * 0.1)

    if c["label"]:
        k.text(c["label"], 0, 465, 44, "ink")