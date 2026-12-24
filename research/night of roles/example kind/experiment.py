# The idea test. blind: Opus's and Sonnet's plans side by side, sides shuffled, for judging by hand.
import json, os, sys, random
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
sys.stdout.reconfigure(encoding="utf-8")
from talk import words, moments, MORE, TEXT
QUIET = ("talk", "punch_in")
SCRIPTS = {"1": ("a_opus", "c_sheet"), "2": ("opus_t2", "sheet_t2"), "3": ("opus_t3", "sheet_t3"), "4": ("opus_t4", "sheet_t4")}
def load(run): return {r["m"]: r for r in json.load(open(os.path.join(H, "runs", run, "plan.json"), encoding="utf-8"))["rows"]}
def script(n):
    W = words(TEXT if n == "1" else MORE[n]); return W, moments(W)
def expand(plan):
    """'same' rows take the piece they go on from"""
    out, last = {}, None
    for m in sorted(plan):
        r = plan[m]
        if r["a"] == "same" and last: out[m] = {**last, "slant": r.get("slant"), "big": r.get("big"), "cont": True}
        else: out[m] = r; last = r
    return out
def said(W, i): return "-" if i is None else W[i]["w"].strip(".,?")
def pic(r, W): return f"{r['a']}{' (goes on)' if r.get('cont') else ''}: {r.get('idea') or ''}" + (f" [{r['obj']}]" if r.get("obj") else "") if r["a"] not in QUIET else "stays on the speaker"
def differences():
    rng = random.Random(11); items = []
    for n, (o, s) in SCRIPTS.items():
        W, M = script(n); O, S = expand(load(o)), expand(load(s))
        for m in M:
            a, b = O[m["m"]], S[m["m"]]; text = " ".join(W[i]["w"] for i in range(m["from"], m["to"] + 1))
            qa, qb = a["a"] in QUIET, b["a"] in QUIET
            diffs = []
            if qa != qb: diffs.append(("picture or nothing", pic(a, W), pic(b, W)))
            elif not qa and (a["a"] != b["a"] or a.get("obj") != b.get("obj")) and not (a.get("cont") and b.get("cont")): diffs.append(("idea", pic(a, W), pic(b, W)))
            if a.get("slant") != b.get("slant"): diffs.append(("slanted word", said(W, a.get("slant")), said(W, b.get("slant"))))
            if a.get("big") != b.get("big") and not (a.get("cont") or b.get("cont")): diffs.append(("huge word", said(W, a.get("big")), said(W, b.get("big"))))
            if not a.get("cont") and not b.get("cont") and a.get("in", "cut") != b.get("in", "cut"): diffs.append(("way in", f"{a.get('in', 'cut')} ({a['a']})", f"{b.get('in', 'cut')} ({b['a']})"))
            for kind, x, y in diffs:
                flip = rng.random() < .5
                items.append({"id": len(items) + 1, "script": n, "m": m["m"], "words": text, "kind": kind, "A": y if flip else x, "B": x if flip else y, "A_is": "sonnet" if flip else "opus"})
    return items
def shape():
    """code's own counts per planner"""
    out = {}
    for n, (o, s) in SCRIPTS.items():
        for who, run in (("opus", o), ("sonnet", s)):
            P = expand(load(run)); rows = [P[k] for k in sorted(P)]; d = out.setdefault(who, {"moments": 0, "pictures": 0, "agents": set(), "twice": 0, "same": 0, "special_in": 0})
            d["moments"] += len(rows); d["pictures"] += sum(r["a"] not in QUIET for r in rows); d["agents"] |= {r["a"] for r in rows}
            d["twice"] += sum(a["a"] == b["a"] and a["a"] not in QUIET and not b.get("cont") for a, b in zip(rows, rows[1:])); d["same"] += sum(bool(r.get("cont")) for r in rows)
            d["special_in"] += sum(r.get("in", "cut") != "cut" and not r.get("cont") for r in rows)
    for d in out.values(): d["agents"] = len(d["agents"])
    return out
if __name__ == "__main__":
    if sys.argv[1] == "blind":
        items = differences()
        json.dump(items, open(os.path.join(H, "runs", "differences.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        last = None
        for i in items:
            if sys.argv[2:] and i["kind"] not in sys.argv[2:]: continue
            if (i["script"], i["m"]) != last: print(f"\n[{i['script']}.{i['m']}] {i['words']}"); last = (i["script"], i["m"])
            print(f"  #{i['id']} {i['kind']}: A = {i['A']}  ||  B = {i['B']}")
    elif sys.argv[1] == "shape": print(shape())
