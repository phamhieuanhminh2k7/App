"""the notes of works 2-4 turned into rules again by Sonnet (Haiku had turned one round); Haiku's kept in haiku_rules.json for the comparison"""
from works import *
old = {}
for n in ("2","3","4"):
    w=work(n); st=Store(range(1,int(n))); inp=w["input"]; old[n]=[{k:x.get(k) for k in ("text","row","part","rule","check","already")} for x in w["notes"]]
    got=many([lambda x=x: take(RUN+"/"+n,inp,w["rows"],x,st.rules) for x in w["notes"]]); w["rules"]=[]
    for x,(r,d) in zip(w["notes"],got):
        known=bool(r.get("already")); x.update({"part":r["part"],"rule":r["rule"],"check":r.get("check"),"already":known})
        if not known: w["rules"].append({"part":r["part"],"rule":r["rule"],"check":r.get("check"),"from":n})
    w["loosened"]=calibrate(inp,w["rows"],st.rules+w["rules"],[x["rule"] for x in w["notes"] if not x["applied"]]); save(f"{H}/works/{n}.json",w)
    print("WORK",n); [print("  ",r["part"],"|",r["rule"],"|",r["check"]) for r in w["rules"]]; print("  loosened",[(x["was"],x["check"]) for x in w["loosened"]])
save(H+"/haiku_rules.json",old)
print("HAIKU"); [print(n,x["text"][:80],"->",x["part"],"|",x["rule"],"|",x["check"],x["already"]) for n in ("3","4") for x in old[n]]
