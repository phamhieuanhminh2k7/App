# written before any worker was called. Code makes words, sentences, card text and seconds.
import re, json
T="So(0.2) here's(0.5) the(0.8) thing.(1.0) Nobody(1.8) reads(2.3) the(2.7) manual.(2.9) Not(3.9) once.(4.2) I(5.0) checked(5.2) forty(5.7) houses(6.1) and(6.7) found(6.9) thirty-nine(7.3) manuals(8.1) still(8.8) sealed.(9.2) One(10.3) was(10.6) under(10.8) a(11.2) plant.(11.4) The(12.6) plant(12.8) was(13.3) doing(13.5) great.(13.9) Read(15.2) the(15.6) manual,(15.8) or(16.6) buy(16.9) a(17.2) plant.(17.4) Your(18.4) call.(18.7)"
END=19.5
W=[{"id":"w%02d"%i,"word":w,"t":float(t)} for i,(w,t) in enumerate(re.findall(r"(\S+?)\(([\d.]+)\)",T),1)]
IX={w["id"]:i for i,w in enumerate(W)}
S=[];cur=[]
for w in W:
    cur.append(w["id"])
    if w["word"][-1] in ".?!": S.append(cur);cur=[]
SENT={"s%02d"%i:s for i,s in enumerate(S,1)}
SOF={w:k for k,v in SENT.items() for w in v}
FUNC={"a","the","of","or","and","was","i","so","here's","your","under"}
def parse(text):
    a,b=text.find("{"),text.rfind("}")
    return json.loads(text[a:b+1])

def check_cards(d,maxw):
    F=[];seen=[]
    rows=d.get("cards",[]) if d else []
    if not rows: return ["cards: the file has no cards"]
    for r in rows:
        a,b=r.get("from"),r.get("to")
        if a not in IX or b not in IX or IX[b]<IX[a]: F.append("cards: row %s has a bad from/to"%r);continue
        ids=[w["id"] for w in W[IX[a]:IX[b]+1]];seen+=ids
        if r.get("id")!="c"+a[1:]: F.append("cards: card from %s must have id c%s, has %s"%(a,a[1:],r.get("id")))
        if len(ids)>maxw: F.append("cards: at %.1fs card %s has %d words, at most %d"%(W[IX[a]]["t"],r.get("id"),len(ids),maxw))
        if SOF[a]!=SOF[b]: F.append("cards: at %.1fs card %s joins two sentences (%s ends %s)"%(W[IX[a]]["t"],r.get("id"),SOF[a],SENT[SOF[a]][-1]))
    want=[w["id"] for w in W]
    if seen!=want:
        miss=[x for x in want if x not in seen];dup=sorted({x for x in seen if seen.count(x)>1})
        F.append("cards: every word once and in order; missing %s, twice %s%s"%(miss,dup,"" if miss or dup else ", order wrong"))
    return F

def check_stress(d):
    F=[];rows=d.get("stress",[]) if d else []
    if not rows: return ["stress: the file has no stressed words"]
    used=[]
    for r in rows:
        s,w=r.get("sentence"),r.get("word")
        if s not in SENT or w not in SENT.get(s,[]): F.append("stress: word %s is not in sentence %s"%(w,s));continue
        used.append(s)
        x=W[IX[w]]["word"].strip(".,").lower()
        if x in FUNC: F.append("stress: at %.1fs '%s' is a small joining word and carries no point"%(W[IX[w]]["t"],x))
    for s in sorted(set(used)):
        if used.count(s)>1: F.append("stress: sentence %s has %d stressed words, at most 1"%(s,used.count(s)))
    return F

def join(cards,stress,holds):
    st={r["word"] for r in stress.get("stress",[])}
    h={r.get("card"):r.get("stay") for r in holds.get("holds",[])}
    rows=cards["cards"];out=[]
    for i,r in enumerate(rows):
        ids=[w["id"] for w in W[IX[r["from"]]:IX[r["to"]]+1]]
        start=W[IX[r["from"]]]["t"];nxt=W[IX[rows[i+1]["from"]]]["t"] if i+1<len(rows) else END
        last=W[IX[r["to"]]]["t"]
        end=nxt if h.get(r["id"])=="until_next" else min(nxt,round(last+0.7,2))
        c={"start":start,"end":end,"text":" ".join(W[IX[x]]["word"] for x in ids)}
        s=[W[IX[x]]["word"] for x in ids if x in st]
        if s: c["stress"]=s[0].strip(".,")
        out.append(c)
    return out

def check_holds(d,cards):
    F=[];rows=d.get("holds",[]) if d else []
    ids=[r["id"] for r in cards["cards"]]
    got=[r.get("card") for r in rows]
    if got!=ids: F.append("holds: one row per card in order; missing %s, unknown %s"%([x for x in ids if x not in got],[x for x in got if x not in ids]))
    for r in rows:
        if r.get("stay") not in ("until_next","clear"): F.append("holds: card %s stay must be until_next or clear"%r.get("card"))
    return F

def check_joined(out):
    F=[]
    for i,c in enumerate(out):
        nxt=out[i+1]["start"] if i+1<len(out) else END
        if c["end"]>nxt+1e-9: F.append("cards: %.1fs card overlaps the next"%c["start"])
        if c["end"]-c["start"]<0.3-1e-9:
            F.append(("cards" if nxt-c["start"]<0.3 else "holds")+": at %.1fs card '%s' is on screen under 0.3 s"%(c["start"],c["text"]))
    if " ".join(c["text"] for c in out)!=" ".join(w["word"] for w in W): F.append("cards: joined text differs from the transcript")
    return F
