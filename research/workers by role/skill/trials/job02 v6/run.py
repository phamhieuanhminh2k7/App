import sys, os, json
sys.path.insert(0, "tools"); from role_run import call
HERE=os.path.dirname(os.path.relpath(__file__)); sys.path.insert(0, HERE)
import lib
ORDER='A 20 second comic in four panels: a cat waits for the fridge to open, tries to open it, fails, gets the milk by looking sad. One panel at a time, speech bubbles, the camera moves panel to panel.'
SHAPES='''A SHAPE is one of: {"type":"circle","cx":0,"cy":0,"r":10} | {"type":"ellipse","cx":0,"cy":0,"rx":10,"ry":5} | {"type":"rect","x":0,"y":0,"w":10,"h":10,"r":0} | {"type":"polygon","points":[[0,0],[10,0],[5,8]]} | {"type":"line","points":[[0,0],[10,10]]}, each with "fill" and/or "stroke" ("#rrggbb") and "width" for a stroke. y grows downwards. Shapes are painted in list order.'''
PARTFORM='''"parts": {"cat_body":[SHAPE...], "face_wait":[...], "face_try":[...], "face_fail":[...], "face_sad":[...], "fridge_closed":[...], "fridge_open":[...], "milk":[...]}
Coordinates of a part are its own: the point 0,0 is where the part stands on the floor (bottom middle), so the part is drawn at negative y. The cat_body and the four faces share the same 0,0 (a face is painted on top of cat_body).'''
PARTRULES='''- cat_body: at least 7 shapes, at least 2 of them polygon ears. At scale 1 it is 180 or wider and 350 to 800 high.
- each face_*: at least 4 shapes, two of them circles or ellipses (the eyes), wholly inside the box of cat_body, not painted only in the cat's body colour. The four faces look clearly different (waiting, straining, defeated, sad).
- fridge_closed: at least 4 shapes, 250 or wider, 650 to 1150 high at scale 1. fridge_open: at least 5 shapes, the same fridge with the door open.
- milk: at least 2 shapes, 100 to 350 high at scale 1.'''
def panelform(xy):
    return '''"panels": [ four of: {"seconds":5, "background":"#rrggbb",
  "cat": {"x":300, "y":1250, "scale":1.0, "face":[[0,"wait"]], "move":[[2.0,300,1200],[2.5,300,1250]]},
  "fridge": {"x":740, "y":1250, "scale":1.0, "door":[[0,"closed"]]},
  "milk": null or {"x":500,"y":1250,"scale":1.0,"appears":3.0},
  "bubbles": [{"text":"...", "start":0.5, "end":3.0%s}] } ]
A panel is 1000 wide and 1400 high, its floor is y=1250. Times are seconds counted from the start of that panel. "face" is a list of [second, "wait"|"try"|"fail"|"sad"]; "door" a list of [second, "closed"|"open"]; "move" a list of [second, x, y] the cat slides to (empty if it stays).''' % (', "x":300, "y":400' if xy else "")
def panelrules(xy):
    t='''- Exactly four panels; their seconds add to 20; each 3 to 8.
- Panel 1 has the face "wait", panel 2 "try", panel 3 "fail", panel 4 "sad".
- The cat's scale is the same in all panels (within 10%), so is the fridge's. The fridge stands at y=1250. The cat's feet are at y=1250 at the start and end of each panel.
- Cat and fridge stay wholly inside the panel. The cat overlaps the fridge by at most 35% of the cat's own box.
- Panel 2: the cat moves, and reaches the fridge (their boxes come within 30).
- Panels 1 to 3: the fridge door stays closed and there is no milk. Panel 4: the door opens and the milk appears, each 1 s or more after the sad face starts; the milk appears at least 1.5 s before the end, wholly inside the panel, and within 150 sideways of the cat.
- In a panel nothing stays unchanged for more than 3 s.
- Each panel has 1 or 2 speech bubbles, at least 4 in all, never two at the same time. A bubble has 1 to 6 words, at most 32 letters, inside its panel's seconds, shown for at least 1.5 s and at least 0.4 s per word plus 0.6 s.'''
    if xy: t+='''
- A bubble is a white box centred at x,y. Its text wraps in lines of up to 16 letters; width = longest line x 28 + 70, height = number of lines x 55 + 50. It lies wholly inside the panel and never covers the cat's face.'''
    return t
def whole(): return f'''Make this comic as one JSON file that code will draw on a 1080x1920 screen (code moves the camera from panel to panel).

ORDER: {ORDER}

THE FILE:
{{{PARTFORM},
{panelform(True)},
"note": ""}}
{SHAPES}

RULES:
{PARTRULES}
{panelrules(True)}

Answer with only the JSON.'''

# ---- way b (the skill)
POINT="THE ONE THING: the cat gets the milk only by looking sad. The fridge stays shut while it waits, tries and fails; only after the sad face does the door open and the milk come."
LOOKSHEET='''THE SHEET: frame 1080x1920, four comic panels, each 1000 wide x 1400 high, floor at y=1250. Colours: cat body #e8913a, cat dark lines and eyes #2b2118, cat muzzle and belly #fbe3c4, inner ear and nose #d9667a, fridge #cfe0e8, fridge dark lines #46606e, inside of fridge #fff6cf, milk carton #ffffff with #3b72c4.'''
def kit(): return f'''{POINT}
{LOOKSHEET}

You draw the parts of this comic; another worker places them. ORDER: {ORDER}

THE FILE:
{{{PARTFORM},
"note": ""}}
{SHAPES}
Only these five shape types and these eight part names exist.

RULES:
{PARTRULES}
- The cat is one friendly cartoon cat: head, two ears, body, belly, two front paws, two feet, a curled tail, whiskers; parts touch each other. Head big enough that the face is at least 150 wide: a viewer on a phone must read the mood.
- face_wait: calm, looking. face_try: squeezed eyes, clenched mouth, sweat drop. face_fail: flat tired eyes, mouth down. face_sad: huge wet eyes, raised inner brows, a tear, small trembling mouth.
- The fridge is 300 to 420 wide and 700 to 950 high with two doors and handles; open shows the same body, lit shelves, the door swung to one side.
- The milk is a carton about 200 high.
Check every rule before you answer. Answer with only the JSON.'''
def placing(parts):
    B={n:[round(v) for v in lib.box(parts[n])] for n in lib.PARTS}
    return f'''{POINT}
THE SHEET: panel 1000x1400, floor y=1250. Ready drawings (made already, do not draw), with the box each covers around its own 0,0 [left, top, right, bottom] at scale 1: {json.dumps(B)}. A part placed at x,y,scale covers x+left*scale .. x+right*scale sideways and y+top*scale .. y+bottom*scale upwards. Code places the speech bubbles itself; give no bubble position.
Backgrounds: #f7d9a8 (panel 1), #f3c9b0 (2), #c9c6e0 (3), #bfe0c5 (4).

You write where the cat, fridge and milk are in each panel, when things happen and what the cat says. ORDER: {ORDER}

What each panel MEANS to happen:
1 wait: the cat sits well left of the fridge, looks at it, shifts or hops a little once, says it is waiting.
2 try: the cat walks up until its box touches the fridge's box (but overlaps it by less than 35%), then jumps or tugs; straining.
3 fail: the cat drops back away from the fridge, slumps; defeated.
4 sad: the cat looks sad at once (face "sad" from second 0), then the door opens, then the milk appears beside the cat, within 150 of it, not hidden in front of or behind the cat.
The cat is always with the fridge: both are in every panel. The fridge stays at the same x in every panel.

THE FILE:
{{{panelform(False)},
"note": ""}}
Only these keys and these face and door names exist.

RULES:
{panelrules(False)}
Check every rule before you answer. Answer with only the JSON.'''

from role_run import call_many
R=os.path.join(HERE,"")[:-1] or "."
def rd(f): return open(os.path.join(HERE,f),encoding="utf-8").read()
def wr(f,o): open(os.path.join(HERE,f),"w",encoding="utf-8",newline="\n").write(o if isinstance(o,str) else json.dumps(o))
def job(role,model,prompt,out,way): wr(out+".prompt.txt",prompt); return {"role":role,"model":model,"prompt":prompt,"out":os.path.join(HERE,out),"timeout":600}
def go(jobs,way):
    res=call_many(jobs,run=os.path.join(HERE,"run_"+way))
    for r in res: print(r["role"],r["ok"],r["error"],round(r["dollars"],5),r["seconds"],"try",r["try"])
    return res
def checked(f):
    try: d=lib.load(rd(f))
    except Exception as e: return None,[f"the answer is not one JSON file: {e}"]
    return d,lib.check(d)
def repair(order_prompt,old,faults):
    return f"{order_prompt}\n\nYOUR FILE:\n{old}\n\nCode found these faults:\n- "+"\n- ".join(faults)+"\nChange only what these need, keep everything else letter for letter, answer with the whole file (only the JSON; anything to say goes in \"note\")."
if __name__=="__main__":
    step=sys.argv[1]
    if step=="first":
        for w,m in (("a","haiku"),("c","sonnet"),("b","sonnet")): os.makedirs(os.path.join(HERE,"run_"+w),exist_ok=True)
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(3) as p:
            list(p.map(lambda x: go(*x), [([job("lone","haiku",whole(),"a1.json","a")],"a"),([job("lone","sonnet",whole(),"c1.json","c")],"c"),([job("drawer","sonnet",kit(),"b_kit.json","b")],"b")]))
        for f in ("a1.json","c1.json"):
            d,x=checked(f); print(f,len(x),*x,sep="\n  ")
def merge(kitfile, placed):
    d={"parts":lib.load(rd(kitfile))["parts"],"panels":lib.load(rd(placed))["panels"]}
    for p in d["panels"]:
        p.setdefault("milk",None); p["cat"].setdefault("move",[])
    lib.autoplace(d); return d
def bcheck(placed):
    try: d=merge("b_kit.json",placed)
    except Exception as e: return None,[f"the answer cannot be read: {type(e).__name__} {e}"]
    return d,lib.check(d)
if __name__=="__main__" and sys.argv[1]=="place":
    d=lib.load(rd("b_kit.json"))
    go([job("placer","haiku",placing(d["parts"]),"b_place1.json","b")],"b")
    d,x=bcheck("b_place1.json"); wr("b1.json",d) if d else None; print(len(x),*x,sep="\n  ")
def lookp():
    return f'''You are the one look at this comic before it is drawn. ORDER: {ORDER}
{POINT}
{LOOKSHEET}
Limits code uses: {panelrules(False)}
Code places the speech bubbles above the cat's head. Code draws the fridge first, then the cat, then the milk.
PARTS FILE (drawn around each part's own floor point):
{rd("b_kit.json")}
PANELS FILE:
{rd("b_place1.json")}
Up to three things a viewer would notice as wrong. None may break a rule above. Answer with only JSON: [{{"change":"...", "where":"parts:<name>" or "panel 2"}}] or [].'''
if __name__=="__main__" and sys.argv[1]=="look":
    go([job("look","sonnet",lookp(),"b_look.json","b")],"b"); print(rd("b_look.json"))
def extra(d):
    """checks added from the Sonnet look (never in the first order)"""
    out=[]; p=d["panels"][3]; mk=p.get("milk")
    if mk:
        x,y=lib.catpos(p["cat"],p["seconds"]); cb=lib.place(lib.box(d["parts"]["cat_body"]),x,y,p["cat"]["scale"])
        mb=lib.place(lib.box(d["parts"]["milk"]),mk["x"],mk["y"],mk["scale"])
        f=lib.area(lib.inter(mb,cb))/lib.area(mb)
        if f>0.25: out.append(f"panel 4: {f*100:.0f}% of the milk lies on the cat's box, at most 25%")
    return out
def afterlook():
    d=lib.load(rd("b_look.json").replace("[","{\"l\":[",1)+"}") if False else json.loads(rd("b_look.json")[rd("b_look.json").find("["):rd("b_look.json").rfind("]")+1])
    kc=[c["change"] for c in d if c["where"].startswith("parts")]; pc=[c["change"] for c in d if not c["where"].startswith("parts")]
    jobs=[]
    if kc: jobs.append(job("drawer","sonnet",kit()+"\n\nYOUR FILE:\n"+rd("b_kit.json")+"\n\nChange only this, keep every other part letter for letter, answer with the whole file:\n- "+"\n- ".join(kc),"b_kit2.json","b"))
    if pc: jobs.append(job("placer","haiku",placing(lib.load(rd("b_kit.json"))["parts"])+"\n\nYOUR FILE:\n"+rd("b_place1.json")+"\n\nChange only this, every other row stays letter for letter, answer with the whole file:\n- "+"\n- ".join(pc),"b_place2.json","b"))
    go(jobs,"b")
if __name__=="__main__" and sys.argv[1]=="after":
    afterlook()
    old=lib.load(rd("b_kit.json"))["parts"]; new=lib.load(rd("b_kit2.json"))["parts"]; print("parts changed",[n for n in lib.PARTS if old[n]!=new[n]])
    # code keeps only what the change may touch
    old["face_try"]=new["face_try"]; wr("b_kit3.json",{"parts":old})
    pl=lib.load(rd("b_place1.json")); n=lib.load(rd("b_place2.json")); print("panels changed",[i+1 for i in range(4) if pl["panels"][i]!=n["panels"][i]])
    pl["panels"][3]=n["panels"][3]; wr("b_place3.json",pl)
    d=merge("b_kit3.json","b_place3.json"); wr("b2.json",d)
    print("faults",lib.check(d),"extra",extra(d))
    print(n["panels"][3]["cat"],n["panels"][3]["milk"])
def codefix(d):
    p=d["panels"][3]; mk=p["milk"]; x,y=lib.catpos(p["cat"],p["seconds"])
    cb=lib.place(lib.box(d["parts"]["cat_body"]),x,y,p["cat"]["scale"]); mk["x"]=round(cb[2]+10-lib.box(d["parts"]["milk"])[0]*mk["scale"])
if __name__=="__main__" and sys.argv[1]=="milk":
    d=lib.load(rd("b2.json")); codefix(d); wr("b3.json",d); print("faults",lib.check(d),"extra",extra(d),d["panels"][3]["milk"])
if __name__=="__main__" and sys.argv[1]=="stillfix":
    wish="Seen in a drawn still: the cat's two front paws are two ovals in the middle of the belly and read as holes. Make them front legs that come down from the chest and end in paws on the floor, clearly paws."
    go([job("drawer","sonnet",kit()+"\n\nYOUR FILE:\n"+rd("b_kit3.json")+"\n\nChange only cat_body, only this, answer with the whole file:\n- "+wish,"b_kit4.json","b")],"b")
    old=lib.load(rd("b_kit3.json"))["parts"]; old["cat_body"]=lib.load(rd("b_kit4.json"))["parts"]["cat_body"]; wr("b_kit5.json",{"parts":old})
    d=merge("b_kit5.json","b_place3.json"); codefix(d); wr("b4.json",d); print("faults",lib.check(d),extra(d))
WISH="Put the fridge on the left side of the panel, to the left of the cat, instead of on the right."
def wishcheck(d):
    out=[]
    for i,p in enumerate(d["panels"]):
        fx=p["fridge"]["x"]
        if any(lib.catpos(p["cat"],k*0.1)[0]<=fx for k in range(int(p["seconds"]*10)+1)): out.append(f"panel {i+1}: the fridge (x {fx}) is not left of the cat at every moment")
        if i==3 and p.get("milk") and p["milk"]["x"]<=fx: out.append("panel 4: the milk is not between the fridge and the cat side")
    return out
def placing2():
    t=placing(lib.load(rd("b_kit5.json"))["parts"]).replace("the cat sits well left of the fridge","the cat sits well right of the fridge").replace("ORDER: "+ORDER,"ORDER: "+ORDER+"\nCHANGE FROM THE USER: "+WISH)
    return t.replace("Ready drawings","The fridge stands on the LEFT (x about 300), the cat to its right. Ready drawings")
def keep_b(oldf,newf):
    o=lib.load(rd(oldf)); n=lib.load(rd(newf))
    for p,q in zip(o["panels"],n["panels"]):
        p["cat"]["x"]=q["cat"]["x"]; p["cat"]["move"]=q["cat"].get("move",[]); p["fridge"]["x"]=q["fridge"]["x"]
        if p.get("milk") and q.get("milk"): p["milk"]["x"]=q["milk"]["x"]
    return o
if __name__=="__main__" and sys.argv[1]=="wish":
    for f in ("a1.json","b4.json"): print("before",f,wishcheck(lib.load(rd(f))))
    a=job("lone-fix","haiku",whole()+"\n\nYOUR FILE:\n"+rd("a1.json")+"\n\nThe user asks: "+WISH+" Change only what this needs, keep everything else letter for letter, answer with the whole file (only the JSON).","a_fix1.json","a")
    b=job("placer-fix","haiku",placing2()+"\n\nYOUR FILE:\n"+rd("b_place3.json")+"\n\nMake the user's change; keep everything else letter for letter, answer with the whole file.","b_fixplace1.json","b")
    go([a],"a"); go([b],"b")
    d,x=checked("a_fix1.json"); print("a fix faults",x,wishcheck(d) if d else "")
    d=keep_b("b_place3.json","b_fixplace1.json"); wr("b_fixmerged.json",d); d=merge("b_kit5.json","b_fixmerged.json"); wr("b_fix.json",d); print("b fix faults",lib.check(d),extra(d),wishcheck(d))
if __name__=="__main__" and sys.argv[1]=="milk2":
    d=lib.load(rd("b_fix.json")); p=d["panels"][3]; mk=p["milk"]; x,y=lib.catpos(p["cat"],p["seconds"])
    cb=lib.place(lib.box(d["parts"]["cat_body"]),x,y,p["cat"]["scale"]); mk["x"]=round(cb[0]-10-lib.box(d["parts"]["milk"])[2]*mk["scale"])
    wr("b_fix2.json",d); print(lib.check(d),extra(d),wishcheck(d),mk)
    o=lib.load(rd("b4.json"))
    for i,(a,b) in enumerate(zip(o["panels"],d["panels"])):
        print(i+1,"changed keys",[k for k in a if a[k]!=b[k]], "cat",b["cat"]["x"],"fridge",b["fridge"]["x"])
    a1=lib.load(rd("a1.json")); af=lib.load(rd("a_fix1.json"))
    print("a parts changed",[n for n in lib.PARTS if a1["parts"][n]!=af["parts"][n]])
    for i,(a,b) in enumerate(zip(a1["panels"],af["panels"])):
        print(i+1,"a changed",{k:(a.get(k),b.get(k)) for k in set(a)|set(b) if a.get(k)!=b.get(k)})
    print("extra a",extra(a1),extra(af),"extra c",extra(lib.load(rd("c1.json"))))
