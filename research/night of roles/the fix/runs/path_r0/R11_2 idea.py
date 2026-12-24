import math
def draw(k, s, t, c):
    import math
    k.rect(0, 0, 1000, 1000, "paper")

    # giant tally counter body
    k.rect(0, 60, 920, 520, "ink", round=80)
    k.rect(0, 60, 880, 480, "accent", round=60)
    k.rect(0, -240, 140, 90, "ink", round=20)
    press = abs(math.sin(t * 6)) * 30 if s < 1 else 0
    k.rect(0, -320 + press, 220, 80, "second", round=35)

    # rolling digits up to 2,000,000
    value = 2000000 * s
    width = 108
    xs = [-366, -238, -130, -22, 106, 214, 322]
    segs = ["abcdef", "bc", "abged", "abgcd", "fgbc", "afgcd", "afgedc", "abc", "abcdefg", "abcfgd"]
    lines = {
        "a": (-28, -65, 28, -65),
        "b": (30, -62, 30, -3),
        "c": (30, 3, 30, 62),
        "d": (-28, 65, 28, 65),
        "e": (-30, 3, -30, 62),
        "f": (-30, -62, -30, -3),
        "g": (-28, 0, 28, 0),
    }
    for i, x in enumerate(xs):
        place = 10 ** (6 - i)
        digit = int(value // place) % 10
        k.rect(x, 40, width - 6, 230, "paper", round=18)
        for name in segs[digit]:
            x1, y1, x2, y2 = lines[name]
            k.line(x + x1, 40 + y1, x + x2, 40 + y2, 18, "ink")
    for x in (-302, 42):
        k.circle(x, 120, 11, "ink", 1)
        k.line(x, 122, x - 8, 148, 10, "ink")

    # little flowers parade along the bottom
    for i in range(7):
        x = ((i * 160 + t * 120) % 1120) - 560
        x = max(-440, min(440, x))
        y = 410
        k.line(x, y, x, 490, 12, "third")
        for j in range(5):
            a = j * math.tau / 5 + t
            k.circle(x + 34 * math.cos(a), y + 34 * math.sin(a), 26, "second", 1)
        k.circle(x, y, 22, "ink", 1)

    # bee buzzing over the button
    bx = 260 + 50 * math.sin(t * 3)
    by = -340 + 30 * math.cos(t * 5)
    flap = 12 * math.sin(t * 30)
    k.circle(bx - 20, by - 55 + flap, 38, "third", 0.6)
    k.circle(bx + 30, by - 55 - flap, 38, "third", 0.6)
    k.circle(bx, by, 55, "second", 1)
    k.rect(bx - 12, by, 20, 104, "ink", round=8)
    k.rect(bx + 24, by, 18, 88, "ink", round=8)
    k.circle(bx - 55, by, 30, "ink", 1)