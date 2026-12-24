"""step 6: the client changes his style. python drift.py"""
import sys; sys.path.insert(0, "research/foundation/growing/cut"); from curve import *; import curve; from works import make
DT = read(D + "/taste drift.md"); cfg = load(D + "/config.json"); R6 = D + "/runs/drift"; curve.RUN = R6
def add(st, w, retire):
    """a drift work goes into the store. retire: rules (and approved moments) the new notes turn round leave this style"""
    st = {**st, "rules": list(st["rules"]), "works": list(st["works"]), "patterns": list(st["patterns"])}; d = 0
    for n in w["notes"]:
        if not n.get("rule") or n.get("same_as"): continue
        if retire and st["rules"]:
            q = "A client's style is changing. RULES kept from his earlier videos:\n" + "\n".join(f"{i+1}. ({x['part']}) {x['rule']}" for i, x in enumerate(st["rules"])) + f"\n\nHIS NEW NOTE: \"{n['text']}\"\nKEPT AS: {n['rule']}\n\nWhich of the old rules say the opposite of the new note, so that both cannot be kept in one video? Not those that are only about something else. Only JSON: {{\"against\":[numbers]}}"
            a = ask_json(R6, "retire", "haiku", q, lambda v: [] if isinstance(v, dict) and isinstance(v.get("against"), list) else ["against must be a list"]); d += a["dollars"]
            gone = {x for x in (a["value"] or {}).get("against", []) if isinstance(x, int)}; n.setdefault("retired", [st["rules"][i - 1]["rule"] for i in gone if 1 <= i <= len(st["rules"])])
            st["rules"] = [r for i, r in enumerate(st["rules"]) if i + 1 not in gone]
        c = n.get("check"); st["rules"].append({"part": n["part"], "rule": n["rule"], "check": c, "from": w["id"]})
    if retire and any(n["part"] == "moment" for n in w["notes"]): st["works"] = [x for x in st["works"] if x["id"].startswith("drift")]
    st["works"].append(w); known = {p["id"] for p in st["patterns"]}
    st["patterns"] += [p for p in [w["story_pattern"]] + w["row_patterns"] if p["id"] not in known]; st["add_dollars"] = d; return st
def cheap(stage, i, n, st, who="haiku", retire=None):
    t = talk(f"drift {i}"); m = h_moment(R6, t, st, cfg["design"], cfg["form"])
    x = whole(R6, t, st, m, "sonnet" if who == "mix" else "haiku") if m["ranges"] else {"rows": [], "dollars": m["dollars"], "seconds": m["seconds"], "first": ["no moment"], "valid": False}; R = x["rows"]
    if not R: line("drift.jsonl", {"stage": stage, "held": f"drift {i}", "run": n, "who": who, "part": "whole", "approve": False, "dollars": x["dollars"], "seconds": x["seconds"]}); return
    si = story_of(t, m["ranges"]); cov = coverage(R6, {"rows": R, "story": m["story"]}, st); f = f"{D}/works/drift {i}.json"; w = load(f)
    ok, N, dj, _ = client(R6, t, R, DT); j = pair(R6, "judge", t, R, w["rows"], DT) if w else {}
    line("drift.jsonl", {"stage": stage, "retire": retire, "held": f"drift {i}", "run": n, "who": who, "part": "whole", "story_index": si, "story_kind": t["stories"][si]["kind"] if si is not None else None, "story": m["story"], "agree": compare(t, R, w["rows"])["overlap"] if w else None,
        "same_story": si == w["story_index"] if w else None, "rules_broken": len(rule_faults(st, R)), "valid_first": not x["first"], "coverage": cov["rows"], "coverage_story": cov["story"], "client_yes": ok, "client_notes": [q["text"] for q in N],
        "verdict": j.get("verdict"), "approve": j.get("approve"), "broken": j.get("broken", []), "dollars": x["dollars"], "seconds": x["seconds"], "cut": cut_text(R)})
if __name__ == "__main__":
    st = store(8)
    many([lambda i=i, n=n, w=w: cheap("before", i, n, st, w) for i in (1, 2, 3) for n in range(4) for w in ("haiku", "mix")], 8)
    A = B = st                                       # A: new rules only added; B: what they turn round is retired
    for i in (1, 2, 3):
        f = f"{D}/works/drift {i}.json"
        w = load(f) or make(f"drift {i}", B, DT, R6); save(f, w); A = add(A, w, False); B = add(B, w, True); save(f, w)
        print(i, w["story"], w["dollars"], len(w["notes"]), [(n["text"], n["rule"], n.get("retired")) for n in w["notes"]], flush=True)
        jobs = [lambda j=j, n=n, w2=w2, s=s, r=r: cheap(f"after {i}", j, n, s, w2, r) for j in range(i + 1, 4) for n in range(4) for w2 in ("haiku", "mix") for s, r in ((A, False), (B, True))]
        many(jobs, 8)
    # the drift works exist now: the runs of 'before' laid against them, and what is said about 3 by the store that holds all three before it
    save(D + "/drift stores.json", {"A": A["rules"], "B": B["rules"]})
