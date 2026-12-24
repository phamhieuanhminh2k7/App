import math
def draw(k, s, t, c):
    k.rect(0, 0, 1000, 1000, "paper")
    # field of many tiny flowers, lit up in a sweep as the count grows
    cols, rows = 13, 11
    total = cols * rows
    lit = s * total
    for j in range(rows):
        for i in range(cols):
            x = -432 + i * 72 + (18 if j % 2 else -18)
            y = -200 + j * 66
            n = (rows - 1 - j) * cols + (i if j % 2 == 0 else cols - 1 - i)
            a = max(0.0, min(1.0, lit - n))
            r = 13 + 4 * a
            petal = "accent" if (i + j) % 3 else "third"
            for p in range(5):
                ang = p * 2 * math.pi / 5 + j
                px = x + r * math.cos(ang)
                py = y + r * math.sin(ang)
                k.circle(px, py, r * 0.75, "ink", 0.15)
                if a > 0:
                    k.circle(px, py, r * 0.75, petal, a)
            k.circle(x, y, r * 0.6, "second" if a > 0.5 else "paper", 1)

    # big counter banner
    k.rect(0, -365, 760, 190, "ink", round=50)
    value = int(round(s * 2000000))
    text = "{:,}".format(value)
    # seven-segment digits
    segs = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc",
            "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abfgcd"}
    widths = [34 if ch == "," else 82 for ch in text]
    x = -sum(widths) / 2
    for ch, w in zip(text, widths):
        cx = x + w / 2
        x += w
        if ch == ",":
            k.line(cx + 4, -322, cx - 7, -292, 14, "second")
            continue
        L, R, T, M, B = cx - 25, cx + 25, -423, -365, -307
        lines = {"a": (L, T, R, T), "b": (R, T, R, M), "c": (R, M, R, B),
                 "d": (L, B, R, B), "e": (L, M, L, B), "f": (L, T, L, M),
                 "g": (L, M, R, M)}
        for q in segs[ch]:
            x1, y1, x2, y2 = lines[q]
            k.line(x1, y1, x2, y2, 14, "second")

    # small bee zigzagging along the front of the sweep
    n = min(total - 1, int(lit))
    row = n // cols
    frac = (lit / cols) - row if s < 1 else 1
    frac = max(0.0, min(1.0, frac))
    j = rows - 1 - row
    u = frac if j % 2 == 0 else 1 - frac
    bx = -432 + u * 864
    by = -200 + j * 66 - 30 + 6 * math.sin(t * 8)
    flap = 8 * math.sin(t * 30)
    k.circle(bx - 10, by - 30 - flap, 22, "paper", 0.9)
    k.ring(bx - 10, by - 30 - flap, 22, 22, 4, "ink")
    k.circle(bx + 16, by - 28 + flap, 18, "paper", 0.9)
    k.ring(bx + 16, by - 28 + flap, 18, 18, 4, "ink")
    k.circle(bx, by, 30, "second")
    k.rect(bx - 6, by, 9, 56, "ink")
    k.rect(bx + 12, by, 9, 46, "ink")
    k.ring(bx, by, 30, 30, 5, "ink")
    d = 1 if j % 2 == 0 else -1
    k.circle(bx + 30 * d, by - 4, 16, "ink")
