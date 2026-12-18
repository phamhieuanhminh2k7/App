# Measures WHO can do a kind of job, and with how much fixed instruction: the same small test task on Haiku, Sonnet and Opus at the
# levels L1, L2, L3 of the library, each scored 0-10 (half by code: the beats' words on screen on time, nothing left, inside, not
# overlapping; half by a blind Sonnet judge who sees frames only). A model stops climbing when its score rises less than 0.5.
# The row goes into crew/capability.json, and the planner uses it from then on.
# usage: python tools/crew_calibrate.py <kind> <test plan.json> [--models haiku,sonnet,opus] [--dry] [--cap 1.50] [--timeout 900]
#   The test plan is a plan with ONE part (crew-director form) and a terse brief. The app must be running; each run makes a new video
#   in it ("calibrate <kind> <model> <level>"), so do it when the owner is not working in the app. About $0.5 to $1 per kind.
import os, sys, re, json, time, base64, urllib.request, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, os.path.join(APP, "engine"))
sys.stdout.reconfigure(encoding="utf-8")
def cfg(): return json.load(open(os.path.join(APP, "cache", "app.json"), encoding="utf-8"))
def post(path, body, timeout=900):
    c = cfg(); r = urllib.request.Request(c["address"] + path, json.dumps(body).encode(), {"X-Key": c["key"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=timeout) as a: return json.load(a)
    except urllib.error.HTTPError as e: return {"error": e.code, "text": e.read().decode("utf-8", "replace")}
def get(path):
    c = cfg()
    with urllib.request.urlopen(urllib.request.Request(c["address"] + path, headers={"X-Key": c["key"]}), timeout=60) as a: return json.load(a)
def tool(name, args): o = post("/tool", {"name": name, "args": args}); return o
toks = lambda s: re.findall(r"[a-z0-9.]+", s.lower().replace("'", ""))
def flat(plan):
    out = []
    def walk(i): out.append(i); [walk(p) for p in i.get("parts", [])]
    for t in plan["tracks"]: [walk(i) for i in t["items"]]
    return out
def code_score(plan, beats):
    """0-5: words of every beat on screen (2), on time (1), no placeholder (0.5), inside the frame (0.5), not overlapping (1)"""
    L = flat(plan); texts = [i for i in L if "words" in i]; found = timed = 0
    for t, w in beats:
        want = toks(w); got = " ".join(" ".join(toks(i["words"])) for i in texts if i["a"] - 1e-3 <= t + 1.0 < i["b"])
        found += sum(1 for x in want if x in got) / max(1, len(want)); firsts = [i["a"] for i in texts if set(toks(i["words"])) & set(want)]
        if firsts and t - 0.25 <= min(firsts, key=lambda a: abs(a - t)) <= t + 0.8: timed += 1
    todo = any(str(i.get("id", "")).startswith("todo_") for i in L)
    P = [i for i in L if isinstance(i.get("place"), dict) and "x" in i["place"] and i.get("kind") in ("text", "image")]; out_ = [i for i in P if not (40 <= i["place"]["x"] <= plan["W"] - 40 and 80 <= i["place"]["y"] <= plan["H"] - 80)]
    def box(i):
        s = i.get("size") or 80; ls = i["words"].split("\n"); w = 0.56 * s * max(len(x) for x in ls); h = 1.25 * s * len(ls); p = i.get("place") or {}
        return (p["x"] - w / 2, p["y"] - h / 2, p["x"] + w / 2, p["y"] + h / 2) if "x" in p else None
    T = [k * 0.5 for k in range(int(plan["total"] / 0.5))]; bad = 0
    for t in T:
        V = [b for i in texts if i["a"] <= t < i["b"] and (b := box(i))]
        bad += any(max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1])) > 0.15 * min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1])) for k, a in enumerate(V) for b in V[k + 1:])
    n = max(1, len(beats)); return round(2 * found / n + timed / n + (0 if todo else 0.5) + 0.5 * (1 - len(out_) / max(1, len(P))) + (1 - min(1, 2 * bad / max(1, len(T)))), 2)
def judge(pics, what):
    import crew, chat
    c = cfg(); w = crew.Worker("judge", {"model": "sonnet", "effort": "low", "tools": [], "prompt": "You judge short videos from still frames, strictly and fairly. You do not know who or what made them."}, (c["address"], c["key"]), chat.program(), lambda o: None)
    try:
        a = w.ask(f"{what}\n\nThe picture holds evenly spaced frames of the finished piece, each with its second. Score it 0 to 5 (one decimal): every beat shown and readable on time, what the brief asks for there, nothing overlapping, cut off or crowded, a clear hierarchy. 5 = a professional editor's work, 2.5 = understandable but amateur, 0 = broken.\nAnswer with JSON only: {{\"score\": x, \"why\": \"one sentence\"}}", pics)
        return float(json.loads(re.search(r"\{.*\}", a, re.S)[0])["score"]), w.worth
    finally: w.close()
def table():
    """crew/capability.json as it is, or None when it cannot be read: then nothing is written over it"""
    try: d = json.load(open(os.path.join(APP, "crew", "capability.json"), encoding="utf-8"))
    except FileNotFoundError: return {"kinds": {}, "uses": {}}
    except (OSError, ValueError): return None
    return d if isinstance(d, dict) and isinstance(d.get("kinds", {}), dict) else None
def once(kind, model, level, plan, limit):
    p = json.loads(json.dumps(plan)); p.update(who={kind: model}, level={kind: level}, layers=[], check=False, review=False)
    tool("videos", {"new": f"calibrate {kind} {model} {level}", "shape": "upright"})
    for _ in range(30):
        r = post("/crew", {"do": "start", "plan": p})
        if "still being opened" not in str(r): break
        time.sleep(1)
    if not r.get("ok"): raise SystemExit(f"refused: {r}")
    t0 = time.time()
    while (run := get("/crew")["run"])["state"] == "run":
        if time.time() - t0 > limit: post("/crew", {"do": "stop"}); raise SystemExit(f"{kind} {model} {level} took more than {limit} s, so it was stopped; nothing was written")
        time.sleep(4)
    pl = get("/plan"); part = p["parts"][0]; T = [round(part["a"] + (part["b"] - part["a"]) * (k + 0.5) / 12, 2) for k in range(12)]
    o = post("/tool", {"name": "look", "args": {"at": T}}); pic = base64.b64decode(next(c["data"] for c in o["content"] if c["type"] == "image"))
    cs = code_score(pl, part["beats"]); es, jw = judge([pic], "THE BEATS\n" + "\n".join(f"{t} s: {w}" for t, w in part["beats"]) + f"\nTHE BRIEF\n{part.get('brief', '')}\nNOTES\n{p.get('notes', '')}")
    return {"score": round(cs + es, 1), "code": cs, "eye": es, "worth": round(run["worth"], 4), "judge": round(jw, 4), "seconds": round(time.time() - t0)}
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("kind"); ap.add_argument("plan"); ap.add_argument("--models", default="haiku,sonnet,opus"); ap.add_argument("--levels", default="L1,L2,L3"); ap.add_argument("--dry", action="store_true"); ap.add_argument("--cap", type=float, default=1.50, help="the most all runs together may cost, in dollars"); ap.add_argument("--timeout", type=int, default=900, help="the most one run may take, in seconds"); g = ap.parse_args()
    import crew
    if g.kind not in crew.kinds()["kinds"]: raise SystemExit(f"there is no kind '{g.kind}' in crew/kinds.json")
    if not g.dry and table() is None: raise SystemExit("crew/capability.json cannot be read, so nothing is measured: its table would be lost. Mend the file first")
    plan = json.load(open(g.plan, encoding="utf-8")); cells, log, spent, most = {}, [], 0.0, 0.0
    for m in g.models.split(","):
        prev = None
        for l in g.levels.split(","):
            if spent + most > g.cap: print(f"the cap of ${g.cap:.2f} would be passed (${spent:.2f} spent, a run costs up to ${most:.2f}): no more runs", flush=True); break
            r = once(g.kind, m, l, plan, g.timeout); spent += r["worth"] + r["judge"]; most = max(most, r["worth"] + r["judge"]); log.append({"model": m, "level": l, **r}); print(f"{m} {l}: {r}", flush=True)
            cells.setdefault(m, {})[l] = [r["score"], r["worth"], 1]
            if prev is not None and r["score"] - prev < 0.5: break                # it stopped rising: more instructions do not help this model
            prev = r["score"]
    row = {"source": f"calibration {time.strftime('%Y-%m-%d')}: {os.path.basename(g.plan)}, one run per cell", "cells": cells, "runs": log}
    print("pick:", crew.pick(row), f"(spent ${spent:.2f} of ${g.cap:.2f})")
    if not g.dry:
        f = os.path.join(APP, "crew", "capability.json"); cap = table()
        if cap is None: raise SystemExit("crew/capability.json cannot be read any more, so the new row was not written: " + json.dumps(row, ensure_ascii=False))
        cap.setdefault("kinds", {})[g.kind] = row; cap.get("uses", {}).pop(g.kind, None)
        with open(f + ".new", "w", encoding="utf-8") as h: json.dump(cap, h, ensure_ascii=False, indent=1)
        os.replace(f + ".new", f)
        print("written into crew/capability.json")
if __name__ == "__main__": main()
