# PROVES THE CHECK: makes good films and films that are broken on purpose, and looks whether check.py says so. One line for each case.
#   python test_check.py [word of a case ...]        (the films lie in raw-work\kit\test, never in the app; about five minutes)
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
import make, check, captions as CP
B, T = os.path.join(BIG, "base").replace("\\", "/"), os.path.join(BIG, "test").replace("\\", "/"); hush = lambda *_: None
LISS = {"look": "clean", "turns": [], "moves": [{"do": "push", "from": "So we're gonna", "to": "today"}, {"do": "punch", "from": "Free car", "to": "parking"}]}
FIONA = {"look": "raw", "turns": [], "captions": {"avoid": [[.2, .65, .82, .75, 0, 8]]}, "moves": [{"do": "punch", "from": "I don't want to waste"}, {"do": "jolt", "from": "beds"}]}
WAYNE = {"look": "playful", "turns": [], "captions": {"avoid": [[0, .12, 1, .28]]}, "moves": [{"do": "punch", "from": w} for w in ("£1.73", "£1.99", "take the diesel", "call that")]}
def film(name, base, edit, a, b, change=None): M = make.Maker(f"{B}/{base}.mp4" if "/" not in base else base, edit, hush); change and change(M); M.film(f"{T}/{name}.mp4", a, b); return f"{T}/{name}.mp4"
def broken(name, good, paint=None, log=(), snd=None):
    """the good film with something spoiled: paint(picture, frame) -> picture"""
    out = f"{T}/{name}.mp4"; x = sound(good, SR, 2).copy(); snd and snd(x); wav(out + ".wav", x)
    with Film(out, sound=out + ".wav", crf=18) as o:
        for f, a in enumerate(frames(good, W, H)): o.add(paint(a.copy(), f) if paint else a)
    os.remove(out + ".wav"); p = load(good[:-4] + ".places.json"); p["log"] += list(log); save(out[:-4] + ".places.json", p); return out
def card(box, f0, f1):
    def paint(a, f):
        if f0 <= f < f1: cv2.rectangle(a, tuple(box[:2]), tuple(box[2:]), (60, 160, 90), -1); cv2.putText(a, "8p", (box[0] + 30, box[1] + 130), 0, 4, (255, 255, 255), 10)
        return a
    return paint
def row(box, f0, f1): return {"what": "thing", "kind": "card", "f0": f0, "f1": f1, "from": f0 / FPS, "to": f1 / FPS, "box": box, "mode": "over", "words": ""}
class Held:
    """the picture stands from f0 to f1"""
    def __init__(s, f0, f1): s.f0, s.f1, s.a = f0, f1, None
    def __call__(s, a, f):
        if f == s.f0: s.a = a.copy()
        return s.a.copy() if s.f0 <= f < s.f1 else a
def cut_word():
    """a base film in which 0.2 s are taken out of the middle of the word that is said loudest"""
    d = load(f"{B}/liss0.json"); n = 270; W_ = [w for w in d["words"] if w["e"] < n / FPS - 1.2 and w["s"] > 1 and w["e"] - w["s"] > .34]; x = sound(f"{B}/liss0.mp4", SR, 2)[:n * SR // FPS]; gone = 6; w = max(W_, key=lambda w: w["db"]); k = round((w["s"] + w["e"]) / 2 * FPS) - 3; out = f"{T}/cut_base.mp4"; q = lambda f: f * SR // FPS; wav(out + ".wav", np.concatenate([x[:q(k)], x[q(k + gone):]]))
    with Film(out, sound=out + ".wav", crf=16) as o: [o.add(a) for f, a in enumerate(frames(f"{B}/liss0.mp4", W, H, n=n)) if not k <= f < k + gone]
    os.remove(out + ".wav"); t = lambda s: round(s if s * FPS < k else max(k / FPS, s - gone / FPS), 3); save(out[:-4] + ".json", {**d, "n": n - gone, "long": (n - gone) / FPS, "words": [{**w, "s": t(w["s"]), "e": t(w["e"])} for w in d["words"] if w["e"] < n / FPS], "face": d["face"][:k] + d["face"][k + gone:n], "joins": [j if j["f"] < k else {**j, "f": j["f"] - gone} for j in d["joins"] if j["f"] < n] + [{"f": k, "kind": "jump", "gone": .2, "why": "", "clean": True, "db": [0, 0]}]}); d = load(out[:-4] + ".json"); d["joins"].sort(key=lambda j: j["f"]); save(out[:-4] + ".json", d); print(f"        (cut inside \"{w['w']}\" at {k / FPS:.2f} s; its joins are called clean on purpose)"); return out
def lower(M):
    for q, r in zip(M.caps.G, M.caps.rows): d = 1690 - q.y; q.y += d; r["box"][1] += d; r["box"][3] += d; r["word_boxes"] = [[b[0], b[1] + d, b[2], b[3] + d] for b in r["word_boxes"]]
def small(M):
    was = CP.LEAST; CP.LEAST = 20
    try: M.show.log[:] = [r for r in M.show.log if r["what"] != "caption"]; M.caps = CP.Captions(M.show, {"size": 28}, [])
    finally: CP.LEAST = was
def cases():
    os.makedirs(T, exist_ok=True); g = film("good liss", "liss0", LISS, 0, 9); L = load(f"{B}/liss0.json")["face"]; b = union([x for x in L[60:120] if x]); on = [int(b[0]) + 20, int(b[1]) + 60, int(b[2]) - 20, int(b[3]) - 40]; far = [100, 300, 400, 500]
    yield "a good film, clean look", g, None, None
    yield "a good film, raw look, dark", film("good fiona", "fiona0", FIONA, 0, 14), None, None
    yield "a good film, playful look, bright", film("good wayne", "wayne0", WAYNE, 13.5, 22), None, None
    yield "a thing on the face", broken("on the face", g, card(on, 60, 120), [row(on, 60, 120)]), "face", "card|raw film shows a face"
    yield "a thing on half the face", broken("on half the face", g, card([on[0], (on[1] + on[3]) // 2, on[2], on[3]], 60, 120), [row([on[0], (on[1] + on[3]) // 2, on[2], on[3]], 60, 120)]), "face", "card"
    yield "a thing on the face, the log says it lies elsewhere", broken("log is wrong", g, card(on, 60, 120), [row(far, 60, 120)]), "face", "raw film shows a face"
    yield "a picture that stands for 1 s", broken("frozen", g, Held(140, 170)), "picture", "stands still"
    yield "a black stretch of 0.6 s", broken("black", g, lambda a, f: a * 0 if 150 <= f < 168 else a), "picture", "black"
    yield "an empty stretch of 0.6 s", broken("empty", g, lambda a, f: np.full_like(a, 200) if 150 <= f < 168 else a), "picture", "nearly empty"
    yield "captions under the app's own buttons", film("out of safe", "liss0", LISS, 0, 9, lower), "captions", "out of the safe area"
    yield "pale letters on a pale ground", film("low contrast", "wayne0", {**WAYNE, "look": "clean", "adjust": {"captions": {"ground": "none", "edge": 0, "stress": "none", "unspoken": "full"}, "colours": {"text": "#C9CCD0"}}, "captions": {**WAYNE["captions"], "guard": False}}, 13.5, 22), "captions", "hard to read"
    yield "letters that are too small", film("small", "liss0", LISS, 0, 9, small), "captions", "is small"
    yield "a cut inside a word", film("cut word", cut_word(), LISS, 0, 8.5), "sound", "cuts into the word"
    yield "a busy raw film", film("busy", "fiona0", {**FIONA, "moves": [{"do": d, "from": w, "hold": .2} for d, w in zip(["punch", "jolt"] * 6, ("think", "water", "stream", "wash my pan", "because", "morning", "want", "drinking", "dishes", "going to get some water", "upstairs", "beds"))]}, 0, 14), "movement", "too busy"
    yield "a film in which nothing happens", film("nothing", "wayne0", {**WAYNE, "look": "raw", "moves": []}, 13.8, 25.8), "movement", "NOTHING happens"
    yield "1.5 s without sound", broken("silent", g, None, (), lambda x: x[4 * SR:int(5.5 * SR)].fill(0)), "sound", "silence"
if __name__ == "__main__":
    only = sys.argv[1:]; bad = 0
    for name, f, about, words in cases():
        if only and not any(o in name for o in only): continue
        L = check.check(f, tell=hush); hit = [q for q in L if q["about"] == about and q["verdict"] != "ok" and re.search(words, q["says"])] if about else []; wrong = [q for q in L if q["verdict"] == "FAULT" and q["about"] != about]; ok = bool(hit) and (hit[0]["verdict"] == "FAULT" or about == "sound") if about else not wrong; bad += not ok
        print(f"{'ok ' if ok else 'BAD'} {name}: " + (f"{hit[0]['verdict']}: {hit[0]['says']}" if hit else "nothing found" if about else "no fault, " + f"{sum(q['verdict'] == 'LOOK AT' for q in L)} to look at") + ("  | OTHER FAULTS: " + "; ".join(q["says"] for q in wrong) if wrong else ""), flush=True)
    print("all as it should be" if not bad else f"{bad} cases not as they should be"); sys.exit(bool(bad))
