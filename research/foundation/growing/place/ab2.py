import sys; sys.path.insert(0,"research/foundation/growing/place")
from curve import *
import cheap
def one(p,k,h):
    st=store(k); ok=work(h)["rows"]; m,S=sent_of(h)
    if p=="moments": a=moments(h,st); rows=[{"moment":x,"sentence":m[x]} for x in a["moments"]]; g=2*len(pairs(rows,ok))/max(1,len(rows)+len(ok)); return g,not a["first"],any(m[x]==len(S) for x in a["moments"]),len(rows),a
    a={"timing":timing,"placing":placing}[p](h,st,raw(ok)); r=finish(h,a["rows"]); return agree(p,r,ok),not a["first"],1,len(r),a
for rules,eff in(("own + card in the examples",None),("own + card + habits",None)):
    OPT.update(rules="own",effort=eff,card_in_moments=True,habits="habits" in rules)
    for p in("moments","timing","placing"):
        r=many([lambda k=k,h=h:one(p,k,h) for k in(2,3) for h in("4","5","10") for _ in range(4)]); n=len(r); d={"rules":rules,"effort":eff,"part":p,"runs":n,"agree":round(sum(x[0] for x in r)/n,2),"valid_first":sum(x[1] for x in r)/n,"last_sentence_has_one":sum(x[2] for x in r)/n,"things":sum(x[3] for x in r)/n,"dollars":round(sum(x[4]["dollars"] for x in r)/n,5),"seconds":round(sum(x[4]["seconds"] for x in r)/n,1)}
        print(d,flush=True); put("ab.jsonl",d)
