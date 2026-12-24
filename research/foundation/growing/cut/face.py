"""the cheap cut laid blind against SONNET'S FIRST TRY on the same talk with the same store (not against the version after the notes). python face.py"""
import sys; sys.path.insert(0, "research/foundation/growing/cut"); from table import *
import curve as C, collections
def go():
    R = [r for r in lines("curve.jsonl") if r["part"] == "whole" and r.get("cut")]; done = {(r["k"], r["held"], r["who"], r["run"]) for r in lines("face.jsonl")}; S = collections.defaultdict(list)
    for r in R:
        if r["who"] == "sonnet": S[(r["k"], r["held"])].append(r)
    def one(r):
        s = S[(r["k"], r["held"])]; s = s[r["run"] % len(s)]; t = talk(r["held"])
        b = f"{JOB} The worker chose the story, the sentences, their order and the exact edges. The stories in this talk:\n{stories(t)}\nThe results are given as text with the seconds of the short."
        j = judge_pair(D + "/runs/face", "face", r["cut"], s["cut"], b, read(D + "/taste.md"), images=False)
        C.line("face.jsonl", {"k": r["k"], "held": r["held"], "who": r["who"], "run": r["run"], "verdict": j.get("verdict"), "approve": j.get("approve"), "sonnet_approve": j.get("other_approve"), "why": j.get("why"), "dollars": j["dollars"]})
    many([lambda r=r: one(r) for r in R if r["who"] != "sonnet" and S.get((r["k"], r["held"])) and (r["k"], r["held"], r["who"], r["run"]) not in done and r["k"] > 0], 5)
if __name__ == "__main__":
    go(); g = collections.defaultdict(list)
    for r in lines("face.jsonl"): g[(r["who"], r["k"])].append(r)
    for k in sorted(g): v = g[k]; c = collections.Counter(x["verdict"] for x in v); print(k, len(v), dict(c), "yes", m([x["approve"] for x in v]), "sonnet yes", m([x["sonnet_approve"] for x in v]))
