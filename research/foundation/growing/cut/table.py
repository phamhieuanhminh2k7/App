"""all numbers of RESULT.md out of the jsonl files. python table.py [curve|drift]"""
import sys; sys.path.insert(0, "research/foundation/growing/cut"); from block import *
import collections
def lines(f): return [json.loads(l) for l in open(f"{D}/{f}", encoding="utf-8")] if os.path.exists(f"{D}/{f}") else []
def m(v): v = [x for x in v if x is not None]; return round(sum(v) / len(v), 2) if v else None
def curve():
    R = lines("curve.jsonl"); g = collections.defaultdict(list)
    for r in R: g[(r["part"], r["who"], r["k"])].append(r)
    for key in sorted(g):
        v = g[key]; c = collections.Counter(x["verdict"] for x in v if x["verdict"]); n = sum(c.values())
        print(f"{key[0]:9} {key[1]:6} k{key[2]} n{len(v):3} agree {m([x['agree'] for x in v])} rules_broken {m([x['rules_broken'] for x in v])} valid_first {m([x['valid_first'] for x in v])} judged {n} better {c['better']} level {c['level']} worse {c['worse']} yes {m([x['approve'] for x in v])}" + (f" story {m([x['same_story'] for x in v])} first {m([x['same_first'] for x in v])} edges {m([x['edges'] for x in v])} valid {m([x.get('valid') for x in v])} approved-yes {m([x.get('other_approve') for x in v])}" if key[0] == "whole" else "") + f" $ {m([x['dollars']*100 for x in v])}c {m([x['seconds'] for x in v])} s")
if __name__ == "__main__": curve()
