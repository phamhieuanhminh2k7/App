# THE FILM: base film (cut.py) + edit.json + a look -> the finished short, the log of places, a sheet.
#   python make.py check base.mp4 edit.json                       is everything possible? nothing is drawn (seconds)
#   python make.py look  base.mp4 edit.json out.png [word ...]    stills of every move, thing and turn (or of these words / seconds)
#   python make.py film  base.mp4 edit.json out.mp4 [from to]     the film (or only these seconds)
# edit.json: {"look": "raw" | "clean" | "playful" | "calm" | own file, "adjust": {changes of single settings of the look},
#             "moves": [...] (moves.py), "things": [...] (things.py), "turns": "auto" | [{"at": "word after the join" or second, "do": kind}], "lasting": {...} (lasting.py: what grows under the picture), "captions": true | false | {"place": ..., "fix": {"heard": "right"}}}
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
import moves as MV
try: import things as TH
except ImportError as e: TH = None; print("things.py:", e)
try: import turns as TU
except ImportError as e: TU = None; print("turns.py:", e)
try: import captions as CP
except ImportError as e: CP = None; print("captions.py:", e)
import lasting as LA
import steps as ST

class Person:
    """where the person is in the base picture: made when first asked for a frame, kept"""
    def __init__(s, base): s.base, s.seg, s.kept, s.at = base, None, {}, None
    def of(s, bgr, f):
        if f in s.kept: return s.kept[f]
        if s.seg is None: import see; s.seg = see.finder("person")
        import see; sm = cv2.resize(bgr, (W // 2, H // 2), interpolation=cv2.INTER_AREA); m = np.asarray(s.seg.segment(see.picture(sm)).confidence_masks[0].numpy_view(), np.float32).squeeze(); m = cv2.GaussianBlur(cv2.resize(m, (W, H)), (0, 0), 2); m = np.clip((m - .35) / .35, 0, 1)
        if f - 1 in s.kept and s.kept[f - 1].shape == m.shape: m = .65 * m + .35 * s.kept[f - 1]
        s.kept = {f: m}; return m
class Maker:
    def __init__(s, base, edit, tell=print):
        s.e = edit; L = look(edit.get("look", "raw"), edit.get("adjust")); s.show = S = Show(base, L); s.L, s.base, s.tell, s.wrong = L, base, tell, []; s.moves, s.things, s.turns, s.caps = S.moves, [], [], None; s.person = Person(base); cf = edit.get("captions", True); s.fix(cf.get("fix") if isinstance(cf, dict) else None)
        def each(rows, make, name):
            for k, it in enumerate(rows or []):
                try: yield k, make(k, it)
                except Wrong as e: s.wrong.append(str(e))
                except (KeyError, TypeError, ValueError) as e: s.wrong.append(f"{name} {k + 1} {json.dumps(it, ensure_ascii=False)[:120]}: {type(e).__name__} {e}")
        def move(k, it):
            if it.get("do") not in MV.MOVES: raise Wrong(f"move {k + 1}: there is no \"{it.get('do')}\"; there are: {', '.join(MV.MOVES)}" + ("; speed is done by cut.py" if it.get("do") == "speed" else ""))
            return MV.MOVES[it["do"]](S, it, k)
        def thing(k, it):
            if not TH or it.get("thing") not in TH.THINGS: raise Wrong(f"thing {k + 1}: there is no \"{it.get('thing')}\"; there are: {', '.join(TH.THINGS) if TH else 'none'}")
            return TH.THINGS[it["thing"]](S, it, k)
        for _, m in each(sorted(edit.get("moves") or [], key=lambda m: m.get("do") in ("freeze", "split", "dim")), move, "move"): s.moves.append(m)
        for _, t in each(edit.get("things"), thing, "thing"): s.things.append(t)
        ins = sorted([t for t in s.things if t.mode == "insert"], key=lambda t: t.f0)
        for a, b in zip(ins, ins[1:]):
            if b.f0 < a.f1: s.wrong.append(f"two inserts want {b.f0 / FPS:.1f} s: \"{a.it.get('from')}\" and \"{b.it.get('from')}\"")
        if TU and edit.get("turns", "auto"):
            try: s.turns = TU.plan(S, edit.get("turns", "auto"), ins)
            except Wrong as e: s.wrong.append(str(e))
        s.last = None
        if edit.get("lasting"):                                                # before the captions: they keep out of its room
            try: s.last = (ST.Steps if edit["lasting"].get("show") == "steps" else LA.Lasting)(S, edit["lasting"], s.bare)
            except Wrong as e: s.wrong.append(str(e))
        if CP and cf:
            try: s.caps = CP.Captions(S, cf if isinstance(cf, dict) else {}, s.things)
            except Wrong as e: s.wrong.append(str(e))
        s.S = S; s.ins = ins; s.tails = {}
    def fix(s, fix):
        for a, b in (fix or {}).items():
            for w in s.show.words:
                if plain(w["w"]) == plain(a): t = re.search(r"[.,!?;:]+$", w["w"]); w["w"] = b + (t[0] if t and b and b[-1] not in ".,!?" else "")
    def bare(s, f):
        """the footage at one frame, with its camera moves and nothing laid on it"""
        for b in frames(s.base, W, H, start=max(0, f / FPS - .004), n=1): return s.laid(b, f)
        raise Wrong(f"there is no picture at {f / FPS:.2f} s")
    def laid(s, a, f):
        """the base picture as the camera moves lay it"""
        z, x, y, dx, dy, tr = s.show.matrix(f)
        if z == 1 and not dx and not dy and not tr: return s.stand(a.copy(), f)
        M = cv2.getRotationMatrix2D((x, y), tr, z); M[:, 2] += (W / 2 - x + dx, H / 2 - y + dy); return s.stand(cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR if z < 1.15 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), f)
    def stand(s, a, f):
        """a wide film stands as a window on a ground of the look: torn cardboard | a dark sheet with a thin line | a bright field with a wavy white rim | a soft fall into the look's dark tone"""
        B = s.show.d.get("bars")
        if B: a[:B[0]] = a[B[1]:] = colour(s.L, B[2])[::-1]; return a             # a move goes on between the bars, never over them
        y0 = s.show.d.get("window")
        if not y0: return a
        if not hasattr(s, "ground"):
            K = s.L["surface"]["kind"]; r = np.random.default_rng(5); c = lambda n: np.array(colour(s.L, n)[::-1], np.float32); x = np.arange(W); hg = H - y0 + 60; g = np.zeros((hg, W, 3), np.float32); yy = np.arange(hg)[:, None]
            if K == "tape":
                n = cv2.GaussianBlur(r.normal(0, 1, (hg, W)).astype(np.float32), (0, 0), 1.2) * 9 + cv2.GaussianBlur(r.normal(0, 1, (hg, W)).astype(np.float32), (41, 3), 0) * 14; g[:] = np.array([98, 139, 176], np.float32) * .92; g += n[..., None]; e = 30 + np.interp(x, np.arange(0, W + 40, 14), np.cumsum(r.normal(0, 3.2, len(np.arange(0, W + 40, 14)))) * .5 + r.normal(0, 4, len(np.arange(0, W + 40, 14)))); lip = 13 + 5 * np.sin(x / 37.) + np.interp(x, np.arange(0, W + 30, 9), r.normal(0, 3, len(np.arange(0, W + 30, 9)))); m = np.clip(yy - e, 0, 1); w_ = np.clip(e + lip - yy, 0, 1)[..., None]; g = g * (1 - w_) + np.array([196, 222, 236], np.float32) * w_
            elif K == "sticker": g[:] = c("second"); d = ((x[None] % 90 - 45) ** 2 + ((yy + (x[None] // 90 % 2) * 45) % 90 - 45) ** 2) < 13 ** 2; g[d] = g[d] * .55 + 255 * .45; e = 30 + 13 * np.sin(x / W * 6.283 * 6); m = np.clip(yy - e, 0, 1); w_ = np.clip(e + 17 - yy, 0, 1)[..., None]; g = g * (1 - w_) + 255 * w_
            elif K == "card": g[:] = c("edge"); m = np.repeat(np.clip(yy - 56, 0, 1), W, 1).astype(np.float32); g[60:64] = c("accent")
            elif s.L["surface"].get("window") == "line": g[:] = c("edge"); m = np.repeat(np.clip(yy - 56, 0, 1), W, 1).astype(np.float32); g[57:61] = c("text")
            else: g[:] = c("edge"); m = np.repeat(np.clip((yy - 0) / 60., 0, 1), W, 1).astype(np.float32); m = m * m * (3 - 2 * m)
            s.ground = (y0 - 60, np.clip(g, 0, 255), m[..., None].astype(np.float32))
        y, g, m = s.ground; q = a[y:]; q[:60] = (q[:60] * (1 - m[:60]) + g[:60] * m[:60]).astype(np.uint8); q[60:] = g[60:]; return a
    def tail(s, k, side, i):
        """the pictures beyond a cut: side 0 = after the outgoing one, 1 = before the incoming one; i 0..11"""
        if k not in s.tails:
            s.tails = {q: v for q, v in s.tails.items() if q == k - 1}; f = s.base[:-4] + ".tails.mp4"; s.tails[k] = [a.copy() for a in frames(f, W, H, start=max(0, k * 24 - .4) / FPS if k else 0, n=24)] if os.path.isfile(f) else []
        T = s.tails[k]; return T[min(len(T) - 1, side * 12 + clampi(i, 0, 11))] if T else None
    def footage(s, base, f):
        """the footage at frame f with camera moves and the paints; a move may ask for a picture that stands"""
        g = f; still = next((m for m in s.moves if m.f0 <= f < m.f1 and hasattr(m, "pick")), None)
        if still:
            g = still.pick(f)
            if still.pic is None:
                if still.m == "cut out": m = s.person.of(base, f); still.seg = cv2.warpAffine(m, *s.matrix_of(g))
                s.held = base.copy()
            base = s.held if still.pic is None else base
        a = s.laid(base, g)
        for m in s.moves:
            if m.paints and m.f0 <= f < m.f1: a = m.paint(a, f)
        return a
    def matrix_of(s, f): z, x, y, dx, dy, tr = s.show.matrix(f); M = cv2.getRotationMatrix2D((x, y), tr, z); M[:, 2] += (W / 2 - x + dx, H / 2 - y + dy); return M, (W, H)
    def picture(s, base, f):
        S = s.show; a = s.footage(base, f)
        for t in s.turns:                                                      # a turn between two takes: both sides keep moving
            if t.what == "join" and t.f0 <= f < t.f1:
                if f < t.cut: B = s.tail(t.join, 1, 12 - (t.cut - f)); a = t.draw(a, s.laid(B, t.cut) if B is not None else a, f)
                else: A = s.tail(t.join, 0, f - t.cut); a = t.draw(s.laid(A, t.cut - 1) if A is not None else a, a, f)
        if s.last: s.last.draw(a, f)                                           # after the turns: it does not melt with the pictures above it
        now = [t for t in s.things if t.f0 <= f < t.f1 and t.mode in ("over", "behind")]
        for t in sorted(now, key=lambda t: t.mode != "behind"):
            m = 1 - cv2.warpAffine(s.person.of(base, f), *s.matrix_of(f)) if t.mode == "behind" else None; t.draw(a, f, m)
        for t in s.ins:
            En, Le = (next((u for u in s.turns if u.what == w and u.thing is t), None) for w in ("insert", "leave")); f0, f1 = (En.f0 if En else t.f0), (Le.f1 if Le else t.f1)
            if f0 <= f < f1:
                p = t.picture(clampi(f, t.f0, t.f1 - 1))
                if p.shape != (H, W, 3): raise Wrong(f"the insert {t.it['thing']} gave a picture of {p.shape}")
                a = En.draw(a, p, f) if En and f < En.f1 else Le.draw(p, a, f) if Le and f >= Le.f0 else p.copy()
        if s.caps: s.caps.draw(a, f)
        return s.finish(a, f)
    def finish(s, a, f):
        q = s.L["finish"]
        if q["contrast"] != 1 or q["saturation"] != 1:
            if not hasattr(s, "lut"): x = np.arange(256, dtype=np.float32); s.lut = np.clip((x - 118) * q["contrast"] + 118, 0, 255).astype(np.uint8)
            if q["contrast"] != 1: a = cv2.LUT(a, s.lut)
            if q["saturation"] != 1: g = cv2.cvtColor(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); a = cv2.addWeighted(a, q["saturation"], g, 1 - q["saturation"], 0)
        if q["vignette"]:
            if not hasattr(s, "vig"): y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; s.vig = (1 - q["vignette"] * np.clip((x * x + y * y) - .5, 0, 1.5)).astype(np.float32)[..., None]
            a = (a * s.vig).astype(np.uint8)
        if q["grain"]:
            if not hasattr(s, "gr"): r = np.random.default_rng(1); s.gr = [cv2.GaussianBlur(r.normal(0, 255 * q["grain"], (H, W)).astype(np.float32), (0, 0), .8)[..., None] for _ in range(4)]
            a = np.clip(a + s.gr[f // 2 % 4], 0, 255).astype(np.uint8)
        return a
    def log(s):
        R = sorted(s.show.log, key=lambda r: (r["f0"], r["what"])); return "LOG OF PLACES (from, to, what, box x0 y0 x1 y1 of 1080 x 1920, words under it)\n" + "\n".join(f"{r['from']:6.2f} to {r['to']:6.2f}  {r['what']}: {r['kind']}" + (f" ({r['mode']})" if r.get("mode") else "") + (f"  [{' '.join(map(str, r['box']))}]" if r["box"] else "") + (f"  \"{r['words']}\"" if r.get("words") else "") + (f"  trembling {r['trembling'][0]} -> {r['trembling'][1]}" if r.get("trembling") else "") for r in R) + "\n"
    def stop(s):
        if s.wrong: raise Wrong("\n  ".join([f"{len(s.wrong)} rows cannot be done:"] + s.wrong))
    def film(s, out, t0=None, t1=None):
        import time; s.stop(); f0, f1 = round((t0 or 0) * FPS), min(s.show.n, round(t1 * FPS)) if t1 else s.show.n; w = out + ".wav"; wav(w, sound(s.base, SR, 2)[int(f0 / FPS * SR):int(f1 / FPS * SR)]); t = time.time()
        with Film(out, sound=w, crf=18) as o:
            for i, b in enumerate(frames(s.base, W, H, start=max(0, f0 / FPS - .004), n=f1 - f0)):
                o.add(s.picture(b, f0 + i))
                if i % 300 == 299: s.tell(f"{(f0 + i + 1) / FPS:.0f} of {f1 / FPS:.0f} s, {(i + 1) / (time.time() - t):.1f} pictures a second")
        os.remove(w); save(out[:-4] + ".places.json", {"log": s.show.log, "look": s.L, "n": f1 - f0, "first": f0, "base": os.path.abspath(s.base).replace("\\", "/"), "captions": getattr(s.caps, "rows", None), "turns": [{"f0": u.f0, "f1": u.f1, "cut": u.cut, "kind": u.kind, "what": u.what} for u in s.turns]})
        with open(out[:-4] + ".places.txt", "w", encoding="utf-8") as h: h.write(s.log())
        P = list(frames(out, 270, 480, fps=1)); sheet(P, [f"{k + (t0 or 0):.0f} s" for k in range(len(P))], out[:-4] + ".sheet.jpg", 10, 180); s.tell(f"DONE {out}: {(f1 - f0) / FPS:.1f} s, drawn in {time.time() - t:.0f} s; sheet and log beside it")
    def stills(s, F, png, names=None, across=6, wide=300):
        """pictures of single frames; drawn from two frames before, so that what remembers the frame before is right"""
        P, N = [], []
        for k, f in enumerate(F):
            f = clampi(f, 0, s.show.n - 1); a = None
            for i, b in enumerate(frames(s.base, W, H, start=max(0, f / FPS - .004), n=1)): a = s.picture(b, f)
            if a is not None: P.append(a); N.append(names[k] if names else f"{f / FPS:.2f} s")
        return sheet(P, N, png, across, wide)
    def moments(s):
        R = []
        for r in s.show.log:
            if r["what"] in ("caption", "lasting"): continue
            n = r["f1"] - r["f0"]; R += [(r["f0"] + min(3, n // 3), r["kind"] + " in"), (r["f0"] + n // 2, r["kind"]), (r["f1"] - 2, r["kind"] + " end")] if n > 24 else [(r["f0"] + n // 2, r["kind"])]
        R += [(u.f0 + round((u.f1 - u.f0) * q), f"{u.kind} {i}") for u in s.turns if u.f1 - u.f0 > 1 for i, q in enumerate((.25, .5, .75), 1)]; return sorted(dict((f, (f, n)) for f, n in R).values())
def main(a):
    if len(a) < 3 or a[0] not in ("check", "look", "film"): print(open(__file__, encoding="utf-8").read().split("\nimport")[0]); return
    M = Maker(a[1], load(a[2])); print(M.log())
    if a[0] == "check": M.stop(); print("everything can be done")
    elif a[0] == "look":
        [print("WRONG:", w) for w in M.wrong]; Q = M.moments()
        if len(a) > 4: Q = [(round(float(x) * FPS) if re.fullmatch(r"[\d.]+", x) else M.show.at(find(M.show.words, x) or 0) + 3, x) for x in a[4:]]
        print(M.stills([q[0] for q in Q], a[3], [f"{q[0] / FPS:.2f} {q[1]}" for q in Q]))
    else: M.film(a[3], *map(float, a[4:6]))
if __name__ == "__main__":
    try: main(sys.argv[1:])
    except Wrong as e: print("WRONG:", e); sys.exit(1)
