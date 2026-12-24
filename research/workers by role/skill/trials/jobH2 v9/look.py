import sys, json
H=sys.argv[1]; sys.path.insert(0,"tools"); sys.path.insert(0,H)
from role_run import call_many
from rows import *
from orders import *
J=Job(); R=load(f"{H}/b_placer1.txt"); D=load(f"{H}/b_drawer1.txt")["drawings"]; S,notes=compile_rows(J,R,D)
rooms=[]
for t in range(0,61,3):
    i=min(600,t*10)
    rooms.append(f"{t}s: "+", ".join(f"{n}={room_of(*S['pos'][n][i])}" for n in ACTORS)+f", painting={S['hold'][i]}, view width={S['view'][i][2]:.0f}")
p=f"""Look over a 60 s animation before anyone sees it. You do not see pictures, only the files.
{order_placer(J)}

LIMITS CODE ALREADY ENFORCES (do not report these): walls and doors, camera cones, nobody closer than 50 px, speed 300 px/s, the clock, named things in view at most 750 wide (1200 in lines 1 and 13), painting handover within 90 px.
THE ROWS: {json.dumps(R,separators=(',',':'))}
WHERE EVERYBODY IS (computed): 
""" + "\n".join(rooms) + f"""
THE DRAWINGS: {json.dumps(D,separators=(',',':'))}

Up to three things a viewer would notice as wrong: answer only [{{"change":"...","where":"..."}}] or []. None may break a rule of the order."""
open(f"{H}/b_look_order.txt","w",encoding="utf-8").write(p)
r=call_many([{"role":"look","model":"sonnet","prompt":p,"out":f"{H}/b_look1.txt"}],run=f"{H}/run_b")[0]
print(r["ok"],r["dollars"],r["seconds"]); print(r["text"])
