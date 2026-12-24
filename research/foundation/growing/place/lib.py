import sys; sys.path.insert(0,"research/foundation/growing")
from common import *
from PIL import Image, ImageDraw, ImageFont, ImageChops
H="research/foundation/growing/place/"; RUN=H+"run"
VIS=["effects","objects","marks","signs","transitions","stickers"]; SECT=VIS+["sounds"]
CARDS={}; ALL={}
for f in sorted(os.listdir("resources/cards")):
    for c in load("resources/cards/"+f):
        ALL[c["id"]]=c
        if c["section"] in SECT: CARDS[c["id"]]=c
CELLS=["top-left","top-middle","top-right","middle-left","middle","middle-right","bottom-left","bottom-middle","bottom-right"]
CX={"left":.25,"middle":.5,"right":.75}; CY={"top":.23,"middle":.44,"bottom":.64}
def centre(p):
    a=p.split("-"); return (.5,.44) if p in("middle","full") else (CX[a[1]],CY[a[0]])
def col(p): return "middle" if p in("middle","full") else p.split("-")[1]
INP={i["id"]:i for i in load(H+"inputs.json")}
def words(i): return times(INP[i]["script"])
def sentences(W):
    out,cur=[],[]
    for w in W:
        cur.append(w)
        if w["w"][-1] in ".!?": out.append(cur); cur=[]
    if cur: out.append(cur)
    return out
def script(i,short=False):
    L=[]
    for n,s in enumerate(sentences(words(i)),1):
        L.append(f"S{n} [{s[0]['from']:.1f}-{s[-1]['to']:.1f} s] "+(" ".join(w["w"] for w in s) if short else " ".join(f"{w['i']}:{w['w']}" for w in s)))
    return "\n".join(L)
def sent_of(i):
    m={}; S=sentences(words(i))
    for n,s in enumerate(S,1):
        for w in s: m[w["i"]]=n
    return m,S
# ---------- the picture of a card
def cut(cid,_c={}):
    if cid in _c: return _c[cid]
    c=CARDS[cid]; s=c["section"]
    if s=="objects": im=Image.open("resources/files/objects/"+cid+".png").convert("RGBA"); im=im.crop(im.getchannel("A").point(lambda a:255 if a>40 else 0).getbbox())
    else:
        im=Image.open(f"resources/pictures/{cid}.jpg").convert("RGB")
        if s=="signs": im=im.crop((82,165,188,271))
        elif s=="stickers" and cid not in("bars-on-footage","spoken-words-large","marker-drawing"): im=im.crop({"number-card":(64,200,206,314),"number-sticker":(62,208,208,325),"picture-sticker":(70,236,200,380),"price-tag-paper":(56,205,212,362)}.get(cid,(40,192,248,345)))
        elif "speaker" in c["looks"] or cid in("label-with-pointer","label-tape","ring-on-footage","box-on-footage","freeze-and-circle","freeze-and-arrow","screen-pointer"): im=im.crop((40,30,240,330))
        elif s in("stickers","transitions") or cid in("dive-into","living-cells","heat-waves","two-pictures","before-after-wipe"): im=im.crop((10,60,260,420))
        else:                                                # plain ground: every row's left edge is its ground
            left=im.crop((1,0,2,480)).resize((270,480)); d=ImageChops.difference(im,left).convert("L"); a=d.point(lambda v:0 if v<14 else min(255,v*6)); bb=d.point(lambda v:255 if v>30 else 0).getbbox()
            im=im.convert("RGBA"); im.putalpha(a); im=im.crop(bb or (0,0,270,480))
        im=im.convert("RGBA")
    if im.width>600: im=im.resize((600,round(im.height*600/im.width)))
    _c[cid]=im; return im
F=lambda n,b=False: ImageFont.truetype("C:/Windows/Fonts/"+("arialbd.ttf" if b else "arial.ttf"),n)
def box(r):
    if CARDS[r["card"]]["section"]=="transitions": return (0,0,1,1)
    im=cut(r["card"]); w=min(1,r["size"]); h=w*im.height/im.width*1080/1920
    if h>.7: w*=.7/h; h=.7
    cx,cy=centre(r["place"]); x=min(max(cx-w/2,.02),max(.02,.98-w)); y=min(max(cy-h/2,.05),max(.05,.78-h)); return (x,y,x+w,y+h)
def still(r,W,S,w=240):
    h=round(w*16/9); im=Image.new("RGB",(w,h),(228,228,231)); g=ImageDraw.Draw(im)
    sec=CARDS[r["card"]]["section"]
    if sec=="transitions": g.rectangle((20,h*.35,w-20,h*.35+46),fill=(60,60,70)); g.text((28,h*.35+6),"CHANGE OF PICTURE",font=F(13,1),fill="white"); g.text((28,h*.35+24),r["card"],font=F(14),fill="white")
    else:
        b=box(r); p=cut(r["card"]); p=p.resize((max(4,round((b[2]-b[0])*w)),max(4,round((b[3]-b[1])*h)))); im.paste(p,(round(b[0]*w),round(b[1]*h)),p)
    s=S[r["sentence"]-1]; k=[x["i"] for x in s].index(r["moment"]) if r["moment"] in [x["i"] for x in s] else 0
    part=s[max(0,k-3):max(0,k-3)+7]; lines,cur=[], ""
    for x in part:
        if g.textlength(cur+" "+x["w"],font=F(17,1))>w-20: lines.append(cur); cur=x["w"]
        else: cur=(cur+" "+x["w"]).strip()
    lines.append(cur)
    for n,l in enumerate(lines[:3]): g.text(((w-g.textlength(l,font=F(17,1)))/2,h*.8+n*20),l,font=F(17,1),fill=(20,20,20))
    if r.get("sound"): g.rectangle((4,h-22,w-4,h-3),fill=(70,90,130)); g.text((8,h-20),"SOUND: "+r["sound"][6:],font=F(13),fill="white")
    return im
def picture(i,rows,out=None,w=240):
    W=words(i); _,S=sent_of(i); rows=sorted(rows,key=lambda r:r["from"]); ims=[still(r,W,S,w) for r in rows]; n=max(1,-(-len(ims)//6)); WW=6*(w+6); hh=round(w*16/9)+26; end=W[-1]["to"]
    P=Image.new("RGB",(WW,n*hh+150),(150,150,150)); g=ImageDraw.Draw(P)
    for k,(r,im) in enumerate(zip(rows,ims)):
        x,y=k%6*(w+6)+3,k//6*hh; P.paste(im,(x,y+24)); g.text((x+2,y+4),f"{r['id'].upper()}   {r['from']:.1f} - {r['to']:.1f} s",font=F(16,1),fill=(0,0,0))
    y=n*hh+6; X=lambda t:10+t/end*(WW-20)
    g.text((10,y),f"THE WHOLE VIDEO, {end:.0f} s: white and grey stripes = its sentences; blue = something on screen; dark dot = a sound",font=F(14,1),fill=(0,0,0)); y+=22
    for m,s in enumerate(S):
        g.rectangle((X(s[0]["from"]),y,X(s[-1]["to"]),y+110),fill=(245,245,245) if m%2 else (215,215,215)); g.text((X(s[0]["from"])+2,y+92),f"{s[0]['from']:.0f}",font=F(13),fill=(90,90,90))
    lanes=[]
    for r in rows:
        k=next((k for k,t in enumerate(lanes) if t<=r["from"]),len(lanes)); lanes[k:k+1]=[r["to"]]; yy=y+4+min(k,3)*22
        g.rectangle((X(r["from"]),yy,max(X(r["to"]),X(r["from"])+4),yy+19),fill=(50,100,190)); g.text((X(r["from"])+3,yy+2),r["id"].upper(),font=F(14,1),fill="white")
        if r.get("sound"): g.ellipse((X(r["from"])-1,yy+22,X(r["from"])+9,yy+32),fill=(20,20,40))
    if not rows: g.text((20,60),"(nothing on screen in this video)",font=F(20),fill=(0,0,0))
    if out: P.save(out)
    return P
# ---------- rows
LET="abcdefghijklmnopqrstuvwxyz"
def finish(i,raw):
    """what a worker wrote -> whole rows: code works out every number"""
    W=words(i); m,S=sent_of(i); out=[]
    for r in raw:
        q=dict(r); mo,a,b=int(q["moment"]),int(q["from_word"]),int(q["to_word"]); q.update(moment=mo,from_word=a,to_word=b)
        c=CARDS[q["card"]]; q["section"]=c["section"]; q["from"]=W[a]["from"]; q["to"]=round(W[a]["from"]+.7,2) if c["section"]=="transitions" else W[b]["to"]
        q["size"]=1.0 if c["section"]=="transitions" else round(float(q["size"]),2)
        if c["section"]=="transitions": q["place"]="full"
        s=S[m[mo]-1]; q["word"]=W[mo]["w"]; q["sentence"]=m[mo]; q["last_sentence"]=m[mo]==len(S); q["until_sentence_end"]=c["section"]=="transitions" or b==S[m[b]-1][-1]["i"]; q["column"]=col(q["place"])
        q["sound"]=q.get("sound") or None; out.append(q)
    out.sort(key=lambda r:(r["from"],r["moment"]))
    for k,r in enumerate(out): r["id"]=LET[k] if k<26 else f"z{k}"
    return out
def shape(i,raw):
    """faults of the form, before anything is computed"""
    n=len(words(i)); f=[]
    if not isinstance(raw,list): return ["the answer must be a list of rows"]
    for k,r in enumerate(raw):
        t=f"row {k+1}"
        if not isinstance(r,dict): f.append(t+" is no object"); continue
        for w in("moment","from_word","to_word"):
            v=r.get(w)
            if not isinstance(v,int) or not 0<=v<n: f.append(f"{t}: {w} must be a word number 0 to {n-1}")
        if r.get("card") not in CARDS or CARDS[r["card"]]["section"]=="sounds": f.append(f"{t}: there is no card '{r.get('card')}' that can be seen")
        if r.get("place") not in CELLS+["full"]: f.append(f"{t}: place must be one of {', '.join(CELLS)}")
        if not isinstance(r.get("size"),(int,float)) or not .08<=r["size"]<=1: f.append(f"{t}: size must be 0.08 to 1")
        if r.get("sound") and (r["sound"] not in CARDS or CARDS[r["sound"]]["section"]!="sounds"): f.append(f"{t}: there is no sound '{r['sound']}'")
        if isinstance(r.get("from_word"),int) and isinstance(r.get("to_word"),int) and r["to_word"]<r["from_word"]: f.append(f"{t}: to_word lies before from_word")
    return f
def clash(rows):
    f=[]
    for r in rows:
        if r["section"]!="transitions" and r["to"]-r["from"]<.6: f.append(f"row {r['id']} ({r['card']}) stands only {r['to']-r['from']:.1f} s: too short to see")
    v=[r for r in rows if r["section"]!="transitions"]
    for k,a in enumerate(v):
        for b in v[k+1:]:
            if min(a["to"],b["to"])-max(a["from"],b["from"])>.1:
                A,B=box(a),box(b); o=max(0,min(A[2],B[2])-max(A[0],B[0]))*max(0,min(A[3],B[3])-max(A[1],B[1]))
                if o>.25*min((A[2]-A[0])*(A[3]-A[1]),(B[2]-B[0])*(B[3]-B[1])): f.append(f"rows {a['id']} ({a['card']}) and {b['id']} ({b['card']}) lie on each other at the same time")
    return f
def hit(r,w): return all((r.get(k) in v) if isinstance(v,list) else r.get(k)==v for k,v in (w or {}).items())
def test(v,op,x):
    try: return {"min":lambda:v>=x-.001,"max":lambda:v<=x+.001,"in":lambda:v in x,"not_in":lambda:v not in x,"equals":lambda:v==x}[op]()
    except TypeError: return False
def run_check(c,rows):
    """the closed form of METHOD.md -> faults"""
    R=[r for r in rows if hit(r,c.get("where"))]; op,x=c["op"],c["value"]; say=f"{op} {x}"
    if "field" in c: return [f"row {r['id']} ({r['card']}): {c['field']} is {r.get(c['field'])}, must be {say}" for r in R if not test(r.get(c["field"]),op,x)]
    if "count" in c:
        n=len(R) if c["count"]=="rows" else len({r.get(c["count"][9:]) for r in R if r.get(c["count"][9:])}) if c["count"].startswith("distinct:") else sum(bool(r.get(c["count"][7:])) for r in R)
        return [] if test(n,op,x) else [f"{c['count']} {c.get('where') or ''} is {n}, must be {say}"]
    if "gap" in c:
        Q=sorted((r for r in R if r["section"]!="transitions"),key=lambda r:r["from"]); return [f"between row {a['id']} and row {b['id']} there are {b['from']-a['to']:.1f} s, must be {say}" for a,b in zip(Q,Q[1:]) if not test(b["from"]-a["to"],op,x)]
    if "length" in c: return [f"row {r['id']} ({r['card']}) stands {r['to']-r['from']:.1f} s, must be {say}" for r in R if r["section"]!="transitions" and not test(r["to"]-r["from"],op,x)]
    k="first" if "first" in c else "last"
    if not R: return [f"there is no {k} row"]
    r=R[0 if k=="first" else -1]; return [] if test(r.get(c[k]),op,x) else [f"the {k} row ({r['id']}, {r['card']}): {c[k]} is {r.get(c[k])}, must be {say}"]
FIELDS=["card","section","place","column","size","sound","sentence","last_sentence","until_sentence_end","moment","from","to"]
def check_ok(c):
    if not isinstance(c,dict) or c.get("op") not in("min","max","in","not_in","equals") or "value" not in c: return "no op or value"
    kinds=[k for k in("field","count","gap","length","first","last") if k in c]
    if len(kinds)!=1: return "needs exactly one of field, count, gap, length, first, last"
    if kinds[0] in("field","first","last") and c[kinds[0]] not in FIELDS: return f"no such field {c[kinds[0]]}"
    if c.get("where") and any(k not in FIELDS for k in c["where"]): return "where names a field that does not exist"
    if kinds[0]=="count" and not(c["count"]=="rows" or re.match(r"(distinct|filled):(\w+)$",c["count"]) and c["count"].split(":")[1] in FIELDS): return "count must be rows, distinct:<field> or filled:<field>"
    if c["op"] in("in","not_in") and not isinstance(c["value"],list): return "in / not_in needs a list"
    if c["op"] in("min","max") and not isinstance(c["value"],(int,float)): return "min / max needs a number"
    return ""
def faults(i,raw,rules):
    f=shape(i,raw)
    if f: return f
    rows=finish(i,raw); f=clash(rows)
    for r in rules:
        if r.get("check"): f+=[x+f"  (rule: {r['rule']})" for x in run_check(r["check"],rows)]
    return f
# ---------- what a worker reads
def line(c,form="fits"): c=ALL[c]; return f"{c['id']}: {c['what']}"+(f". For: {c['fits']}" if form=="fits" else "")
def cards_text(ids,form="fits"):
    out=[]
    for s in dict.fromkeys(ALL[i]["section"] for i in ids): out.append(f"[{s}]"); out+=[line(i,form) for i in ids if ALL[i]["section"]==s]
    return "\n".join(out)
KEYS=("moment","card","from_word","to_word","place","size","sound")
def raw(rows): return [{k:r[k] for k in KEYS} for r in rows]
def row_line(r): return json.dumps({"moment":r["moment"],"word":r["word"],**{k:r[k] for k in KEYS if k!="moment"}},ensure_ascii=False)
JOB="""You place things on a video for one client. The video is 35 to 40 seconds, upright (1080 x 1920), a plain light grey ground; a narrator speaks and his words stand as a caption low in the picture. Nothing else is there: what you place is all the viewer sees beside the words."""
ROWS="""A ROW is one thing: {"moment": number of the word it is for, "card": id of a card, "from_word": number of the word on which it appears (at that word's beginning), "to_word": number of the word at whose end it disappears, "place": one of top-left, top-middle, top-right, middle-left, middle, middle-right, bottom-left, bottom-middle, bottom-right, "size": its width as a share of the picture's width (0.08 to 1), "sound": id of a sound card that is heard as it appears, or null}.
A transition card is a change of the whole picture: place "full", size 1. Words and numbers inside a card are filled in later."""
def rules_text(rules,part=None):
    R=[r for r in rules if part is None or r["part"]==part or r["part"]=="all"]
    return ("THE CLIENT'S RULES (from his notes on earlier videos; they stand above your own taste):\n"+"\n".join("- "+r["rule"] for r in R)) if R else "THE CLIENT'S RULES: none yet."
def store(k,drift=(),retire=False):
    """what the block kept from the first k works (and from the drift works named)"""
    W=[load(H+f"works/{n}.json") for n in list(range(1,k+1))+list(drift)]; rules=[]; shelf={}; gone=[]
    for w in W:
        for q in w["taken"]:
            if q.get("replaces"): rules=[r for r in rules if r["id"] not in q["replaces"]]
            if not q.get("same"): rules.append(q)
        if retire:                                                               # a rule that a later APPROVED work breaks is out of date
            for r in [r for r in rules if r.get("check") and r not in w["taken"] and run_check(r["check"],w["rows"])]: rules.remove(r); gone.append((w["id"],r["rule"]))
        for r in w["rows"]:
            shelf.setdefault(r["card"],[]).append((w["id"],r))
            if r["sound"]: shelf.setdefault(r["sound"],[]).append((w["id"],r))
    return {"works":W,"rules":rules,"shelf":shelf,"gone":gone}
def shelf_text(st,form="used"):
    out=[]
    for sec in SECT:
        ids=[c for c in st["shelf"] if ALL[c]["section"]==sec]
        if ids: out.append(f"[{sec}]")
        for c in sorted(ids,key=lambda c:-len(st["shelf"][c])):
            u=st["shelf"][c]
            if form=="name": out.append(c); continue
            t=line(c,"fits")
            if form in("used","all"):
                sn=lambda w,r: " ".join(x["w"] for x in sent_of(w)[1][r["sentence"]-1])
                t+=f" USED {len(u)} times: "+"; ".join(f'at "{r["word"]}" in "{sn(w,r)}"' for w,r in u[-3:])
            if form=="all":
                from collections import Counter
                p=Counter(r["place"] for _,r in u).most_common(1)[0][0]; z=sorted(r["size"] for _,r in u)[len(u)//2]; t+=f" USUALLY {p}, size {z}"
            out.append(t)
    return "\n".join(out) or "(empty)"
def example(w): return f"SCRIPT\n{script(w['id'])}\nAPPROVED ROWS\n"+("\n".join(row_line(r) for r in w["rows"]))
def examples(st,n=2):
    w=st["works"][-n:]; return "\n\n".join(f"EARLIER VIDEO {k+1}, approved by the client\n{example(x)}" for k,x in enumerate(w)) if w else ""
BRIEF="""an upright video of 35 to 40 seconds: a plain light grey ground, a narrator whose words stand as captions, and THINGS laid on it at chosen words (objects, marks, signs, small sounds). The worker's job was only to choose which moments get something, which thing, when it comes and goes, where it stands and how big. Every still is one thing at its moment with its seconds above it; under the stills a strip shows the whole video. This is a rough stand-in picture: do not judge drawing quality, cut-out edges or the placeholder words and numbers inside a thing. A thing stands above the caption and never covers it."""
def script_brief(i): return BRIEF+f"\nTHE SCRIPT: {INP[i]['script']}"
