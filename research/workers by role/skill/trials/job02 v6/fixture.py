import json, sys, lib, copy
def C(x,y,r,f): return {"type":"circle","cx":x,"cy":y,"r":r,"fill":f}
def R(x,y,w,h,f): return {"type":"rect","x":x,"y":y,"w":w,"h":h,"fill":f}
def P(p,f): return {"type":"polygon","points":p,"fill":f}
o="#e8913a"; k="#222222"
face=lambda dy: [C(-45,-330+dy,16,k),C(45,-330+dy,16,k),P([[-10,-295],[10,-295],[0,-283]],"#aa3344"),{"type":"line","points":[[-25,-270+dy],[0,-262],[25,-270+dy]],"stroke":k,"width":6}]
parts={"cat_body":[{"type":"ellipse","cx":0,"cy":-130,"rx":110,"ry":120,"fill":o},C(0,-310,100,o),P([[-90,-360],[-70,-460],[-20,-400]],o),P([[90,-360],[70,-460],[20,-400]],o),R(-80,-60,50,60,o),R(30,-60,50,60,o),R(100,-200,30,160,o)],
 **{"face_"+n:face(d) for n,d in zip(lib.BEATS,(0,-4,5,8))},
 "fridge_closed":[R(-160,-800,320,800,"#cfd8dc"),R(-160,-560,320,10,"#555555"),R(-130,-520,20,150,"#555555"),R(-130,-750,20,120,"#555555")],
 "fridge_open":[R(-160,-800,320,800,"#cfd8dc"),R(-140,-540,280,520,"#37474f"),R(-140,-300,280,10,"#cccccc"),R(-130,-750,20,120,"#555555"),R(-220,-540,60,520,"#b0bec5")],
 "milk":[R(-45,-160,90,160,"#ffffff"),P([[-45,-160],[0,-200],[45,-160]],"#3366cc")]}
def panel(face,move=None,door=None,milk=None,x=300,bub="Is it open yet?"):
    return {"seconds":5,"background":"#f7d9a8","cat":{"x":x,"y":1250,"scale":1,"face":face,"move":move or []},"fridge":{"x":740,"y":1250,"scale":1,"door":door or [[0,"closed"]]},"milk":milk,"bubbles":[{"text":bub,"start":0.5,"end":3.0}]}
good={"parts":parts,"panels":[panel([[0,"wait"]],[[2,300,1250],[2.5,300,1200],[3,300,1250]]),
 panel([[0,"try"]],[[1,460,1250],[2,460,1100],[3,460,1250]],bub="Open! Open!"),
 panel([[0,"fail"]],[[1,350,1250],[3,320,1250]],x=460,bub="It will not move."),
 panel([[0,"sad"]],door=[[0,"closed"],[2,"open"]],milk={"x":460,"y":1250,"scale":1,"appears":2.5},x=280,bub="Meow... please?")]}
lib.autoplace(good)
if __name__=="__main__":
    print("good:",lib.check(good))
    e=copy.deepcopy(good); e["panels"]=[]
    print("empty:",lib.check(e)[:3], lib.check({})[:2])
    bad=copy.deepcopy(good); bad["panels"][0]["bubbles"][0]["y"]=920; bad["panels"][0]["bubbles"][0]["x"]=300; bad["panels"][1]["fridge"]["door"]=[[0,"open"]]
    print("bad:",lib.check(bad))
