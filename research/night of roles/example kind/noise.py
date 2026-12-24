# How steady are the planners' own decisions? A second Opus run and a second Sonnet run (h2 passed almost nothing up) against the same judged spots;
# and how many of Opus's better spots each design actually asked Opus about.
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.stdout.reconfigure(encoding="utf-8")
import experiment as E
from judged import verdicts
V = [i for i in verdicts() if i["better"] in ("opus", "sonnet") and i["kind"] != "way in"]
def val(r, k):
    q = r["a"] in E.QUIET
    return q if k == "picture or nothing" else (q, None if q else r["a"], None if q else r.get("obj")) if k == "idea" else r.get("slant") if k == "slanted word" else r.get("big")
def loose(r, k): return (r["a"] in E.QUIET, None if r["a"] in E.QUIET else r.get("obj") or r["a"]) if k == "idea" else val(r, k)
got = n_o = got_loose = 0
for i in V:
    if i["better"] != "opus": continue
    n = i["script"]; O = E.expand(E.load(E.SCRIPTS[n][0])); O2 = E.expand(E.load(f"opus2_t{n}")); n_o += 1
    got += val(O2[i["m"]], i["kind"]) == val(O[i["m"]], i["kind"]); got_loose += loose(O2[i["m"]], i["kind"]) == loose(O[i["m"]], i["kind"])
print(f"a second Opus run repeats {got}/{n_o} of Opus's better decisions ({got_loose}/{n_o} counting the same object as the same idea)")
kindmap = {"picture or nothing": "picture", "idea": "picture", "slanted word": "slant", "huge word": "big"}
for d in ("f", "g", "g2", "h"):
    asked = hit = 0
    for n in "1234":
        j = json.load(open(os.path.join(H, "runs", f"x_{d}_{n}", "result.json"), encoding="utf-8")); info = j["info"]; F = {int(k): v for k, v in j["plan"].items()}
        if d == "f":
            a = json.loads(open(os.path.join(H, "runs", f"x_f_{n}", "answers", "take.txt"), encoding="utf-8").read().strip().strip("`").removeprefix("json"))
            A = {(int(m), "slant") for m in a.get("slant", {})} | {(int(m), "picture") for m in a.get("picture", [])}
        else: A = {(int(m), k) for m, ks in info["asked"].items() for k in ks}
        O = E.expand(E.load(E.SCRIPTS[n][0]))
        for i in V:
            if i["script"] == n and i["better"] == "opus" and (i["m"], kindmap[i["kind"]]) in A: asked += 1; hit += val(F[i["m"]], i["kind"]) == val(O[i["m"]], i["kind"])
    print(f"{d}: of Opus's better spots {asked} were put before Opus, and {hit} came out as Opus had them")

# cheap flags: could code have found the spots where Opus was better, without Opus?
import re
from talk import words
NUM = re.compile(r"\b(no|not|never|nobody|couldn't|cannot|one|two|three|six|half|hundred|fifteen|twelve|twenty|minute)\b", re.I)
better = [i for i in V if i["better"] == "opus"]
def twins(n): return E.expand(E.load(E.SCRIPTS[n][1])), {int(k): v for k, v in json.load(open(os.path.join(H, "runs", f"x_h2_{n}", "result.json"), encoding="utf-8"))["plan"].items()}
flags = {"two Sonnet runs disagree there": lambda i, a, b: val(a[i["m"]], i["kind"]) != val(b[i["m"]], i["kind"]),
         "number or 'not' in the sentence (slanted word only)": lambda i, a, b: i["kind"] == "slanted word" and bool(NUM.search(i["words"])),
         "Sonnet stayed on the speaker (picture only)": lambda i, a, b: i["kind"] == "picture or nothing" and a[i["m"]]["a"] in E.QUIET}
for name, f in flags.items():
    c = sum(f(i, *twins(i["script"])) for i in better); print(f"flag '{name}': finds {c}/{len(better)}")
allf = sum(any(f(i, *twins(i["script"])) for f in flags.values()) for i in better); print("all three together:", allf, "/", len(better))
spots = dis = neg = quiet = 0
for n in "1234":
    a, b = twins(n); W = words(E.TEXT if n == "1" else E.MORE[n])
    for m in E.script(n)[1]:
        q = m["m"]; quiet += a[q]["a"] in E.QUIET; neg += bool(NUM.search(" ".join(W[i]["w"] for i in range(m["from"], m["to"] + 1))))
        dis += (a[q]["a"] in E.QUIET) != (b[q]["a"] in E.QUIET) or a[q]["a"] != b[q]["a"] or a[q].get("slant") != b[q].get("slant"); spots += 1
print(f"moments {spots}: two runs disagree on {dis}, number/not in {neg}, Sonnet quiet in {quiet}")
