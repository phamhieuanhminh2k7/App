"""THE YARDSTICK for talk shorts: any film of a short beside the Opus film, in numbers. It measures; it does not say what is beautiful.
  python "research/inside the app/talk yardstick/yardstick.py" VIDEO [OTHER FILM] [--plan p.md] [--words w.json] [--voice v.wav] [--cut cut.json] [--no-hearing] [--again]
VIDEO is a folder of cache/talk short (two_astronauts, daniel_speaks). A remake with another cut or plan gives its own files; else those of the Opus film count.
Run from the app's folder. Numbers are kept in data/, the table is printed and written to data/table VIDEO.md."""
import argparse, asyncio, glob, hashlib, json, os, re, subprocess, sys
HERE = os.path.join("research", "inside the app", "talk yardstick"); W0 = os.path.join("research", "inside the app", "watched")
sys.path[:0] = [HERE, W0, os.path.join("research", "inside the app", "one time"), "engine"]
import numpy as np; np.seterr(all="ignore")
from sheets import frames, rows, size
PY = os.path.expanduser(r"~\raw-work\tools-env\venv\Scripts\python.exe"); FPS = 30
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower().replace("’", "'"))
med = lambda x, d=None: round(float(np.median(x)), 2) if len(x) else d
def runs(q, least=1):
    o, s = [], None
    for i, v in enumerate([*q, False]):
        if v and s is None: s = i
        if not v and s is not None:
            if i - s >= least: o.append((s, i))
            s = None
    return o
sec = lambda R: [(round(a / FPS, 2), round(b / FPS, 2)) for a, b in R]
def ocr(film, W, H, step):
    from winrt.windows.media.ocr import OcrEngine; from winrt.windows.globalization import Language; from winrt.windows.graphics.imaging import SoftwareBitmap, BitmapPixelFormat; from winrt.windows.storage.streams import DataWriter
    k = 1280 / max(W, H); w, h = round(W * k) // 2 * 2, round(H * k) // 2 * 2; e = OcrEngine.try_create_from_language(Language("en-US"))
    async def one(a):
        z = np.dstack([a[..., ::-1], np.full((h, w), 255, np.uint8)]); d = DataWriter(); d.write_bytes(z.tobytes()); r = await e.recognize_async(SoftwareBitmap.create_copy_from_buffer(d.detach_buffer(), BitmapPixelFormat.BGRA8, w, h))
        return [(x.text, round(x.bounding_rect.x / w, 4), round(x.bounding_rect.y / h, 4), round(x.bounding_rect.width / w, 4), round(x.bounding_rect.height / h, 4)) for l in r.lines for x in l.words]
    async def go():
        out = []; p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "6", "-i", film, "-vf", f"select=not(mod(n\\,{step})),scale={w}:{h}:flags=area", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        while len(b := p.stdout.read(w * h * 3)) == w * h * 3: out.append(await one(np.frombuffer(b, np.uint8).reshape(h, w, 3)))
        return out
    return asyncio.run(go())
def sound_cuts(voice, cut):
    """every place where the talk was cut, on the voice before music: a click, speech on the edge, the step of the room's tone"""
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", voice, "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True, check=True).stdout, np.float32).astype(float); db = lambda z: 10 * np.log10(np.mean(np.square(z)) + 1e-12); speech = np.percentile([db(x[i:i + 960]) for i in range(0, len(x) - 960, 960)], 80); out, t = [], 0
    for p in cut["passages"][:-1]:
        t += p["e"] - p["s"]; i = round(t * 48000)
        if not 24000 < i < len(x) - 24000: continue
        j = np.abs(np.diff(x[i - 24000:i + 24000], 2)); near = float(j[24000 - 480:24000 + 480].max()); rest = float(np.percentile(np.r_[j[:22000], j[26000:]], 99.9)); q = lambda z: min(db(z[k:k + 2400]) for k in range(0, len(z) - 2400, 480)); a, b = q(x[i - 28800:i]), q(x[i:i + 28800])
        out.append(dict(second=round(t, 2), click=round(near / (rest + 1e-9), 2), edge_before_db=round(db(x[i - 960:i]) - speech, 1), edge_after_db=round(db(x[i:i + 960]) - speech, 1), room_before_db=round(a, 1), room_after_db=round(b, 1), room_step_db=round(b - a, 1)))
    return out
def look(film, plan, words, voice, cut, hearing=True, again=False):
    st = os.stat(film); key = hashlib.sha1(f"{os.path.abspath(film)}{st.st_size}{int(st.st_mtime)}{plan}{words}".encode()).hexdigest()[:10]; os.makedirs(os.path.join("cache", "talk yardstick"), exist_ok=True); keep = os.path.join("cache", "talk yardstick", key); out = keep + ".json"
    old = json.load(open(out, encoding="utf8")) if os.path.isfile(out) and not again else None
    if old and (old.get("heard") or not hearing): return old
    W, H = size(film); up = H > W; n = "z" if up else "cat"; R = rows(plan); spoken = json.load(open(words, encoding="utf8")); r = {"film": film}; sys.argv = sys.argv[:1]
    import films as F; F.film = lambda _: film; F.voice = lambda _: voice; F.words = lambda _: [(w, round(b * 30) + 1) for w, b, e in spoken]
    if old:
        import hearing as E; g = E.said(n); g.pop("times"); old["heard"] = g; json.dump(old, open(out, "w", encoding="utf8"), indent=1, ensure_ascii=False); return old
    import motion; m = motion.look(n); r["movement"] = m; print("  movement", flush=True)
    if again or not os.path.isfile(keep + ".npz"): subprocess.run([PY, os.path.join(HERE, "people.py"), film, keep + ".npz"], check=True, stdout=subprocess.DEVNULL)
    z = np.load(keep + ".npz"); N, h, w = z["shape"]; M = np.unpackbits(z["mask"], axis=2)[:, :, :w].astype(bool); Fc = json.loads(str(z["faces"])); print("  people", flush=True)
    if again or not os.path.isfile(keep + ".ocr.json"): json.dump(ocr(film, W, H, 2), open(keep + ".ocr.json", "w"))
    T = json.load(open(keep + ".ocr.json")); print("  words", flush=True); V = frames(film, w, h); G = V.mean(3).astype(np.float32); D = np.r_[0, [np.abs(a - b).mean() for a, b in zip(G, G[1:])]]
    N = min(N, len(V)); edges = [round(x["a"] * FPS) for x in R[1:]]; near = lambda i, q=5: any(abs(i - e) <= q for e in edges)
    # the speaker
    seen = np.array([bool(Fc[i]) for i in range(N)]); fh = [max(b[3] for b in Fc[i]) for i in range(N) if Fc[i]]
    for a, b in runs(~seen):                                                            # a face lost for under a quarter second is the detector's, not the film's
        if b - a < 8: seen[a:b] = True
    away = runs(~seen, 9); r["speaker"] = dict(on_screen_pct=round(100 * seen.mean()), away_stretches=sec(away), away_times=len(away), away_middle_s=med([(b - a) / FPS for a, b in away]), away_longest_s=round(max([(b - a) / FPS for a, b in away] or [0]), 2), face_height_middle_pct=med([100 * x for x in fh]), face_height_smallest_largest_pct=[round(100 * float(np.percentile(fh, q)), 1) for q in (5, 95)] if fh else None, two_faces=sec(runs([len(Fc[i]) > 1 for i in range(N)], 2)))
    # his outline: how much the ring round him trembles against himself; how much the ring differs from what lies behind it
    from scipy.ndimage import binary_dilation as grow, binary_erosion as thin
    fl, ho, jump = [], [], []
    for i in range(1, N - 1):
        a, b, c = M[i - 1], M[i], M[i + 1]
        if b.sum() < 800 or near(i, 3) or D[i] > 9: continue
        u = (a ^ b).sum() / max(1, (a | b).sum()); jump.append((u, i))
        if i % 3: continue
        ring = grow(b, iterations=3) & ~thin(b, iterations=3); inn = thin(b, iterations=8); far = grow(b, iterations=14) & ~grow(b, iterations=8); close = grow(b, iterations=5) & ~grow(b, iterations=2); s = np.abs(2 * G[i] - G[i - 1] - G[i + 1])
        if inn.sum() > 200: fl.append((float(s[ring].mean() / (s[inn].mean() + .6)), i))
        if far.sum() > 200: ho.append((float(G[i][close].mean() - G[i][far].mean()), i))
    top = lambda L, q: [(round(i / FPS, 2), round(v, 2)) for v, i in sorted(L, reverse=True)[:q]]
    r["outline"] = dict(tremble_middle=med([v for v, _ in fl]), tremble_worst=top(fl, 4), jumps_over_30pct=[round(i / FPS, 2) for v, i in jump if v > .3][:20], ring_lighter_than_behind_middle=med([v for v, _ in ho]), lightest_ring=top(ho, 3))
    # words
    big = {i: [norm(x) for x in re.split(r"[\s,()]+", R[i]["stressed"]) if norm(x)] for i in range(len(R))}; S = {}; face_hits, edge_hits, body = [], [], []; boxes = []
    allw = {norm(x[0]) for x in spoken}
    for k, L in enumerate(T):
        i = 2 * k
        for t, x, y, bw, bh in L:
            if len(norm(t)) < 2 and norm(t) not in ("i", "a"): continue
            if norm(t) not in allw or (len(t) > 2 and t.isupper()): continue                 # a name patch on the clothes is no caption
            boxes.append((i, norm(t), x, y, bw, bh))
            if i < N:
                for b in Fc[i]:
                    ix = max(0, min(x + bw, b[0] + b[2]) - max(x, b[0])) * max(0, min(y + bh, b[1] + b[3]) - max(y, b[1]))
                    if ix > .12 * bw * bh: face_hits.append(i)
                q = M[i][int(y * h):int((y + bh) * h) + 1, int(x * w):int((x + bw) * w) + 1]
                if q.size and q.mean() > .5: body.append(i)
            if (x < .012 or y < .008 or x + bw > .988 or y + bh > .992) and not near(i, 8): edge_hits.append((i, norm(t)))
    edge_hits = [(round(i / FPS, 2), t) for i, t in edge_hits if (i - 2, t) in edge_hits and (i - 4, t) in edge_hits]          # one reading alone is the reader's error
    got, late, sizeS, sizeR, come = 0, [], [], [], []
    for (word, b, e) in spoken:
        q = norm(word); row = next((j for j, x in enumerate(R) if x["a"] <= b + .02 < x["b"]), None); end = (R[row]["b"] if row is not None else b + 2) + .1
        hit = [x for x in boxes if x[1] == q and b - .35 <= x[0] / FPS <= max(end, b + .7)]
        if not hit: continue
        got += 1; late.append(hit[0][0] / FPS - b); sz = 100 * float(np.median([x[5] for x in hit])); (sizeS if row is not None and q in big[row] else sizeR).append(sz)
        if len(hit) > 3:                                                                # how many pictures the word takes from nothing to standing
            i0, _, x, y, bw, bh = hit[min(len(hit) - 1, 6)]; a, c, d_, f_ = int(y * h), int((y + bh) * h) + 1, int(x * w), int((x + bw) * w) + 1; st0 = max(0, round(b * FPS) - 8); C = V[st0:i0 + 1, a:c, d_:f_].astype(float)
            if len(C) > 4 and C[0].size: q2 = np.abs(C - C[-1]).mean((1, 2, 3)); q2 = q2 / (q2[:4].max() + 1e-6); on = np.flatnonzero(q2 < .25); off = np.flatnonzero(q2[:on[0]] > .85) if len(on) else []; come += [int(on[0] - off[-1])] if len(on) and len(off) and np.abs(C[0] - C[-1]).mean() > 6 else []
    r["words"] = dict(spoken=len(spoken), read_by_code_pct=round(100 * got / max(1, len(spoken))), stressed_height_pct=med(sizeS), stressed_tallest_pct=round(float(np.percentile(sizeS, 90)), 1) if sizeS else None, running_height_pct=med(sizeR), running_smallest_pct=round(float(np.percentile(sizeR, 5)), 1) if sizeR else None, seen_after_voice_middle_s=med(late), late_over_a_third_second=sum(x > .34 for x in late), comes_in_pictures=med(come), over_face=sec(runs([i in set(face_hits) or i - 1 in set(face_hits) for i in range(N)], 5)), over_body_s=round(len(set(body)) * 2 / FPS, 1), touching_the_edge=edge_hits[:12])
    # moments and joins, movement, colour
    L = [x["b"] - x["a"] for x in R]; join = []
    for e in edges:
        a, b = max(1, e - 14), min(N, e + 16); base = np.median(D[max(1, e - 40):min(N, e + 40)]); q = [i for i in range(a, b) if D[i] > max(4, 3 * base)]; join.append(q[-1] - q[0] + 1 if q else 0)
    hsv = V[::5, ::4, ::4].astype(float); mx, mn = hsv.max(3), hsv.min(3); sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0); lum = G[::5].mean((1, 2)); flat = hsv.reshape(len(hsv), -1, 3); q = (flat.reshape(-1, 3) // 64).astype(int) @ [16, 4, 1]; c = np.bincount(q, minlength=64); common = [(f"rgb {int(k // 16) * 64 + 32},{int(k // 4 % 4) * 64 + 32},{int(k % 4) * 64 + 32}", round(100 * c[k] / c.sum())) for k in c.argsort()[::-1][:5]]
    r["feeling"] = dict(length_s=round(len(V) / FPS, 2), moments=len(R), moment_middle_s=med(L), moment_shortest_longest_s=[round(min(L), 2), round(max(L), 2)], joins_pictures_middle=med(join), joins_pictures=join, change_per_picture_middle=med(D[1:]), change_per_picture_top10=round(float(np.percentile(D[1:], 90)), 2), calm_pictures_pct=round(100 * float((D[1:] < 1).mean())), brightness=round(float(lum.mean())), light_pictures_pct=round(100 * float((lum > 185).mean())), dark_pictures_pct=round(100 * float((lum < 50).mean())), colour_strength_pct=round(100 * float(sat.mean())), common_colours=common, blank_pictures=sec(runs([float(g.std()) < 7 for g in G], 2)))
    r["cuts_in_the_talk"] = sound_cuts(voice, json.load(open(cut, encoding="utf8")))
    import hearing as E; r["sound"] = E.numbers(n); c2 = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", film, "-f", "f32le", "-ac", "2", "-ar", "48000", "-"], capture_output=True, check=True).stdout, np.float32); r["sound"]["clipped"] = int((np.abs(c2) > .995).sum()); print("  sound", flush=True); json.dump(r, open(out, "w", encoding="utf8"), indent=1, ensure_ascii=False)     # kept before the listener is asked: he may stand in a long line
    if hearing: g = E.said(n); g.pop("times"); r["heard"] = g; print("  heard", flush=True)
    json.dump(r, open(out, "w", encoding="utf8"), indent=1, ensure_ascii=False); return r
# what is held against the Opus film: (name, where, how) "max": not more than Opus + room; "near": within the share of the Opus number
HOLD = [("Frozen stretches", "movement.still_runs", "max", 0), ("Pictures shown twice", "movement.doubled_pictures", "max", 0), ("One-picture flashes", "movement.one_picture_flash", "max", 0), ("Things popping in one picture", "movement.pops", "max", 2), ("Camera jerks", "movement.camera_jerks", "max", 3), ("Blank pictures (stretches)", "feeling.blank_pictures", "max", 1),
 ("Two faces at once", "speaker.two_faces", "max", 1), ("Outline trembles (1 = like himself)", "outline.tremble_middle", "max", .3), ("Outline jumps", "outline.jumps_over_30pct", "max", 3), ("Light ring round him", "outline.ring_lighter_than_behind_middle", "near", 1), ("Words over a face", "words.over_face", "max", 1), ("Words over his body, s", "words.over_body_s", "max", 3), ("Words at the edge", "words.touching_the_edge", "max", 1), ("Words code can read, %", "words.read_by_code_pct", "near", .15), ("Words late by over 1/3 s", "words.late_over_a_third_second", "max", 4),
 ("Loudness, LUFS", "sound.lufs", "abs", 1.5), ("Highest peak, dB", "sound.true_peak", "max", .5), ("Clipped samples", "sound.clipped", "max", 0), ("Silences over 1/4 s", "sound.silent_over_quarter_s", "max", 2), ("Voice over the rest, dB (worst tenth)", "sound.voice_over_rest_worst10", "abs", 4), ("Words heard differently", "heard.differences", "max", 2),
 ("Length, s", "feeling.length_s", "near", .15), ("Moments", "feeling.moments", "near", .25), ("Middle moment, s", "feeling.moment_middle_s", "near", .25), ("Shortest, longest moment, s", "feeling.moment_shortest_longest_s", "", 0), ("Speaker on screen, %", "speaker.on_screen_pct", "near", .25), ("Pictures take over, times", "speaker.away_times", "near", .3), ("...for, middle s", "speaker.away_middle_s", "near", .35), ("...longest, s", "speaker.away_longest_s", "near", .4), ("Face height, %", "speaker.face_height_middle_pct", "near", .25), ("Face smallest, largest, %", "speaker.face_height_smallest_largest_pct", "", 0),
 ("Stressed word height, %", "words.stressed_height_pct", "near", .3), ("Tallest stressed words (upper tenth), %", "words.stressed_tallest_pct", "near", .35), ("Running word height, %", "words.running_height_pct", "near", .25), ("Smallest running word, %", "words.running_smallest_pct", "near", .3), ("A word comes in, pictures", "words.comes_in_pictures", "near", .5), ("Word seen after the voice, s", "words.seen_after_voice_middle_s", "abs", .12),
 ("A join takes, pictures", "feeling.joins_pictures_middle", "near", .4), ("Change per picture, middle", "feeling.change_per_picture_middle", "near", .4), ("Change per picture, top tenth", "feeling.change_per_picture_top10", "near", .4), ("Nearly still pictures, %", "feeling.calm_pictures_pct", "abs", 15), ("Brightness", "feeling.brightness", "near", .2), ("Light pictures (paper), %", "feeling.light_pictures_pct", "abs", 12), ("Dark pictures, %", "feeling.dark_pictures_pct", "abs", 12), ("Colour strength, %", "feeling.colour_strength_pct", "near", .3)]
def get(r, p):
    for k in p.split("."): r = (r or {}).get(k)
    return r
def table(A, B=None):
    out = ["| | Opus | " + ("the other | holds |" if B else ""), "|---|---|" + ("---|---|" if B else "")]; bad = 0
    for name, p, how, room in HOLD:
        a, b = get(A, p), get(B, p) if B else None; cnt = lambda v: len(v) if isinstance(v, list) and how == "max" else v; x, y = cnt(a), cnt(b); ok = ""
        if B and how and isinstance(x, (int, float)) and isinstance(y, (int, float)): ok = {"max": y <= x + room, "near": abs(y - x) <= room * max(abs(x), 1), "abs": abs(y - x) <= room}[how]; bad += not ok; ok = "yes" if ok else "**no**"
        elif B and how: ok = "not measured"
        out.append(f"| {name} | {x} |" + (f" {y} | {ok} |" if B else ""))
    C = [a for a in A["cuts_in_the_talk"]]; f = lambda L: f"{sum(c['click'] > 1.5 for c in L)} / {sum(c['edge_before_db'] > -12 and c['edge_after_db'] > -12 for c in L)} / {sum(abs(c['room_step_db']) > 6 for c in L)} of {len(L)}"; out.append(f"| Talk cuts: click / speech on both sides / room tone steps over 6 dB | {f(C)} |" + (f" {f(B['cuts_in_the_talk'])} | |" if B else ""))
    for name, p in (("Seconds: words over a face", "words.over_face"), ("Seconds: words at the edge", "words.touching_the_edge"), ("Seconds: two faces", "speaker.two_faces"), ("Seconds: outline jumps", "outline.jumps_over_30pct"), ("Seconds: pops", "movement.pops"), ("Heard differently", "heard.differences"), ("Common colours", "feeling.common_colours")):
        g = lambda r: re.sub(r"[|]", "/", json.dumps(get(r, p), ensure_ascii=False))[:420]; out.append(f"| {name} | {g(A)} |" + (f" {g(B)} | |" if B else ""))
    return "\n".join(out) + (f"\n\n{bad} of {sum(bool(h[2]) for h in HOLD)} numbers do not hold." if B else "")
def newest(d):
    L = glob.glob(os.path.join(glob.escape(d), "films", "film v*.mp4")); return max(L, key=lambda f: int(re.findall(r"v(\d+)\.mp4", f)[0])) if L else os.path.join(d, "films", "before the note.mp4")
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); p = argparse.ArgumentParser(); p.add_argument("video"); p.add_argument("other", nargs="?")
    for k in ("plan", "words", "voice", "cut"): p.add_argument("--" + k)
    p.add_argument("--no-hearing", action="store_true"); p.add_argument("--again", action="store_true"); a = p.parse_args(); base = os.path.join("cache", "talk short", a.video); d = os.path.join(base, "maker"); cap = os.path.join("research", "inside the app", "talk", "capture", a.video, "plan.md")
    voice = next(f for f in (os.path.join(d, "voice.wav"),) if os.path.isfile(f)); own = dict(plan=cap, words=os.path.join(d, "words.json"), voice=voice, cut=os.path.join(base, "editor", "cut.json")); own["plan"] = a.plan if a.plan and not a.other else own["plan"]
    A = look(newest(d), **own, hearing=not a.no_hearing, again=a.again); B = look(a.other, **{k: getattr(a, k) or own[k] for k in own}, hearing=not a.no_hearing, again=a.again) if a.other else None
    t = f"Opus: `{A['film']}`" + (f"\nOther: `{a.other}`" if a.other else "") + "\n\n" + table(A, B); os.makedirs(os.path.join(HERE, "data"), exist_ok=True); open(os.path.join(HERE, "data", f"table {a.video}{' against ' + re.sub(r'[^A-Za-z0-9 ]', '_', os.path.basename(a.other)) if a.other else ''}.md"), "w", encoding="utf8").write(t + "\n"); json.dump(A, open(os.path.join(HERE, "data", f"opus {a.video}.json"), "w", encoding="utf8"), indent=1, ensure_ascii=False); print(t)
