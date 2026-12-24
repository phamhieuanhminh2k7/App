"""my own check had forced the words 'cup', 'low', 'box' onto the pieces; taken off again"""
from families import *
f=load(H+"/families/5.json"); st=upto(5); run=H+"/runs/families5"
def one(p):
    i=p["id"]; r=ask(run,"fix "+i,"sonnet",draw_prompt(i,p["card"],st,0)+f"\n\nTHE PIECE AS IT IS:\n{read(H+'/'+p['file'])}\n\nCHANGE ONLY THIS: the props kind, level, levels only say WHICH shape or HOW full: never write their word (such as 'cup', 'car', 'low', 'box') anywhere."+(" And at p.s = 0 draw the thing bigger, at least 60% of the slot's height; the verdict sign must leave the thing mostly visible: put it in the lower third." if i=="thing" else "")+" Answer with the whole piece in the same form."); return i,code_of(r["text"],i),r["dollars"]
R=many([lambda p=p: one(p) for p in f["pieces"] if p["id"] in ("jar","thing","pair","row")]); C={p["id"]:p for p in f["pieces"]}
G=piece_faults([(i,i,C[i]["card"],c) for i,c,_ in R])
for i,c,d in R:
    print(i,[x[:3] for x in G[i]][:2],round(d,3)); f["dollars"]+=d
    if not any(x[0] in ("LOAD","CRASH") for x in G[i]): save(H+"/"+C[i]["file"],c); C[i]["faults"]=[x[:3] for x in G[i]]
save(H+"/families/5.json",f); print(f["dollars"])
from drawtest import strip, pic
J=[strip(p["id"],p["card"],read(H+"/"+p["file"])) for p in f["pieces"]]; ims=[pic(R["shots"],C[R["key"]]["card"]["states"]) for R in chrome(J)]; W=Image.new("RGB",(max(i.width for i in ims),262*len(ims)),(236,236,236)); [W.paste(i,(0,n*262)) for n,i in enumerate(ims)]; W.save(H+"/families/5.png")
