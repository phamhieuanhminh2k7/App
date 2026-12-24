"""the moment is given (the approved one); five ways to cut it cheaply, on held-back works. python designs.py"""
import sys; sys.path.insert(0, "research/foundation/growing/cut"); from curve import *; import curve
R7 = D + "/runs/designs"
def h_all(run, t, story, ranges, st, model="haiku", more=""):
    """sentences, order and edges in ONE call on the story's sentences only"""
    q = f"""THE JOB: {JOB}

The story is chosen: {story}. You cut it: which sentences stay, their order, and the first and last word of every piece.

WHAT THE CLIENT ASKED FOR BEFORE (keep all of it):
{rules_text(st)}

HIS LAST APPROVED SHORTS:
{ex_cuts(st)}

WHERE THE STORY IS TOLD. Every sentence stands as [number|seconds]:
""" + "\n\n...\n\n".join(show(t, a, b) for a, b in widen(t, ranges)) + f"""
{more}
A piece is a run of sentences that follow each other; it may begin some words into its first sentence and stop some words before the end of its last one. A stranger must understand the beginning, want the ending and hear it. Together 35 to 50 seconds (add up the seconds).
Only JSON: {{"needed":"in one line: what a stranger must hear to follow it, and the ending","pieces":[{{"sentence_from":12,"sentence_to":15,"begins":"the first three words that are heard","ends":"the last three words that are heard","role":"hook|setup|turn|payoff"}}]}}"""
    def ok(v):
        if not isinstance(v, dict) or not isinstance(v.get("pieces"), list): return ["the answer must be an object with pieces"]
        R, f = rows(t, v["pieces"]); return f + base(R) + rule_faults(st, R)
    a = ask_json(run, "cut in one", model, q, ok); v = a["value"] if isinstance(a["value"], dict) else {}
    a["rows"] = rows(t, v.get("pieces") or [])[0]; return a
def pick(run, t, story, T, st):
    """one haiku reads the finished tries and takes the best"""
    q = f"THE JOB: {JOB}\n\nWHAT THE CLIENT ASKED FOR BEFORE:\n{rules_text(st)}\n\nHIS LAST APPROVED SHORTS:\n{ex_cuts(st)}\n\nTRIES FOR THE NEW ONE ({story}):\n\n" + "\n\n".join(f"TRY {i+1}\n{cut_text(x['rows'])}" for i, x in enumerate(T)) + '\n\nWhich try would this client approve? Read each as a stranger: is it clear from the first line, does it end on the fact, does it keep every wish? Only JSON: {"faults":["try 1: ...","try 2: ..."],"best":1}'
    a = ask_json(run, "pick", "haiku", q, lambda v: [] if isinstance(v, dict) and v.get("best") in range(1, len(T) + 1) else ["best must be a number of a try"]); a["best"] = T[(a["value"] or {}).get("best", 1) - 1]; return a
def stranger(run, R):
    q = f"You hear this short without knowing anything about where it comes from:\n\n{cut_text(R)}\n\nSay where you are lost: a name, an 'it', a 'that one', an event nobody told you; whether you understood what went wrong and what the last line means. At most 3 points, each one line, naming the piece. If all is clear say so. Only JSON: {{\"lost\":[\"...\"]}}"
    return ask_json(run, "stranger", "haiku", q, lambda v: [] if isinstance(v, dict) and isinstance(v.get("lost"), list) else ["lost must be a list"])
def split(t, w, st, cutter="haiku"):
    m = {"story": w["story"], "ranges": hull(t, w), "dollars": 0, "seconds": 0, "first": []}; return whole(R7, t, st, m, cutter)
def best_of(t, w, st, n=3):
    T = many([lambda: h_all(R7, t, w["story"], hull(t, w), st) for _ in range(n)], n); T = [x for x in T if x.get("rows")]
    clean = [x for x in T if not x["faults"]] or T; d, s = sum(x["dollars"] for x in T), max(x["seconds"] for x in T)
    p = pick(R7, t, w["story"], clean, st) if len(clean) > 1 else {"best": clean[0], "dollars": 0, "seconds": 0}
    return {"rows": p["best"]["rows"], "dollars": d + p["dollars"], "seconds": s + p["seconds"], "first": p["best"]["first"]}
def with_stranger(t, w, st):
    a = h_all(R7, t, w["story"], hull(t, w), st); s = stranger(R7, a["rows"]); lost = (s["value"] or {}).get("lost") or []
    b = h_all(R7, t, w["story"], hull(t, w), st, more=f"\nA FIRST CUT:\n{cut_text(a['rows'])}\nA STRANGER WHO READ ONLY THIS CUT SAYS:\n" + "\n".join("- " + str(x) for x in lost) + "\nMake it again so that he is not lost and every wish of the client is kept.\n") if lost else None
    return {"rows": (b or a)["rows"] or a["rows"], "dollars": a["dollars"] + s["dollars"] + (b["dollars"] if b else 0), "seconds": a["seconds"] + s["seconds"] + (b["seconds"] if b else 0), "first": a["first"]}
def facts_first(t, w, st):
    """step 1 finds the sentence that carries each fact the story cannot do without; step 2 cuts, and CODE refuses a cut in which one of them is missing"""
    n = len(t["sentences"]); rg = hull(t, w)
    q = f"""A story out of a podcast talk will be cut to 40 seconds: {w['story']}.

WHERE IT IS TOLD. Every sentence stands as [number|seconds]:
""" + "\n\n...\n\n".join(show(t, a, b) for a, b in widen(t, rg)) + """

A stranger can follow only if he hears these five facts. For each give the ONE or TWO sentences that say it best and shortest: "picture" (where we are, what thing it is about, said by its name), "deed" (what exactly was done), "discovery" (how it came out), "admission" (what was wrong, in the teller's own words), "number" (the hard fact it ends on).
Only JSON: {"picture":[12,13],"deed":[20,20],"discovery":[31,32],"admission":[40,40],"number":[52,52]} (first and last sentence of each)"""
    F = ("picture", "deed", "discovery", "admission", "number")
    def okf(v):
        try: assert all(1 <= int(v[f][0]) <= int(v[f][1]) <= min(n, int(v[f][0]) + 3) for f in F); return []
        except Exception: return ["each of the five facts needs [first, last], at most 4 sentences apart"]
    a = ask_json(R7, "facts", "haiku", q, okf); v = a["value"] if isinstance(a["value"], dict) and not a["faults"] else None
    more = "\nMUST BE HEARD (another worker found them; keep each, whole or its best part): " + "; ".join(f"{f}: sentences {v[f][0]} to {v[f][1]}" for f in F) + "\n" if v else ""
    b = h_all(R7, t, w["story"], rg, st, more=more); d, s = a["dollars"] + b["dollars"], a["seconds"] + b["seconds"]
    miss = [f for f in F if v and not any(r["sentence_from"] <= i <= r["sentence_to"] for r in b["rows"] for i in range(v[f][0], v[f][1] + 1))]
    if miss:
        b2 = h_all(R7, t, w["story"], rg, st, more=more + f"\nA FIRST CUT:\n{cut_text(b['rows'])}\nCODE FOUND: these facts are not in it: {', '.join(miss)}. Bring them in and take something else out.\n"); d += b2["dollars"]; s += b2["seconds"]; b = b2 if b2["rows"] else b
    return {"rows": b["rows"], "dollars": d, "seconds": s, "first": b["first"]}
def tidy(k):
    """the kept rules of k works brought down to at most ten by ONE sonnet call (made once, kept in tidy <k>.json); every check that code runs stays"""
    f = f"{D}/tidy {k}.json"; st = store(k); got = load(f)
    if not got:
        N = [f"({n['part']}) \"{n['text']}\"" for w in st["works"] for n in w["notes"]]
        a = ask_json(R7, "tidy rules", "sonnet", "A client's notes on his first shorts, in order, in his words:\n- " + "\n- ".join(N) + "\n\nThe rules somebody made of them one by one:\n" + "\n".join(f"{i+1}. ({r['part']}) {r['rule']}" for i, r in enumerate(st["rules"])) + "\n\nThey repeat each other and grow. Write what this client wants as AT MOST TEN short rules a worker can keep in his head, the most often said first; say the same thing once; where two pull against each other say which wins; keep his odd likes. File each under the part that can obey it: moment (which story), sentences (which stay, how long, who is heard, how it ends), order (what comes first), edges (first and last word of a piece).\nOnly JSON: [{\"part\":\"...\",\"rule\":\"...\"}]",
                     lambda v: [] if isinstance(v, list) and 1 <= len(v) <= 10 and all(x.get("part") in PARTS and x.get("rule") for x in v) else ["a list of at most ten with part and rule"])
        got = {"rules": a["value"], "dollars": a["dollars"]}; save(f, got)
    checks, seen = [], set()
    for r in st["rules"]:
        key = json.dumps(r["check"], sort_keys=True)
        if r["check"] and key not in seen: seen.add(key); checks.append({"part": r["part"], "rule": "", "check": r["check"], "from": r["from"]})
    return {**st, "rules": [{**x, "check": None, "from": "tidy"} for x in got["rules"]], "checks": checks}
def tidied(way):
    def go(t, w, st):
        s2 = tidy(st["k"]); x = WAYS[way](t, w, s2); return x
    return go
WAYS = {"tidy rules, one call haiku": tidied("one call haiku"), "tidy rules, one call sonnet": tidied("one call sonnet"), "facts first": facts_first, "split haiku": lambda t, w, s: split(t, w, s), "one call haiku": lambda t, w, s: h_all(R7, t, w["story"], hull(t, w), s), "three tries and a pick": best_of, "stranger then again": with_stranger,
        "split sonnet sentences": lambda t, w, s: split(t, w, s, "sonnet"), "one call sonnet": lambda t, w, s: h_all(R7, t, w["story"], hull(t, w), s, "sonnet")}
def one(way, k, h, n):
    t, w, st = talk(str(h)), work(h), store(k); x = WAYS[way](t, w, st); R = x["rows"]; j = pair(R7, "judge", t, R, w["rows"], TASTE); c = compare(t, R, w["rows"])
    line("designs.jsonl", {"way": way, "k": k, "held": h, "run": n, "agree": c["overlap"], "same_first": c["same_first"], "edges": c["edges"], "rules_broken": len(rule_faults(st, R)), "base": len(base(R)), "valid_first": not x["first"], "verdict": j.get("verdict"), "approve": j.get("approve"), "other_approve": j.get("other_approve"), "broken": j.get("broken"), "why": j.get("why"), "dollars": x["dollars"], "seconds": x["seconds"], "cut": cut_text(R)})
if __name__ == "__main__":
    ways = sorted(set(sys.argv[1].split(",")) | {"facts first", "tidy rules, one call haiku", "tidy rules, one call sonnet"}) if len(sys.argv) > 1 else list(WAYS)
    for k in (6, 7, 8): tidy(k)
    many([lambda y=y, k=k, h=h, n=n: one(y, k, h, n) for n in range(4) for (k, h) in ((8, 9), (8, 10), (7, 8), (6, 7)) for y in ways], 8)
