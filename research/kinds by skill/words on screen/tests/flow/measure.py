# python measure.py <score name> [film.mp4]   what really is drawn: place, speed and strength of every word in every frame; and what changes in the film
import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tool")); import kinetic as K
def words(F):
    """{word: [(frame, x, y, size, alpha)]} taken from the drawing itself (camera and way in are in it)"""
    out = {}; real = K.Film.draw_word
    def spy(s, kit, t, f):
        z = s.state(t, f, kit)
        if z: M = kit.M @ s.matrix(t, z) / kit.k; c = M @ [0, 0, 1 / 1]; D = kit.M @ s.matrix(t, z); out.setdefault(t, {})[f] = (D[0, 2] / kit.k, D[1, 2] / kit.k, abs(np.linalg.det(D[:2, :2])) ** .5 / kit.k, z["alpha"] * kit.alpha)
    K.Film.draw_word = spy
    for f in range(F.frames): F.moment(f, .02)
    K.Film.draw_word = real; return out
def report(name):
    F = K.Film(name + ".json"); D = words(F); print(f"== {name}: {F.frames} frames; screens start", [(x.t0, x.enter["how"], x.enter["over"], "first word heard", x.on) for x in F.screens]); few = []
    for x in F.screens:
        for t in x.things:
            if t.kind != "word" or t.on is None: continue
            d = D.get(t, {}); still, read = [], []
            for f in range(max(0, t.born), F.frames):
                a, b = d.get(f - 1), d.get(f)
                ok = a and b and max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[2] - b[2]) * t.w / 2) < 2 and b[3] > .5 and 0 < b[0] < 1080 and 0 < b[1] < 1920 and b[2] * t.px > 50
                if ok: still.append(f)
                if a and b and max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[2] - b[2]) * t.w / 2) < 14 and b[3] > .5 and 0 < b[0] < 1080 and 0 < b[1] < 1920 and b[2] * t.px > 50: read.append(f)
            nxt = next((u.on for y in F.screens for u in y.things if u.on is not None and u.on > t.on), None); first = still[0] if still else None
            moving = nxt is not None and first is not None and first > nxt
            few.append(len(still)); print(f"  {t.text:14} heard {t.on:3} readable (under 14 px a frame) {(read[0] - t.on) if read else 99:+d} for {len(read):3}, first still {str(first):>4} ({(first - t.on) if first is not None else 0:+d}) stands still {len(still):3} frames{'  STILL MOVING WHEN THE NEXT IS HEARD' if moving else ''}{'  UNDER 14' if len(still) < 14 else ''}")
    print("  still frames: least", min(few), "median", int(np.median(few)))
    return F, D
def film(mp4, w=270, h=480):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout; return np.frombuffer(b, np.uint8).reshape(-1, h, w).astype(np.float32)
def changes(F, mp4):
    a = film(mp4); d = np.abs(np.diff(a, axis=0)).mean((1, 2))
    for x in F.screens[1:]: s = d[x.t0 - 1:x.t0 + x.enter["over"] + 8]; print(f"  way in {x.enter['how']:5} at {x.t0}: change of each frame", " ".join(f"{v:.1f}" for v in s))
    for x in F.screens:
        for c in x.cam: s = d[c["f"] - 1:c["f"] + c.get("over", 14) + 3]; print(f"  camera at {c['f']}:", " ".join(f"{v:.1f}" for v in s))
    run = best = end = 0
    for i, v in enumerate(d): run = run + 1 if v < .05 else 0; best, end = (run, i + 1) if run > best else (best, end)
    print(f"  longest stand without any change: {best} frames, to frame {end}")
if __name__ == "__main__":
    F, D = report(sys.argv[1])
    if len(sys.argv) > 2: changes(F, sys.argv[2])
