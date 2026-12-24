# free, no model, no browser: every fault type is found in a made-up trace that holds it, and not in a clean one.   python test_stage.py
import sys; sys.path[:0] = ["research/night of roles/the stage"]
import stage_checks as C
def word(txt, s=1, b=(200, 300, 800, 420), col=(0, 0, 0), i=None, a=1.0, vis=1.0, seen=9000, src="type"): return {"txt": txt, "full": txt, "s": s, "i": i, "tid": txt, "src": src, "b": list(b), "a": a, "vis": vis, "col": list(col), "seen": seen}
def film(make, n=80, words=(), screens=()):
    F = []
    for k in range(n):
        t = k / 10; f = {"t": t, "words": [], "pic": None, "names": {}, "used": .4, "ext": [0, 0, 1, 1], "chg": .05}; make(t, f); F.append(f)
    return {"w": 1080, "h": 1920, "words": [dict(zip(("w", "s", "e"), x)) for x in words], "screens": [{"n": i + 1, "t0": a, "t1": b} for i, (a, b) in enumerate(screens)], "frames": F}
def has(kind, make, **k): return len(C.check(film(make, **k))[kind]) > 0
ok = bad = 0
def t(name, v):
    global ok, bad
    ok += bool(v); bad += not v; print("passed " if v else "FAILED ", name)
def paint(f, *w): f["words"] = list(w)
t("a clean film has no fault", not any(C.check(film(lambda t, f: paint(f, word("HONEY", i=0)), words=[("Honey", 0.0, 8)])).values()))
t("empty", has("EMPTY", lambda t, f: f.update(used=.03, ext=[.4, .4, .6, .6]) if 2 < t < 4 else None))
t("blank", has("BLANK", lambda t, f: f.update(used=0, ext=None) if 2 < t < 3 else None))
t("stands still", has("STILL", lambda t, f: f.update(chg=0.0) if 2 < t < 6 else None))
t("the drawing stands still while words change", has("STILL", lambda t, f: f.update(pic={"b": [0, 0, 900, 900], "h": "x" if 1 < t < 6 else str(t)})))
t("two 'thick' (a dark copy behind a red one)", has("DOUBLE", lambda t, f: paint(f, word("THICK", col=(220, 30, 20)), word("THICK", b=(200, 345, 800, 465), col=(0, 0, 0), seen=3000, src="label")), words=[("thick", 1, 2)]))
t("a word said twice is not a double", not has("DOUBLE", lambda t, f: paint(f, word("DOWN"), word("DOWN", b=(200, 600, 800, 720))), words=[("down", 1.0, 1.3), ("down", 1.4, 1.8)], n=25))
t("before it is heard", has("TIMING", lambda t, f: paint(f, word("JAR", i=0)) if t > 1 else None, words=[("jar", 4.0, 4.3)]))
t("gone too soon", has("TIMING", lambda t, f: paint(f, word("JAR", i=0)) if 2.0 <= t < 2.2 else None, words=[("jar", 2.0, 2.1)]))
t("leftover", has("LEFTOVER", lambda t, f: paint(f, word("OLD", s=1), word("NEW", s=2, b=(200, 900, 800, 1000))) if 3 < t < 4 else None))
t("lone little word", has("LONE", lambda t, f: paint(f, word("BUT", b=(100, 700, 260, 790))) if t < 1 else paint(f, word("HONEY"))))
t("tiny", has("TINY", lambda t, f: paint(f, word("20%", b=(100, 100, 160, 130)))))
t("covered", has("OVER", lambda t, f: paint(f, word("COINS", vis=.5))))
t("cut by the edge", has("CUT", lambda t, f: paint(f, word("TALLEST", b=(800, 300, 1400, 420)))))
import json, os, tempfile
P = tempfile.mktemp(); json.dump({"drawings": [{"name": "jar", "states": [{"name": "empty"}, {"name": "full"}], "goes": [[1, 0], [0, 1]]}]}, open(P, "w"))
o = C.check(film(lambda t, f: (paint(f, word("IT", i=1)), f.update(names={"jar": 1 if t < 2 else 0})), words=[("full", .5, 1), ("fill", 2, 2.4), ("it", 2.5, 3)]), P)
t("a jar that empties on 'fill'", any("turns 'empty'" in w for _, _, w in o["STATE"])); os.remove(P)
a = film(lambda t, f: paint(f, word("BIG", s=1, i=0), word("JAR", s=2, i=1, b=(200, 900, 800, 1000))), words=[("big", 0, 1), ("jar", 1, 2)])
b = film(lambda t, f: paint(f, word("BIG", s=1, i=0, b=(150, 280, 850, 460))), words=[("big", 0, 1), ("jar", 1, 2)])
ch, un = C.diff(a, b, screens=(1,)); t("a fix that takes something else away is named", any(c[1] == "jar" for c in un))
print(f"{ok} passed, {bad} failed")
