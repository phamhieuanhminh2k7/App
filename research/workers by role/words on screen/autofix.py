# the faults that are arithmetic, repaired by code with no model:  python autofix.py   (on every run's joined score, writes score_codefix.json)
import json, glob, os, re, copy, sys
from check import check, KEY, K
SCREEN = "lines enter ground text align zone gap acts marks shapes camera creep paint over note place poster".split()
LINE = "say show row size font colour align in xy turn gap case at id track h w n lit cols over from to format until r ease crop painted weight".split()
plain = lambda w: K.plain(w)
def tidy(q, weight):
    q = {k: v for k, v in q.items() if k in SCREEN}
    e = q.get("enter"); how = e.get("how") if isinstance(e, dict) else e
    if how in ("push", "turn"): q["enter"] = "cut"                                  # these two show the first word 9 frames before it is spoken
    lines = [{k: v for k, v in (l if isinstance(l, dict) else {"say": l}).items() if k in LINE} for l in q["lines"]]
    if not any(plain(t) in KEY for l in lines for t in l.get("say", "").split()): q["lines"] = lines; return q
    out = []
    for l in lines:                                                                # every big word gets a line of its own
        if "say" not in l: out.append(l); continue
        run = []
        for t in l["say"].split():
            if plain(t) in KEY:
                if run: out.append({**l, "say": " ".join(run)}); run = []
                out.append({**l, "say": "*" + t.strip("*") + "*", "key": True})
            else: run.append(t)
        if run: out.append({**l, "say": " ".join(run)})
    for l in out:
        key = l.pop("key", False); l.pop("size", None); l.pop("xy", None)
        if "say" in l:
            if not key: l["say"] = l["say"].replace("*", ""); l["weight"] = weight
            else: l["weight"] = 2.3
        if "row" in l: l["h"] = min(l.get("h", 200), 140)
    q["lines"] = out; q["poster"] = True
    return q
def lum(h):
    h = h.lstrip("#"); return sum(k * (v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4) for k, v in zip((.2126, .7152, .0722), [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]))
def con(a, b): return (max(lum(a), lum(b)) + .05) / (min(lum(a), lum(b)) + .05)
def readable(sc, screens):
    """on the screens code named: plain words take black or white, stressed words the accent only if it reads"""
    look = sc.setdefault("look", {}); C = {"paper": "#F2EEE6", "ink": "#16161A", "accent": "#E5391C", **(look.get("colours") or {})}; C.update(fixwhite="#FFFFFF", fixblack="#0A0A0A", fixgold="#FFD84A"); look["colours"] = C
    for n in screens:
        q = sc["screens"][n - 1]; g = q.get("ground", look.get("ground", "paper")); g = C.get(g, g)
        plain_ = max(("fixwhite", "fixblack"), key=lambda c: con(C[c], g)); q["text"] = plain_
        for l in q["lines"]:
            if "say" not in l: continue
            want = l.get("colour") or ("accent" if "*" in l["say"] else plain_)
            if con(C.get(want, want), g) < 4.5: l["colour"] = max(("fixgold", plain_), key=lambda c: con(C[c], g) + (2 if "*" in l["say"] and c == "fixgold" and con(C[c], g) >= 4.5 else 0))
    return sc
def calm(sc, screens):
    """an act that resizes or turns a word can push it out: on the named screens it becomes a punch, a shake or an underline, whichever neither neighbour uses"""
    from check import move_of
    for n in screens:
        S = sc["screens"]; q = S[n - 1]; q.pop("camera", None); words = [l["say"] for l in q["lines"] if isinstance(l, dict) and "say" in l]
        if not q.get("poster"): q["poster"] = True
        if not any(a.get("do") in ("grow", "stretch", "lean", "lift", "move", "press", "shrink", "repeat", "split", "scatter", "fall") for a in q.get("acts") or []): continue
        w = next((t for l in words for t in l.split() if "*" in t), words[-1].split()[-1]).strip("*")
        near = {move_of(S[i]) for i in (n - 2, n) if 0 <= i < len(S)}
        for kind, what in (("acts", "punch"), ("acts", "shake"), ("marks", "underline"), ("marks", "box")):
            if f"{kind} {what}" not in near: q["acts"], q["marks"] = [], []; q[kind] = [{"do": what, "of": w}]; break
    return sc
def fix(score):
    best = None
    for weight in (.8, .55, .35):
        sc = copy.deepcopy(score); sc["screens"] = [tidy(q, weight) for q in sc["screens"]]
        yield sc
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); table = {}
    for d in sorted(glob.glob("wave1/*/result.json")):
        d = os.path.dirname(d).replace("\\", "/"); base = json.load(open(d + "/score_made.json", encoding="utf-8")); base.update(title="coins", times="times.json")
        tries = []
        for sc in fix(base):
            json.dump(sc, open(d + "/score_codefix.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); F = check(d + "/score_codefix.json"); tries.append((any(f["type"] == "does not build" for f in F), len(F), len(tries), sc, F))
            bad = sorted({f["screen"] for f in F if f["type"] == "contrast"})
            if bad:
                sc = readable(sc, bad); json.dump(sc, open(d + "/score_codefix.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); F = check(d + "/score_codefix.json"); tries.append((any(f["type"] == "does not build" for f in F), len(F), len(tries), sc, F))
            where = sorted({f["screen"] for f in F if f["type"] in ("outside the frame", "words on each other")})
            if where:
                sc = calm(sc, where); json.dump(sc, open(d + "/score_codefix.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); F = check(d + "/score_codefix.json"); tries.append((any(f["type"] == "does not build" for f in F), len(F), len(tries), sc, F))
            if not F: break
        _, n, _, sc, F = min(tries, key=lambda t: t[:3])
        json.dump(sc, open(d + "/score_codefix.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); json.dump(F, open(d + "/faults_codefix.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        types = {}
        for f in F: types[f["type"]] = types.get(f["type"], 0) + 1
        print(d[6:], n, types)
