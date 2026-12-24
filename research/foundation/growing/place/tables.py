import sys; sys.path.insert(0,"research/foundation/growing/place")
from lib import *
from collections import defaultdict
def lines(f): return [json.loads(l) for l in open(H+f,encoding="utf-8")] if os.path.exists(H+f) else []
av=lambda L:sum(L)/len(L) if L else float("nan")
def row(R):
    j=[r for r in R if r.get("verdict")]; return f"n={len(R):2} agree {av([r['agree'] for r in R]):.2f} valid1 {av([r['valid_first'] for r in R]):.0%} faults left {av([r['left']>0 for r in R]):.0%} taste ok {av([not r['taste_broken'] for r in R]):.0%} | judged {len(j):2} not worse {sum(r['verdict']!='worse' for r in j)} (better {sum(r['verdict']=='better' for r in j)}) approve {sum(bool(r['approve']) for r in j)} other_ok {sum(bool(r['other_approve']) for r in j)} | ${av([r['dollars'] for r in R]):.4f} {av([r['seconds'] for r in R]):.0f}s cov {av([r['coverage'] for r in R if r['coverage'] is not None]):.2f}"
C=lines("curve.jsonl"); X=lines("choose.jsonl")
print("== choosing: ways to hand over the database")
for f in dict.fromkeys((x["who"],x["way"],x["form"]) for x in X):
    for k in sorted({x["k"] for x in X}):
        R=[x for x in X if (x["who"],x["way"],x["form"])==f and x["k"]==k]
        if R:
            kn=sum(x["known"] for x in R); nw=sum(x["new"] for x in R); print(f"{f[0]:7}{f[1]:7}{f[2]:5} k={k} {row(R)} | known right {sum(x['right_known'] for x in R)}/{kn} new right {sum(x['right_new'] for x in R)}/{nw} new seen {sum(x['new_seen'] for x in R)} none said {sum(x['none_said'] for x in R)} sound {av([x['sound_same'] for x in R]):.2f}")
for p in("moments","timing","placing","whole"):
    print("==",p)
    for who in dict.fromkeys((r["who"],r.get("way"),r.get("tp"),r.get("tag")) for r in C if r["part"]==p):
        for k in sorted({r["k"] for r in C}):
            R=[r for r in C if r["part"]==p and (r["who"],r.get("way"),r.get("tp"),r.get("tag"))==who and r["k"]==k]
            if R: print(f"{str([x for x in who if x]):44} k={k} {row(R)}")
from collections import Counter
print("== taste broken by code, whole");
for who in("haiku","sonnet"):
    for k in(1,2,3,5,8): 
        R=[r for r in C if r["part"]=="whole" and r["who"]==who and r["k"]==k]; print(who,k,len(R),dict(Counter(t for r in R for t in r["taste_broken"])),"| judge:",dict(Counter(str(b)[:60] for r in R for b in r["broken"]).most_common(6)))
Dd=lines("drift.jsonl")
print("== drift")
for s in dict.fromkeys(d["stage"] for d in Dd):
    for h in("d1","d2","d3"):
        R=[d for d in Dd if d["stage"]==s and d["held"]==h]
        if R: print(s,h,row(R),dict(Counter(t for r in R for t in r["taste_broken"])))
print(spent(RUN))
