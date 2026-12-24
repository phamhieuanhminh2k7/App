from works import *
w=work(1); inp=w["input"]; N=[{"row":"a","text":"the coffee at the start is still too small and floating in the middle, i asked for it big. make it fill most of the width and sit low, like the cup at the end"},{"row":"e","text":"the last coffee pops up the second the jar goes, no pause at all. leave the screen empty for a little breath first, and the other gaps feel a bit rushed too"},{"row":"d","text":"love the jar but i don't want coins, not falling in and not piled up inside. just show the jar filling up with plain colour"}]
for x,(r,d) in zip(N,many([lambda x=x: take(RUN+"/1",inp,w["rows"],x,w["rules"]) for x in N])):
    known=bool(r.get("already")); w["notes"].append({"text":x["text"],"row":x["row"],"part":r["part"],"rule":r["rule"],"check":r.get("check"),"round":3,"already":known,"applied":False,"standin":True})
    if not known: w["rules"].append({"part":r["part"],"rule":r["rule"],"check":r.get("check"),"from":"1"})
save(H+"/works/1.json",w)
for r in w["rules"]: print(r["part"],"|",r["rule"],"|",r["check"])
