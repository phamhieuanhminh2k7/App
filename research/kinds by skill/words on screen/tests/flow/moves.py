def burst(k, f, s):
    """copies of the word leave it upwards and downwards, one every 2 frames, and stay as a wall"""
    x, y, w, h = s.box("everything"); t = s.things[0]; a = s.at("everything+3")
    for i in range(1, 9):
        p = (f - a - 2 * (i - 1)) / 5
        if p <= 0: continue
        p = 1 - (1 - min(1, p)) ** 3
        for g in (-1, 1): k.text(t.text, x, y + g * h * 1.32 * (i - 1 + p), t.px, "#FF8A6B" if i % 2 else "#B82A12", None, alpha=min(1, p * 2))
