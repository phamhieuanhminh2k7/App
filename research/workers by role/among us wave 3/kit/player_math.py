# the player's camera, the same sums as player.js
import world
def camera(d, t):
    S = d["shots"]; i = 0
    while i + 1 < len(S) and S[i + 1]["t"] <= t: i += 1
    fr = lambda s: (lambda r: (r[0], r[1], max(r[2], 0.76) if s["look"] != "map" else r[2]))(world.frame_of(d, s["look"], s.get("zoom"), t))
    b = fr(S[i]); f = (t - S[i]["t"]) / 0.9
    if i == 0 or f >= 1: return b
    a = fr(S[i - 1]); e = 0 if f < 0 else f * f * (3 - 2 * f)
    return a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e, a[2] * (b[2] / a[2]) ** e
