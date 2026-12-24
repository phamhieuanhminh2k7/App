def draw(k, s, t, c):
    p = soft(clamp(s))
    cx, w = 140, 560

    k.rect(cx, 150, w, 500, "ink", round=20)
    k.rect(cx, 150, w - 28, 472, "third", round=12)
    k.rect(cx, 150, w - 28, 472, "accent", alpha=p, round=12)
    k.rect(cx, 150, 130, 472, "paper")
    k.circle(cx, 150, 48, "ink")

    k.rect(cx, -150, w, 100, "ink", round=16)
    k.rect(cx, -150, w - 28, 74, "accent", round=10)

    x = -240
    top = lerp(-100, -200, p)
    thick = lerp(26, 46, p)
    k.line(x, top, x, 400, thick, "paper")
    k.line(x, 400, x + 70, 400, thick, "paper")
    k.line(x, top, x + 70, top, thick, "paper")
    if c["label"]:
        k.text(c["label"], -385, (top + 400) / 2 + math.sin(t * 2) * 4, 100, "paper", alpha=p)