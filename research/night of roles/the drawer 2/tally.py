# the table of the ways from the run folders: python tally.py
import json, os
H = os.path.dirname(os.path.abspath(__file__))
def cost(*runs):
    d = s = 0
    for r in runs:
        for l in open(f"{H}/runs/{r}/ledger.jsonl", encoding="utf-8"): x = json.loads(l); d += x["dollars"]; s += x["seconds"]
    return d, s
def code(*runs):
    return [sum(not v for v in json.load(open(f"{H}/runs/{r}/faults.json", encoding="utf-8")).values()) for r in runs]
for name, runs in [("a", ["a1", "a2"]), ("b", ["b1", "b2"]), ("c", ["c1", "c2"]), ("d_a", ["d_a1", "d_a2"]), ("d_b", ["d_b1", "d_b2"]), ("d_c", ["d_c1", "d_c2"]), ("f", ["b1_opus"]), ("g", ["g1"]), ("cold", ["cold"]), ("cold retry", ["d_cold"])]:
    d, s = cost(*runs); print(name, code(*runs), f"${d / len(runs):.3f} a run, {s / len(runs):.0f} model s")
