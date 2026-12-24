# a known good result, to try the checks on. No worker ever sees it.
import sys, json
sys.path.insert(0,'.'); from job import *
def w(who,t0,t1,to,**k): return dict(who=who,t0=t0,t1=t1,to=to,**k)
def good():
    person=lambda c:[["rect",-35,-90,70,90,c],["circle",0,-115,22,"tan"],["rect",-30,-145,60,15,c],["line",-20,0,-20,-10,6,"black"]]
    look={"baker":person("white"),"apprentice":person("blue"),"red":person("red"),"green":person("green"),"oldman":person("grey"),
      "dog":[["rect",-40,-45,70,30,"brown"],["circle",35,-50,15,"brown"],["line",-30,-15,-30,0,6,"brown"],["line",20,-15,20,0,6,"brown"]],
      "oven":[["rect",-100,-190,200,190,"grey"],["rect",-60,-130,120,70,"orange"]],"tray":[["rect",-110,-20,220,20,"grey"],["line",-110,-20,110,-20,4,"black"]],
      "loaf":[["circle",0,-15,14,"brown"],["line",-8,-20,8,-10,3,"tan"]],"bike":[["circle",-45,-30,28,"black"],["circle",45,-30,28,"black"],["line",-45,-30,45,-30,6,"blue"]]}
    walks=[w("apprentice",5,8,"staff_left",carry="tray"),w("baker",9.5,12,"baker_spot"),w("red",12,14,"spot1"),w("green",14,16.5,"spot2"),
      w("oldman",16,18,"spot3"),w("red",17.6,19.4,"outside_right"),w("green",19.6,20.6,"spot1"),w("oldman",21,22,"spot2"),
      w("green",25.5,27.3,"outside_right"),w("oldman",28,29,"spot1"),w("dog",28,31,"dog_spot"),w("dog",36.5,38.5,"dog_door"),
      w("bike",40,42.5,"bike_stop"),w("apprentice",50,52,"oven_front"),w("baker",56,58,"baker_back")]
    sales=[{"t":t,"to":k} for k,ts in [("red",[15,16.6]),("green",[24.6]),("oldman",[32.5,33.3,34.2]),("bike",[45,46,47,48])] for t in ts]
    cam=[(0,5,["oven"]),(5,9.5,["apprentice"]),(9.5,14,["baker"]),(14,18.5,["red"]),(18.5,27.5,["green"]),(27.5,32,["oldman","dog"]),
      (32,36.5,["oldman"]),(36.5,40,["dog"]),(40,50,["bike"]),(50,54.5,["apprentice"]),(54.5,60,["tray","count"])]
    return {"look":look,"walks":walks,"sales":sales,"camera":[{"t0":a,"t1":b,"show":s} for a,b,s in cam]}
if __name__=="__main__":
    for x in check_all(good()): print(x)
    print("good:",len(check_all(good())),"empty:",len(check_all({})))
    g=good(); late_bike(); print("good against late bike:",[x[2] for x in check_all(g)])
