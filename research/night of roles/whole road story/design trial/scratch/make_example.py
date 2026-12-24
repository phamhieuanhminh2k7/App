import json,copy,sys,os
d=sys.argv[1]; sys.path.insert(0,d); from check_story import check
m=json.load(open(d+'/map.json'))
def e(i,b,k,who,room,cause,cap="",hidden=False,**x): return dict(id=i,beat=b,kind=k,who=who.split(),room=room,cause=cause,caption=cap,hidden=hidden,**x)
A="p1 p2 p3 p4"
E=[e("e1",1,"stand",A,"r5","start","Four friends guard one lamp."),
e("e2",2,"work","p2","r5","want p2","TIA cleans the lamp.",thing="t1"),
e("e3",3,"walk","p2","r6","e2","TIA goes to count boxes.",path=["r5","r6"]),
e("e4",3,"walk","p1","r1","want p1",path=["r5","r2","r1"]),
e("e5",3,"walk","p4","r4","want p4",path=["r5","r4"]),
e("e6",3,"walk","p3","r9","want p3",hidden=True,path=["r5","r8","r9"]),
e("e7",4,"work","p1","r1","want p1",""),
e("e8",4,"switch","p3","r9","want p3",hidden=True),
e("e9",5,"light out","",None,"e8","The light is gone!"),
e("e10",6,"walk","p3","r5","want p3",hidden=True,path=["r9","r8","r5"]),
e("e11",7,"work","p2","r6","e3","TIA counts on in the dark."),
e("e12",7,"take","p3","r5","want p3",hidden=True,thing="t1"),
e("e13",8,"walk","p3","r7","e12",hidden=True,path=["r5","r8","r7"]),
e("e14",8,"walk","p2","r9","e9",path=["r6","r9"]),
e("e15",9,"put","p3","r7","e12",hidden=True,thing="t1"),
e("e16",9,"switch","p2","r9","e9","TIA turns it on again."),
e("e17",10,"light back","",None,"e16"),
e("e18",11,"walk","p1","r5","e17",path=["r1","r2","r5"]),
e("e19",12,"find","p1","r5","e12","ROY finds a bit of scarf.",thing="t1"),
e("e20",13,"alarm","p1","r5","e19","The lamp is missing!"),
e("e21",14,"claim","p1","r5","e19","ROY: a scarf was here.",clue="c2",lie=False),
e("e22",15,"claim","p1","r5","e2","ROY: TIA was beside it.",clue="c1",lie=False),
e("e23",16,"thrown out","",None,"e22","TIA has to go.",to="p2",round=1),
e("e24",17,"walk","p3","r7","want p3","KIM slips away.",path=["r5","r4","r7"]),
e("e25",18,"take","p3","r7","e15","KIM had it all the time.",thing="t1"),
e("e26",19,"end","p3","r7","e25","Two friends still look for it.")]
s=dict(people=[dict(id="p1",name="ROY",colour="blue",wears="cap",want="keeps the plants alive"),dict(id="p2",name="TIA",colour="green",wears="scarf",want="wants all in order"),dict(id="p3",name="KIM",colour="yellow",wears="scarf",want="wants the lamp alone"),dict(id="p4",name="BO",colour="violet",wears="cap",want="wants to lie down")],
things=[dict(id="t1",name="lamp",room="r5")],
secret=dict(question="who took the lamp",culprit="p3",deed="e12",told="end",told_at="e24"),events=E,
clues=[dict(id="c1",kind="seen near",event="e2",room="r5",who="p2",what="t1",seen_by=["p1","p3","p4"],leaves=["p1","p2","p3","p4"]),
dict(id="c2",kind="piece left",event="e19",room="r5",who=None,what="scarf",seen_by=["p1"],leaves=["p2","p3"]),
dict(id="c3",kind="seen elsewhere",event="e11",room="r6",who="p2",what=None,seen_by=[],leaves=["p1","p3","p4"])],
false_trail=dict(on="p2",clues=["c1","c2"],true_reason="e2",undone_by="c3"),
votes=[dict(id="v1",round=1,after="e22",voter="p1",**{"for":"p2"},because=["c1","c2"]),dict(id="v2",round=1,after="e22",voter="p2",**{"for":"p3"},because=["c2"]),dict(id="v3",round=1,after="e22",voter="p4",**{"for":"p2"},because=["c1"]),dict(id="v4",round=1,after="e22",voter="p3",**{"for":"p2"},because="hides")],
ending=dict(kind="culprit gets away",left=["p1","p3","p4"]))
f=open(d+'/story example.json','w',encoding='utf-8')
f.write("{"+",\n".join(f' "{k}": '+("[\n  "+",\n  ".join(json.dumps(x) for x in v)+"]" if isinstance(v,list) else json.dumps(v)) for k,v in s.items())+"}\n"); f.close()
print("good:",check(json.load(open(d+'/story example.json')),m))
def t(name,fn):
    x=copy.deepcopy(s); fn(x); print(name,"->",check(x,m)[:2] or "NOT CAUGHT")
ev=lambda x,i:next(y for y in x["events"] if y["id"]==i)
t("unknown kind",lambda x:ev(x,"e7").update(kind="dream"))
t("beats out of order",lambda x:ev(x,"e7").update(beat=1))
t("walk through a wall",lambda x:ev(x,"e14").update(path=["r6","r1"],room="r1"))
t("the gone one acts",lambda x:x["events"].insert(-1,e("e99",19,"stand","p2","r5","e23")))
t("thing not there",lambda x:x["things"][0].update(room="r1"))
t("deed in sight",lambda x:ev(x,"e12").update(caption="KIM!"))
t("cause later",lambda x:ev(x,"e3").update(cause="e20"))
t("light by itself",lambda x:ev(x,"e9").update(cause="start"))
t("other culprit",lambda x:x["secret"].update(culprit="p1"))
t("clue in a hidden event",lambda x:x["clues"][2].update(event="e12"))
t("witness in the dark",lambda x:x["clues"][2].update(seen_by=["p2"]))
t("witness elsewhere",lambda x:x["clues"][1].update(seen_by=["p4"]))
t("alibi at another moment",lambda x:x["clues"][2].update(event="e3"))
t("wrong leaves",lambda x:x["clues"][1].update(leaves=["p3"]))
t("no alibi: two remain",lambda x:(x["clues"].pop(),x["false_trail"].update(undone_by="c2")))
t("one clue is enough",lambda x:(x["people"][1].update(wears="cap")))
t("trail to the culprit",lambda x:x["false_trail"].update(on="p3"))
t("votes twice",lambda x:x["votes"][1].update(voter="p1"))
t("reason never heard",lambda x:x["votes"][2].update(because=["c3"]))
t("votes for a cleared one",lambda x:x["votes"][2].update({"for":"p1"}))
t("count says otherwise",lambda x:x["votes"][2].update({"for":"p3"}))
t("ending",lambda x:x["ending"].update(kind="culprit out"))
