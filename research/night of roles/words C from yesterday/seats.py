# the decisions that came out worse, each tried in cheaper or better-worded seats, 6 tries each: python seats.py
import json, os, re, sys, contextlib, io
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "../../../tools"))
sys.argv = ["x", "v1"]; import run as R
from role_run import call_many
from build import W, N, plain
RUN = os.path.relpath(os.path.join(H, "runs/seats")); os.makedirs(os.path.join(RUN, "answers"), exist_ok=True)
plan = json.load(open(os.path.join(H, "runs/v1/answers/plan.txt"), encoding="utf-8")) if False else R.parse(open(os.path.join(H, "runs/v1/answers/plan.txt"), encoding="utf-8").read())
C = {c["agent"]: c for c in plan["calls"]}
def tries(tag, prompt, model="haiku", n=6):
    jobs = [{"role": tag, "model": model, "prompt": prompt, "out": os.path.join(RUN, "answers", f"{tag}_{i}.txt"), "effort": "low"} for i in range(n)]
    todo = [j for j in jobs if not os.path.exists(j["out"])]
    if todo: call_many(todo, run=RUN)
    out = []
    for j in jobs:
        try: out.append(R.parse(open(j["out"], encoding="utf-8").read()))
        except (OSError, ValueError): out.append({})
    return out

# a) folds: which words the paper folds on
WANT = {16, 20, 22, 25, 26, 27, 29}
folds_rule = """You set the timing of ONE thing in a video: a sheet of paper folds in half, once per chosen word.
The narrator's words, as number:word : """ + R.words(13, 32) + """
The paper must reach fold SEVEN exactly when 'Seven folds' is said. Count the folds: fold 1 on 'Two', fold 2 on 'Four', fold 3 on 'Eight' (8 layers are 3 folds). Folds 4 to 7 happen on the words that follow that say it keeps doubling, up to and including 'Seven'.
Work it out step by step, then give the answer on the last line as only JSON: {"ons": [seven word numbers]}"""
last = lambda t: t
def lastjson(tag, prompt, model="haiku", n=6):
    jobs = [{"role": tag, "model": model, "prompt": prompt, "out": os.path.join(RUN, "answers", f"{tag}_{i}.txt"), "effort": "low"} for i in range(n)]
    todo = [j for j in jobs if not os.path.exists(j["out"])]
    if todo: call_many(todo, run=RUN)
    out = []
    for j in jobs:
        m = re.findall(r"\{[^{}]*\}", open(j["out"], encoding="utf-8").read()) if os.path.exists(j["out"]) else []
        try: out.append(json.loads(m[-1]))
        except (IndexError, ValueError): out.append({})
    return out
res = {}
near = lambda got: sum(any(abs(g - w) <= 1 for g in got) for w in WANT)
for tag, got in [("folds, as run (director names the words)", tries("folds_as_run", R.stage_prompt("folds", C["folds"], "one whole flat sheet"))),
                 ("folds, rule with the count, step by step", lastjson("folds_rule", folds_rule))]:
    res[tag] = [near(a.get("ons") or []) for a in got]
# b) compare: which things stand beside the column
old = R.stage_prompt("compare", C["compare"], "a narrow column at fold 10")
new = old.replace("which of HAND, YOU, HOUSE, TALLEST BUILDING appear, comma separated", "which of HAND, YOU, HOUSE, TALLEST BUILDING appear at any time while the column stands, also later than your moment, comma separated: the column must have something to beat, so every thing the script compares with, and the steps YOU and HOUSE between them")
for tag, p in [("compare, as run", old), ("compare, better wording", new)]:
    res[tag] = [sum(t in str(a.get("show", "")).upper() for t in ["YOU", "HOUSE", "TALLEST BUILDING"]) for a in tries(tag.replace(",", "").replace(" ", "_"), p)]
# c) typesetter: the three screens whose lines came out worse
batch = [(62, 70), (106, 119), (119, 126)]; painted = {66, 67}
painted = set()
LITTLE = set("a an and as at be but by for from he i if in is it its me my no of on or our she so than that the their then they this to was we were with you your".split())
def faults(ans):
    bad = 0
    for s in ans.get("screens", []):
        for ln in s.get("lines", []):
            if all(plain(W[i]["w"]) in LITTLE for i in ln): bad += 1
        flat = [i for ln in s.get("lines", []) for i in ln]; starts = {ln[0] for ln in s.get("lines", []) if ln}
        if 125 in flat and 125 in starts: bad += 1            # "fold / seven"
        if 110 in flat and 110 in starts: bad += 1            # "small / thing"
    return bad if ans.get("screens") else 9
old = R.type_prompt(batch, painted)
new = old.replace("- Every number:word", "- Never part two words that are one thing: a number and its noun (fold seven), a describing word and its noun (small thing).\n- Before you answer, look at each line: if every word in it is a little word, join it to the next line.\n- Every number:word")
for tag, p in [("type, as run", old), ("type, two more rules", new)]:
    res[tag] = [faults(a) for a in tries(tag.replace(",", "").replace(" ", "_"), p)]
json.dump(res, open(os.path.join(H, "seats.json"), "w"), indent=1); print(json.dumps(res))
