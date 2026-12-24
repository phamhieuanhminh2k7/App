import sys, json, time
exec(open("research/workers by role/skill/trials/jobH1 v2/run.py",encoding="utf-8").read().split('if __name__')[0])
d=HERE+"/b_look"; os.makedirs(d,exist_ok=True)
data=load(HERE+"/a_haiku/best.json")
p=("THE JOB'S ORDER\n"+whole_order().split("ANSWER with only")[0]+"\nTHE FILE (checked by code, no fault)\n"+json.dumps(data,separators=(",",":"))+
 '\n\nThere is one worker, role "whole". Up to three things a viewer would notice as wrong: answer only with [{"role":"whole","change":"..."}] or [].')
r=call(role="look",model="sonnet",prompt=p,run=d,out=d+"/look.txt")
print(r["ok"],r["dollars"],r["seconds"],r["text"])
