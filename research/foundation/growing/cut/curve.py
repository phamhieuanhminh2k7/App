"""step 4: python curve.py forms | curve [k ...]"""
import sys; sys.path.insert(0, "research/foundation/growing/cut"); from block import *
RUN = D + "/runs/curve"; TASTE = read(D + "/taste.md"); W10 = {}
LOCK = threading.Lock()
def line(file, d):
    with LOCK:
        with open(f"{D}/{file}", "a", encoding="utf-8", newline="\n") as h: h.write(json.dumps(d, ensure_ascii=False) + "\n")
def work(i): return load(f"{D}/works/{i}.json")
def right_story(t, a, w): return bool(a["ranges"]) and story_of(t, a["ranges"]) == w["story_index"]

def forms(helds):
    """which card, and which way of reading, lets haiku choose the moment that was approved"""
    jobs = []
    def one(i, form, design, n, chooser=None):
        t, w = talk(str(i)), work(i); a = h_moment(RUN + "/forms", t, store(i - 1), design, form, chooser=chooser)
        R = w["rows"]; full = right_story(t, a, w) and all(any(x <= r["sentence_from"] and r["sentence_to"] <= y for x, y in widen(t, a["ranges"])) for r in R)
        line("forms.jsonl", {"held": i, "form": form, "design": design, "chooser": chooser or "haiku", "run": n, "right": right_story(t, a, w), "holds_all": full, "story": a["story"], "valid_first": not a["first"], "dollars": a["dollars"], "seconds": a["seconds"]})
    for i in helds:
        for n in range(4):
            for form in ("none", "name", "why", "refused", "cut"):
                jobs.append(lambda i=i, form=form, n=n: one(i, form, "whole", n))
            for form in ("name", "refused", "cut"): jobs.append(lambda i=i, form=form, n=n: one(i, form, "chunks", n))
            jobs.append(lambda i=i, n=n: one(i, "refused", "chunks", n, "sonnet"))
    many(jobs, 7)

def alone_sentences(run, t, w, st):
    rg = [(s, e) for s, e in hull(t, w)]; a = h_sentences(run, t, w["story"], rg, st); W = w["rows"]
    near = lambda p: min(W, key=lambda r: abs((r["sentence_from"] + r["sentence_to"]) - (p["sentence_from"] + p["sentence_to"])))["order"]
    P = sorted(a["pieces"], key=lambda p: (near(p), p["sentence_from"]))
    for p in P:
        for r in W:
            if r["sentence_from"] == p["sentence_from"]: p["begins"] = r["begins"]
            if r["sentence_to"] == p["sentence_to"]: p["ends"] = r["ends"]
    a["rows"] = rows(t, P)[0]; return a
def hull(t, w):
    """where the approved story is told: its own sentences and all of the talk's sentences tagged with the same story"""
    n = [s["n"] for s in t["sentences"] if s["story"] == w["story_index"]] + [i for r in w["rows"] for i in range(r["sentence_from"], r["sentence_to"] + 1)]; out = []
    for i in sorted(set(n)):
        if out and i <= out[-1][1] + 3: out[-1][1] = i
        else: out.append([i, i])
    return out
def order_agree(R, W):
    pos = {r["sentence_from"]: k for k, r in enumerate(R)}; o = [pos.get(r["sentence_from"], -1) for r in W]; p = [(i, j) for i in range(len(o)) for j in range(i + 1, len(o))]
    return round(.5 * (R[0]["sentence_from"] == W[0]["sentence_from"]) + .5 * (sum(o[i] < o[j] for i, j in p) / len(p) if p else 1), 3) if R else 0
def whole(run, t, st, moment, cutter="haiku"):
    """the cheap way after the moment is chosen"""
    d, s, f, first = moment["dollars"], moment["seconds"], [], list(moment["first"])
    b = h_sentences(run, t, moment["story"], moment["ranges"], st, cutter); d += b["dollars"]; s += b["seconds"]; first += b["first"]
    c = h_order(run, t, moment["story"], b["pieces"], st) if len(b["pieces"]) > 1 else b; d += c["dollars"] if c is not b else 0; s += c["seconds"] if c is not b else 0
    e = h_edges(run, t, moment["story"], c["pieces"], st) if c["pieces"] else {"pieces": [], "dollars": 0, "seconds": 0, "first": []}; d += e["dollars"]; s += e["seconds"]; first += e["first"]
    R = rows(t, e["pieces"])[0]; return {"rows": R, "dollars": d, "seconds": s, "first": first, "valid": not base(R) if R else False}
def point(k, held, n, sofar, cfg, file="curve.jsonl", taste=TASTE, st=None, w=None, tid=None, extra=None):
    """everything of one run at one point"""
    st = st or store(k); w = w or work(held); t = talk(str(tid or held)); W = w["rows"]; cov = sofar.get((k, held)); name = f"k{k} held {held}"
    L = lambda **x: line(file, {"k": k, "held": str(held), "run": n, **(extra or {}), "coverage": cov["rows"] if cov else None, "coverage_story": cov["story"] if cov else None, **x})
    # the whole cheap way; mix: the same moment, but sonnet chooses the sentences out of the 100 or so of the story
    m = h_moment(RUN, t, st, cfg["design"], cfg["form"]); right = right_story(t, m, w)
    for who in ("haiku", "mix"):
        if who == "haiku": L(who=who, part="moment", agree=float(right), rules_broken=0, valid_first=not m["first"], verdict=None, approve=None, broken=[], dollars=m["dollars"], seconds=m["seconds"], story_index=story_of(t, m["ranges"]) if m["ranges"] else None, story=m["story"])
        x = whole(RUN, t, st, m, "sonnet" if who == "mix" else "haiku") if m["ranges"] else {"rows": [], "dollars": m["dollars"], "seconds": m["seconds"], "first": ["no moment"], "valid": False}; c = compare(t, x["rows"], W)
        j = pair(RUN + "/judge", "judge whole " + who, t, x["rows"], W, taste) if x["rows"] else {}
        L(who=who, part="whole", agree=c["overlap"], **{q: c[q] for q in ("same_story", "same_first", "edges")}, rules_broken=len(rule_faults(st, x["rows"])), valid_first=not x["first"], valid=x["valid"], verdict=j.get("verdict"), approve=j.get("approve"), other_approve=j.get("other_approve"), broken=j.get("broken", []), why=j.get("why"), dollars=x["dollars"], seconds=x["seconds"], cut=cut_text(x["rows"]) if x["rows"] else "", rows=[[r["sentence_from"], r["sentence_to"], r["begins"], r["ends"]] for r in x["rows"]])
    # each part alone
    pieces = [{"sentence_from": r["sentence_from"], "sentence_to": r["sentence_to"], "role": r["role"], "begins": r["begins"], "ends": r["ends"]} for r in W]
    a = alone_sentences(RUN, t, w, st); c = compare(t, a["rows"], W); see = n % 2 == 0
    j = pair(RUN + "/judge", "judge sentences", t, a["rows"], W, taste) if see and a["rows"] else {}
    L(who="haiku", part="sentences", agree=c["overlap"], rules_broken=len(rule_faults(st, a["rows"], "sentences")), valid_first=not a["first"], verdict=j.get("verdict"), approve=j.get("approve"), broken=j.get("broken", []), dollars=a["dollars"], seconds=a["seconds"], cut=cut_text(a["rows"]) if a["rows"] else "")
    if len(W) > 1:
        srt = sorted(pieces, key=lambda p: p["sentence_from"]); a = h_order(RUN, t, w["story"], srt, st); R = rows(t, a["pieces"])[0]; same = [r["sentence_from"] for r in R] == [r["sentence_from"] for r in W]
        j = {"verdict": "level", "approve": None} if same else pair(RUN + "/judge", "judge order", t, R, W, taste) if see else {}
        L(who="haiku", part="order", agree=order_agree(R, W), same=same, rules_broken=len(rule_faults(st, R, "order")), valid_first=not a["first"], verdict=j.get("verdict"), approve=j.get("approve"), broken=j.get("broken", []), dollars=a["dollars"], seconds=a["seconds"], cut=cut_text(R))
    a = h_edges(RUN, t, w["story"], pieces, st); R = rows(t, a["pieces"])[0]; hit = [abs(r[q] - v[q]) <= .3 for r, v in zip(R, W) for q in ("from", "to")]
    j = {"verdict": "level", "approve": None} if all(hit) else pair(RUN + "/judge", "judge edges", t, R, W, taste) if see else {}
    L(who="haiku", part="edges", agree=round(sum(hit) / len(hit), 3), rules_broken=len(rule_faults(st, R, "edges")), valid_first=not a["first"], verdict=j.get("verdict"), approve=j.get("approve"), broken=j.get("broken", []), dollars=a["dollars"], seconds=a["seconds"], cut=cut_text(R))
def yard(k, held, n, sofar, file="curve.jsonl", taste=TASTE, st=None, w=None, tid=None, extra=None):
    st = st or store(k); w = w or work(held); t = talk(str(tid or held)); cov = sofar.get((k, held)); a = sonnet(RUN, t, st, "yardstick"); R, W = a["rows"], w["rows"]; c = compare(t, R, W)
    j = pair(RUN + "/judge", "judge sonnet", t, R, W, taste) if R else {}
    L = lambda **x: line(file, {"k": k, "held": str(held), "run": n, **(extra or {}), "who": "sonnet", "coverage": cov["rows"] if cov else None, "coverage_story": cov["story"] if cov else None, **x})
    L(part="moment", agree=float(c["same_story"]), rules_broken=0, valid_first=not a["first"], verdict=None, approve=None, broken=[], dollars=0, seconds=0, story_index=story_of(t, [(r["sentence_from"], r["sentence_to"]) for r in R]) if R else None, story=a["story"])
    L(part="whole", agree=c["overlap"], **{q: c[q] for q in ("same_story", "same_first", "edges")}, rules_broken=len(rule_faults(st, R)), valid_first=not a["first"], valid=bool(R) and not base(R), verdict=j.get("verdict"), approve=j.get("approve"), other_approve=j.get("other_approve"), broken=j.get("broken", []), why=j.get("why"), dollars=a["dollars"], seconds=a["seconds"], cut=cut_text(R) if R else "")
def held(k): return sorted({k + 1, k + 2, 10} if k < 8 else {9, 10})
def curve(ks, cfg, only=None):
    cov = {}; pts = [(k, h) for k in ks for h in held(k) if not only or h in only]
    old = load(D + "/coverage.json", {})
    def cv(k, h):
        c = [coverage(RUN, work(h), store(k)) for _ in range(3)]; cov[(k, h)] = {"rows": round(sum(x["rows"] for x in c) / 3, 3), "story": sum(x["story"] for x in c) >= 2, "each": [x["rows"] for x in c]}
    many([lambda p=p: cv(*p) for p in pts], 6); old.update({f"{k}:{h}": v for (k, h), v in cov.items()}); save(D + "/coverage.json", old)
    jobs = []
    for k in ks:
        H = held(k); n = 12 // len(H)
        for h in H:
            if only and h not in only: continue
            jobs += [lambda k=k, h=h, r=r: point(k, h, r, cov, cfg) for r in range(n)] + [lambda k=k, h=h, r=r: yard(k, h, r, cov) for r in range(2 if len(H) == 3 else 3)]
    many(jobs, 9)
if __name__ == "__main__":
    if sys.argv[1] == "forms": forms([int(x) for x in sys.argv[2:]])
    else: curve([int(x) for x in sys.argv[2].split(",")], load(D + "/config.json"), [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None)
