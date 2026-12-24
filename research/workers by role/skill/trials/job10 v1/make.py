exec(open("research/workers by role/skill/trials/job10 v1/run.py",encoding="utf-8").read())
t0=time.time()
P=dict(ROLE)
a=run(["cards","stress"],P,"")
c,s=a["cards"],a["stress"]
for rnd in (1,2):
    fc,fs=check_cards(c,4),check_stress(s)
    print("round",rnd,"faults before holds:",fc+fs)
    if not fc and not fs: break
    if fc: c=repair("cards",c,fc,P,"_r%d"%rnd)
    if fs: s=repair("stress",s,fs,P,"_r%d"%rnd)
P["holds"]=holds_order(c)
h=run(["holds"],P,"")["holds"]
for rnd in (1,2,3):
    F=checks(c,s,h,4); print("faults:",F)
    if not F or rnd==3: break
    own={f.split(":")[0] for f in F}
    if "holds" in own: h=repair("holds",h,F,P,"_r%d"%rnd)
    else: c=repair("cards",c,F,P,"_j%d"%rnd)
save("cards.role.json",c);save("stress.role.json",s);save("holds.role.json",h)
out=join(c,s,h);save("subtitles.json",out)
for x in out: print(x["start"],x["end"],x["text"],"["+x.get("stress","")+"]")
print("seconds",round(time.time()-t0,1))
