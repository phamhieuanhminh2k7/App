# wave 3: wave 2's way 5 (one Haiku script, code keeps time) + the order repaired + the sheet + ONE reason call.
# python w3.py 1 2 3   (from the app's folder). Models only through tools/role_run.py (haiku).
import os, sys, json, re, copy, shutil, time, types
from concurrent.futures import ThreadPoolExecutor
W2 = "research/workers by role/among us wave 2"; W3 = "research/workers by role/among us wave 3"
sys.path[:0] = ["tools", W2 + "/kit", W3 + "/kit"]
# the order repaired: 5 on board (1 impostor, 4 crew), so two kills and one thrown out leave one against one
src = open(W2 + "/kit/world.py", encoding="utf-8").read()
for a, b in (('if len(crew) != 8: F.append(("cast", f"{len(crew)} crew; needs exactly 8"))', 'if len(crew) != 5: F.append(("cast", f"{len(crew)} crew; needs exactly 5"))'),
             ("if len(early) < 4: E(", "if len(early) < 3: E("), ("needs 4 or more", "needs 3 or more")):
    assert a in src; src = src.replace(a, b)
world = types.ModuleType("world"); exec(compile(src, "world5", "exec"), world.__dict__); sys.modules["world"] = world
import run as R, who as SH, checks
from role_run import call
R.ORDER = R.ORDER.replace("exactly 8, each", "exactly 5 (one impostor and four others), each")
assert "exactly 5" in R.ORDER
fmt = lambda t: t.replace("... exactly 8]", "... exactly 5]").replace("4 to 6 of these", "exactly 4 of these")
R.SCRIPT = fmt(R.SCRIPT); R.FILES = dict(R.FILES, cast=fmt(R.FILES["cast"]))
sys.stdout.reconfigure(encoding="utf-8")

def living_of(data): return [c["name"] for c in data["cast"] if c["name"] != data["story"]["kill1"]["victim"]]

def reason_faults(a, data, F):
    by = {f["id"]: f for f in F}; imp = data["impostor"]; living = living_of(data); names = [c["name"] for c in data["cast"]]
    out = []
    if not isinstance(a, dict) or not isinstance(a.get("votes"), list): return ["answer is not the asked JSON"]
    V = a["votes"]
    if sorted(str(v.get("who")) for v in V) != sorted(living): out.append(f"each of {living} votes exactly once")
    for v in V:
        w, x, f = v.get("who"), v.get("for"), by.get(v.get("fact"))
        if x not in living or x == w: out.append(f"{w} votes {x}: must be another living one"); continue
        if not f or f["type"] not in SH.SUSPECT or f["about"][0] != x: out.append(f"{w}'s reason {v.get('fact')} is not a suspicious fact about {x}")
        if w != imp and any(g["type"] == "clears" and g["about"] == [x] and w in g["seen_by"] for g in F): out.append(f"{w} saw that {x} could not have done it, so {w} cannot vote {x}")
    n = {p: sum(v.get("for") == p for v in V) for p in living}; top = max(n.values()); tops = [p for p in living if n[p] == top]
    if len(tops) != 1 or tops[0] == imp: out.append(f"exactly one person who is NOT {imp} must get strictly the most votes (now {n})"); return out
    out_who = tops[0]
    for key in ("why_line", "vote_line"):
        l = a.get(key) or {}; text = str(l.get("text", "")); low = text.lower(); f = by.get(l.get("fact"))
        if not text or len(text) > 34: out.append(f"{key}: a line of at most 34 letters"); continue
        if not f or f["type"] not in SH.SUSPECT or f["about"][0] != out_who: out.append(f"{key}: fact must be a suspicious fact about {out_who}"); continue
        said = [p for p in names if re.search(rf"\b{p.lower()}\b", low)]
        allowed = set(f["about"]) | set(f["seen_by"] if f["type"] in ("near", "with_victim") else []) | ({data["story"]["kill1"]["victim"]} if f["type"] == "found" else set())
        if out_who not in said: out.append(f"{key}: must name {out_who}")
        if set(said) - allowed: out.append(f"{key}: names {sorted(set(said) - allowed)} who are not in fact {f['id']}")
        for pat, types_, word in ((r"\b(near|nearby|close|next door)\b", ("near",), "near"), (r"\b(alone|no one|nobody)\b", ("alone",), "alone"), (r"\b(found|finds)\b", ("found",), "found"), (r"\bwith\b", ("with_victim", "near"), "with"), (r"\b(killed|kills|saw)\b", ("near", "with_victim"), "saw / killed")):
            if re.search(pat, low) and f["type"] not in types_: out.append(f"{key}: says '{word}' but fact {f['id']} is of kind {f['type']}")
        if re.search(r"\b(killed|kills)\b", low): out.append(f"{key}: nobody saw a kill; do not say killed")
    return out

ASK = """You give the meeting its reasons. Below is a sheet worked out by code: what really happened and who saw what. Invent nothing.
{sheet}

The living: {living}. The impostor is {imp} (he lies, but may use only these facts).
Each living one votes once, for another living one, and names ONE fact id from the sheet as the reason. The fact must be about the person voted for
and of kind found, near, with_victim or alone. Nobody (except the impostor) votes against a [clears] fact that carries his own name.
Exactly one person who is NOT the impostor must get strictly the most votes.
Then two caption lines about that thrown-out person, each at most 34 letters, each resting on one fact about that person, naming him,
naming nobody who is not in that fact, claiming nothing the fact does not hold (no "near" unless the fact is kind near; never "killed").
why_line is shown before the vote (the one reason), vote_line while they vote (a different sentence).
Answer only JSON: {{"votes":[{{"who":"..","for":"..","fact":"F.."}}],"why_line":{{"text":"..","fact":"F.."}},"vote_line":{{"text":"..","fact":"F.."}}}}"""

def reasons(run, data, links):
    F, can = SH.facts(data, links); prompt = ASK.format(sheet=SH.sheet_text(data, F, can), living=", ".join(living_of(data)), imp=data["impostor"])
    log, said = [], prompt
    for tryn in range(3):
        r = call(run, "reason", "haiku", said, None, system="Answer with only the JSON asked for.", timeout=300)
        a = R.jload(r["text"]); faults = reason_faults(a, data, F)
        log.append({"try": tryn + 1, "dollars": r["dollars"], "seconds": r["seconds"], "faults": faults, "answer": a})
        if not faults: return a, F, can, log, prompt
        said = prompt + f"\n\nYour last answer:\n{r['text']}\nCode refused it:\n- " + "\n- ".join(faults) + "\nRepair exactly these and answer with the whole JSON."
    return None, F, can, log, prompt

def make(n):
    folder = f"{W3}/runs/{n}"; run = folder + "/make"; shutil.rmtree(folder, ignore_errors=True); os.makedirs(folder)
    kit = 1 if int(n) % 2 else 2
    shutil.copy(f"{W2}/runs/kit{kit}/look.js", folder + "/look.js")
    t0 = time.time()
    sc = R.jload(R.ask(run, "script", "haiku", R.script_prompt())) or {}
    sc = R.repair_script(run, sc, 3)
    plan, err = R.run_script(sc)
    if not plan:
        print(n, "FAILED script", err); return
    data, F_, _ = R.best(plan)
    if not data: print(n, "FAILED world", F_[:4]); return
    base_faults = F_
    R.write(f"{folder}/script_before.json", json.dumps(sc, indent=1)); R.write(f"{folder}/data_before.json", json.dumps(data))
    links = [l for l in plan["map"]["links"]]
    made = time.time() - t0; t1 = time.time()
    a, F, can, log, prompt = reasons(run, copy.deepcopy(data), links)
    step = time.time() - t1
    R.write(f"{folder}/sheet.txt", SH.sheet_text(data, F, can))
    if a:
        V = [[v["who"], v["for"]] for v in a["votes"]]; cnt = {}
        for _, x in V: cnt[x] = cnt.get(x, 0) + 1
        who = max(cnt, key=cnt.get); sc2 = copy.deepcopy(sc)
        for b in sc2["beats"]:
            if b["do"] == "votes": b["votes"] = V; b["say"] = a["vote_line"]["text"]
            if b["do"] == "meeting": b["say"] = a["why_line"]["text"]
            if b["do"] == "eject": b["who"] = who; b["say"] = f"{who} is thrown out."
            if b["do"] == "end": b["say"] = f"One against one. {plan['cast']['impostor']} is left."[:34]
        k2 = [b for b in sc2["beats"] if b["do"] == "kill"][1]
        if k2["victim"] == who:
            gone = {who, [b for b in sc2["beats"] if b["do"] == "kill"][0]["victim"], plan["cast"]["impostor"]}
            k2["victim"] = next(p["name"] for p in plan["cast"]["crew"] if p["name"] not in gone); k2["say"] = f"{plan['cast']['impostor']} strikes again: {k2['victim']}!"[:34]
        sc = sc2; plan, err = R.run_script(sc)
        data, F_, _ = R.best(plan)
        fid = {v["who"]: v["fact"] for v in a["votes"]}
        for v in data["story"]["votes"]: v["fact"] = fid[v["who"]]
    R.write(f"{folder}/script.json", json.dumps(sc, indent=1))
    for k in R.NAMES: R.write(f"{folder}/{k}.json", json.dumps(plan.get(k), indent=1))
    R.write(f"{folder}/data.json", json.dumps(data))
    R.write(f"{folder}/reason.json", json.dumps(log, indent=1)); R.write(f"{folder}/reason_prompt.txt", prompt)
    rows = [json.loads(l) for l in open(run + "/ledger.jsonl", encoding="utf-8")]
    res = {"run": n, "accepted": bool(a), "tries": len(log), "step_dollars": sum(x["dollars"] for x in log), "step_seconds": round(step, 1),
           "all_dollars": sum(x["dollars"] for x in rows), "make_seconds": round(made + step, 1), "world_faults": F_, "checks": checks.run(folder)}
    R.write(f"{folder}/result.json", json.dumps(res, indent=1))
    print(n, "accepted", res["accepted"], "tries", res["tries"], f"step ${res['step_dollars']:.4f} {res['step_seconds']}s all ${res['all_dollars']:.4f}", "world faults", len(F_))
    for o, t in F_[:5]: print("   ", o, t)
    for l in log: print("   try", l["try"], l["faults"])
    for k, v in res["checks"].items(): print("   check", k, v[:3])

if __name__ == "__main__":
    with ThreadPoolExecutor(3) as pool: list(pool.map(make, sys.argv[1:]))
