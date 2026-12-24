def draw(k, s, t, c):
    bob = math.sin(t * 1.6) * 4
    p = clamp(s)
    q = clamp(s - 1)
    big = (0, -60 + bob)
    mid = (220, -225 + bob)

    def stem(a, b, part):
        if part > 0:
            k.line(a[0], a[1], b[0], b[1], 30, "second", part=part)

    def coin(pos, r):
        if r > 2:
            k.circle(pos[0], pos[1], r, "ink")
            k.circle(pos[0], pos[1], r * 0.88, "accent")
            k.ring(pos[0], pos[1], r * 0.6, r * 0.6, r * 0.11, "paper")
            k.rect(pos[0], pos[1], r * 0.18, r * 0.6, "paper", round=r * 0.08)

    stem((0, 280), big, 1)
    stem(big, mid, clamp(p / 0.6))
    small = [
        (big, (-300, -270)),
        (big, (-320, 40)),
        (mid, (30, -400)),
        (mid, (390, -385)),
        (mid, (380, -20)),
    ]
    for i, (a, b) in enumerate(small):
        stem(a, (b[0], b[1] + bob), clamp((q - i * 0.07) / 0.45))

    k.poly([(-160, 270), (160, 270), (115, 450), (-115, 450)], "third")
    k.rect(0, 275, 370, 60, "third", round=14)
    k.rect(0, 305, 320, 14, "ink", alpha=0.3)

    coin(big, 130)
    coin(mid, 90 * back(clamp((p - 0.5) / 0.5)))
    for i, (a, b) in enumerate(small):
        coin((b[0], b[1] + bob), 65 * back(clamp((q - i * 0.07 - 0.4) / 0.32)))