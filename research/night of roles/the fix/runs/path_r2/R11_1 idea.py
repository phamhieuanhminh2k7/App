import math
def draw(k, s, t, c):
    # A giant tally counter clicking up to 2,000,000, with a flight trail of tiny flowers
    k.rect(0, 0, 1000, 1000, "paper")

    def flower(x, y, r, col, a):
        for i in range(5):
            an = a + i * 2 * math.pi / 5
            k.circle(x + math.cos(an) * r, y + math.sin(an) * r, r * 0.72, col, 1)
        k.circle(x, y, r * 0.6, "ink", 1)

    # conveyor of flowers rolling past, top and bottom
    cols = ["accent", "second", "third"]
    for row, y, d in ((0, -340, 1), (1, 350, -1)):
        k.line(-500, y + 75, 500, y + 75, 14, "ink")
        for i in range(8):
            x = ((i * 160 + d * (t * 90 + s * 800)) % 1280) - 640
            flower(x, y, 38, cols[(i + row) % 3], t * d + i)

    # counter body
    k.rect(0, 10, 960, 370, "ink", round=60)
    k.rect(0, 10, 920, 330, "accent", round=45)

    value = int(round(2000000 * max(0.0, min(1.0, s))))
    digits = str(value).zfill(7)
    seg = ["abcdef", "bc", "abged", "abgcd", "fgbc", "afgcd", "afgedc", "abc", "abcdefg", "abcdfg"]
    lines = {"a": (-1, -2, 1, -2), "b": (1, -2, 1, 0), "c": (1, 0, 1, 2),
             "d": (-1, 2, 1, 2), "e": (-1, 0, -1, 2), "f": (-1, -2, -1, 0),
             "g": (-1, 0, 1, 0)}
    for i, ch in enumerate(digits):
        x = -384 + i * 128
        k.rect(x, 10, 112, 250, "paper", round=18)
        for name in seg[int(ch)]:
            x1, y1, x2, y2 = lines[name]
            k.line(x + x1 * 32, 10 + y1 * 46, x + x2 * 32, 10 + y2 * 46, 18, "ink")
    # thousands separators
    for x in (-320, 64):
        k.circle(x, 145, 13, "ink", 1)

    # little bee perched on the counter, wings buzzing
    bx = -300 + 600 * s
    by = -210 + 12 * math.sin(t * 5)
    flap = 8 * math.sin(t * 30)
    k.circle(bx - 15, by - 45 - flap, 32, "second", 0.7)
    k.circle(bx + 25, by - 45 + flap, 32, "second", 0.7)
    k.circle(bx, by, 48, "third", 1)
    k.rect(bx - 12, by, 16, 88, "ink", round=8)
    k.rect(bx + 16, by, 14, 76, "ink", round=7)
    k.circle(bx + 52, by - 6, 30, "ink", 1)
    k.circle(bx + 62, by - 13, 7, "paper", 1)
