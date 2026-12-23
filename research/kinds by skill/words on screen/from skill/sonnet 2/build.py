import json
P,C,G,K,R,PE="plum","cream","gold","coral","red","peach"
def L(say, x=540, y=None, size=None, **kw):
    d={"say":say}
    if y is not None: d["xy"]=[x,y]
    if size: d["size"]=size
    d.update(kw); return d
def S(ground, lines, **kw):
    d={"ground":ground,"text":C if ground==P else P,"lines":lines}; d.update(kw); return d
def poster(ground, lines, **kw):
    return S(ground, lines, poster=True, **kw)

sc=[]
sc.append(poster(P,["You walk","into","*a room,*"]))
sc.append(S(P,[L("and",y=560,size=130),L("*everybody*",y=740,size=210,**{"in":"slam"}),L("looks",y=930,size=200),L("at you.",y=1140,size=250)],
    enter="cut", paint="stare", camera=[{"do":"punch","at":"everybody"}]))
sc.append(S(P,[L("That is how",y=760,size=120),L("it *feels.*",y=940,size=190)], creep=0.04))
sc.append(S(PE,["At",{"say":"*Cornell*","colour":R,"size":"fill"},{"say":"University,","size":150}], enter="cut"))
sc.append(S(PE,[L("students had to",y=360,size=120),L("put on an",y=500,size=120),L("*embarrassing*",y=665,size=150,colour=R),L("T-shirt.",y=1090,size=135)], paint="shirt"))
sc.append(S(PE,[L("A huge",y=380,size=170),L("face of",y=720,size=140,colour=C),L("*Barry*",y=910,size=200,colour=C),L("*Manilow.*",y=1100,size=150,colour=C)], paint="shirtface",
    acts=[{"do":"punch","of":"Manilow"}]))
sc.append(S(PE,[L("Then,",y=420,size=190),L("*one*",y=620,size=230),L("at a time,",y=830,size=170),L("they",y=1000,size=110)], paint="walkers"))
sc.append(S(PE,[L("walked into",y=420,size=150),L("a room",y=600,size=190),L("of *other*",y=800,size=170),L("students.",y=990,size=170)], paint="inroom", enter="cut"))
sc.append(S(PE,[L("Afterwards",y=520,size=170),L("they were",y=720,size=150),L("*asked:*",y=940,size=270,colour=R)]))
sc.append(S(PE,[L("how many",y=520,size=200),L("*noticed?*",y=800,size=250,colour=R)], paint="asking"))
sc.append(S(PE,[{"say":"They guessed:","size":130},{"say":"*nearly half.*","size":140,"colour":R},
    {"row":"dots","n":100,"lit":46,"cols":10,"h":700,"at":"They","until":"half","colour":R},
    {"show":"46 %","at":"half","size":170,"colour":R}], enter="cut"))
sc.append(S(P,[L("The *truth?*",y=900,size=150)], enter="cut"))
sc.append(S(G,[{"say":"*Less than*","size":130},{"say":"a quarter.","size":150},
    {"row":"dots","n":100,"lit":23,"cols":10,"h":700,"at":"Less","until":"quarter","colour":P},
    {"show":"23 %","at":"quarter+4","size":170}], enter={"how":"flood","from":"truth"}))
sc.append(poster(G,["*Half*","as many as","they thought."], acts=[{"do":"punch","of":"Half"}]))
sc.append(S(P,[L("It is called the",y=520,size=110),L("*spotlight*",y=920,size=230),L("effect.",y=1130,size=210)], paint="spot", enter="cut"))
sc.append(S(P,[L("You stand",y=390,size=170),L("in the *middle*",y=580,size=150),L("of your own life.",y=760,size=110)], paint="middle"))
sc.append(S(P,[L("So you think",y=370,size=130),L("you stand in",y=540,size=130),L("the middle",y=710,size=150),L("of *theirs.*",y=900,size=180)], paint="theirs"))
sc.append(poster(G,["But look","*around.*"], enter="cut"))
sc.append(S(P,[L("Everyone is",y=370,size=130),L("holding a",y=530,size=130),L("*spotlight.*",y=700,size=180)], paint="holding"))
sc.append(S(P,[L("And everyone",y=370,size=130),L("points it at",y=530,size=130),L("*themselves.*",y=700,size=160)], paint="selves"))
sc.append(S(PE,[L("The *stain*",y=440,size=200,colour=None) if False else L("The *stain*",y=440,size=200),L("on your shirt.",y=660,size=150)], paint="stain", enter={"how":"push","to":"left"}))
sc.append(S(PE,[L("The",y=440,size=170),L("*wrong word.*",y=660,size=170,colour=R)], paint="wrong", enter={"how":"push","to":"left"}))
sc.append(S(PE,[L("The bad",y=420,size=200),L("*haircut.*",y=660,size=220,colour=R)], paint="hair", enter="cut"))
sc.append(S(PE,[L("Almost",y=420,size=190),L("*nobody*",y=630,size=260,colour=R),L("saw it.",y=850,size=170)], paint="unseen"))
sc.append(S(P,[L("So",y=640,size=230),L("*go on.*",y=900,size=270)], paint="rest", enter="cut"))
sc.append(S(P,[L("*Walk in.*",y=580,size=240)], paint="goin"))

# stressed words on light grounds get the dark red
for s in sc:
    if s["ground"] in (PE,G):
        for i,l in enumerate(s["lines"]):
            if isinstance(l,str) and "*" in l: s["lines"][i]={"say":l,"colour":R if s["ground"]==PE else P}
            elif isinstance(l,dict) and "*" in l.get("say",""): l.setdefault("colour",R if s["ground"]==PE else P)
score={"title":"The spotlight effect","times":"../times.json","code":"moves.py",
 "look":{"font":"impact","case":"upper","colours":{"plum":"#2A0F2E","cream":"#FFF0D9","gold":"#FFC23D","coral":"#FF6B4A","red":"#A8290F","peach":"#FFD9B8","accent":"#FFC23D"},"ground":"plum","text":"cream"},
 "screens":sc}
json.dump(score,open(__file__.replace("build.py","score.json"),"w"),indent=1)
