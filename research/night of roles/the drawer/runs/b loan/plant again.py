def draw(k, s, t, c):
    bob = math.sin(t * 1.6) * 4
    p = clamp(s)
    q = clamp(s - 1)

    big = (state(s, [0, -40, -20]), state(s, [-110, -50, -50]) + bob)
    big_r = state(s, [165, 130, 120])

    g = soft(p)
    mid = (lerp(big[0], 220, g), lerp(big[1], -235 + bob, g))
    mid_r = 95 * g

    def stem(a, b):
        k.line(a[0], a[1], b[0], b[1], 30, "second")

    def coin(pos, r):
        if r > 2:
            k.circle(pos[0], pos[1], r, "ink")
            k.circle(pos[0], pos[1], r * 0.88, "accent")
            k.ring(pos[0], pos[1], r * 0.6, r * 0.6, r * 0.11, "paper")
            k.rect(pos[0], pos[1], r * 0.18, r * 0.6, "paper", round=r * 0.08)

    stem((0, 280), big)
    if p > 0:
        stem(big, mid)

    ends = [
        (big, (-310, -270)),
        (big, (-320, 50)),
        (mid, (50, -400)),
        (mid, (390, -385)),
        (mid, (370, -20)),
    ]
    small = []
    for i, (a, b) in enumerate(ends):
        u = soft(clamp((q - i * 0.07) / 0.72))
        if u > 0:
            tip = (lerp(a[0], b[0], u), lerp(a[1], b[1] + bob, u))
            stem(a, tip)
            small.append((tip, 65 * u))

    k.poly([(-160, 270), (160, 270), (115, 450), (-115, 450)], "third")
    k.rect(0, 275, 370, 60, "third", round=14)
    k.rect(0, 305, 320, 14, "ink", alpha=0.3)

    for tip, r in small:
        coin(tip, r)
    coin(mid, mid_r)
    coin(big, big_r)