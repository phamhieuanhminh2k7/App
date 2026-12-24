# a hand-made good row file and an empty one, to try the checks on
import sys; sys.path.insert(0,sys.argv[1])
from rows import *
def box(c): return [["rect",-25,-30,50,60,c],["circle",0,-40,18,c],["rect",-25,28,18,20,c],["rect",8,28,18,20,c]]
D={"guard_blue":box("blue"),"guard_green":box("green"),"thief":box("black"),"lookout":box("red"),"cat":box("orange"),"painting":box("gold")}
m=lambda w,a,b,to:{"who":w,"start":a,"end":b,"to":to}
R={"moves":[m("guard_blue",0,4.4,"office"),m("guard_green",0,4.4,"sculpture"),m("guard_blue",4.6,8.9,"library"),m("guard_green",9.2,13,"sculpture"),
 m("lookout",13.6,17.6,"front_door"),m("thief",18.2,22.8,"entrance"),m("thief",23.2,27.8,"sculpture"),m("cat",28.2,32.8,"library"),m("thief",33.2,37.8,"painting"),
 m("guard_green",38,42,"sculpture"),m("guard_blue",43,48,"office"),m("thief",48,53,"entrance"),m("thief",53,55,"handover"),m("guard_green",53,59.5,"gallery")],
 "painting":[{"t":39,"holder":"thief"},{"t":55.5,"holder":"lookout"}],
 "show":{str(k):v[0] for k,v in Job().shows().items()}}
J=Job(); S,notes=compile_rows(J,R,D); F=checks(J,S); print(notes); print(len(F)); print(say(F,40))
E=compile_free(J,{"drawings":{},"paths":{n:[[0,100,400]] for n in ACTORS},"painting":[[0,"wall"]],"view":[[0,540,960,1100]],"clock":[[0,"23:00"],[60,"00:15"]]}); print("empty:",len(checks(J,E)))
