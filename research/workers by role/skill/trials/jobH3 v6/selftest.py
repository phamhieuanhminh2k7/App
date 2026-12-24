import sys, copy; sys.path.insert(0,".")
from h3 import *
def fake(n):
    (w0,w1),(h0,h1),k=SIZE[n]; w,h=(w0+w1)//2,(h0+h1)//2
    main={"postbox":"red","door":"blue"}.get(n,"brown")
    return {"w":w,"h":h,"shapes":[["rect",0,0,w,h,main]]+[["rect",i*8,0,8,20,"black"] for i in range(k)]}
B={"drawings":{n:fake(n) for n in SIZE},"labels":["Stage"]*14}
print("good:",check_world(build(copy.deepcopy(B))))
print("empty:",len(check_world(build({}))), "empty common:",len(check_world({})))
W=build(copy.deepcopy(B)); W["lines"][3]["camera"][2]=2900; W["lines"][8]["move"]["plane"][1]=900; print("broken:",check_world(W)[:6])
