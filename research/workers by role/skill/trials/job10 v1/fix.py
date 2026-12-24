exec(open("research/workers by role/skill/trials/job10 v1/run.py",encoding="utf-8").read())
L=lambda n:json.load(open(D+"/"+n,encoding="utf-8"))
c,s,h=L("cards.role.json"),L("stress.role.json"),L("holds.role.json")
save("subtitles.before_fix.json",join(c,s,h))
for n in ("cards","stress","holds"): save(n+".before_fix.json",L(n+".role.json"))
NOTE="The cards are too long to read on a phone: at most 2 words on a card."
SHEET=SHEET.replace("1 to 4 words","1 to 2 words")
P=dict(ROLE); P["cards"]=P["cards"].replace("1 to 4 words","1 to 2 words")
t0=time.time()
pc=P["cards"]+"\n\nYOUR FILE AS IT IS:\n%s\n\nTHE USER'S NOTE: %s\nChange only what this needs, answer with the whole file."%(json.dumps(c),NOTE)
c2=run(["cards"],{"cards":pc},"_fix")["cards"]
for rnd in (1,2):
    F=check_cards(c2,2); print("cards faults round",rnd,F)
    if not F: break
    c2=repair("cards",c2,F,P,"_fix_r%d"%rnd)
save("cards.role.json",c2)
old={r["id"]:r["to"] for r in c["cards"]}; new={r["id"]:r["to"] for r in c2["cards"]}
changed=[k for k in new if old.get(k)!=new[k]]; gone=[k for k in old if k not in new]
split_needless=[k for k,v in old.items() if IX[v]-IX["w"+k[1:]]<2 and new.get(k)!=v]
print("old",len(old),"new",len(new),"changed/new",changed,"gone",gone,"short cards touched though they obeyed:",split_needless)
P["holds"]=holds_order(c2)
ph=P["holds"]+"\n\nYOUR FILE AS IT WAS (for the old cards):\n%s\n\nWHAT CHANGED: the cards were cut to at most 2 words. New or changed cards: %s. Removed ids: %s.\nKeep your rows for unchanged cards, change only what this needs, answer with the whole file."%(json.dumps(h),", ".join(changed),", ".join(gone) or "none")
h2=run(["holds"],{"holds":ph},"_fix")["holds"]
for rnd in (1,2,3):
    F=checks(c2,s,h2,2); print("faults:",F)
    if not F or rnd==3: break
    h2=repair("holds",h2,F,{"holds":ph},"_fix_h%d"%rnd)
save("holds.role.json",h2); out=join(c2,s,h2); save("subtitles.json",out)
om={r["card"]:r["stay"] for r in h["holds"]}
kept=[k for k in new if old.get(k)==new[k]]
print("unchanged cards",len(kept),"whose hold moved:",[(r["card"],om[r["card"]],r["stay"]) for r in h2["holds"] if r["card"] in kept and om[r["card"]]!=r["stay"]])
for x in out: print(x["start"],x["end"],x["text"],"["+x.get("stress","")+"]")
print("fix seconds",round(time.time()-t0,1))
