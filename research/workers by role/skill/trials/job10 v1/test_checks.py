import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"research/workers by role/skill/trials/job10 v1")
from checks import *
good={"cards":[]}
for s in SENT.values():
    for i in range(0,len(s),3):
        p=s[i:i+3];good["cards"].append({"id":"c"+p[0][1:],"from":p[0],"to":p[-1]})
gs={"stress":[{"sentence":"s02","word":SENT["s02"][0]}]}
gh={"holds":[{"card":r["id"],"stay":"clear"} for r in good["cards"]]}
print(len(W),"words",len(SENT),"sentences")
print("good:",check_cards(good,4),check_stress(gs),check_holds(gh,good),check_joined(join(good,gs,gh)))
print("empty:",check_cards({},4),check_stress({}),check_holds({},good))
