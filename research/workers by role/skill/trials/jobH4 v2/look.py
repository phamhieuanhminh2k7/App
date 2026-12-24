import sys, os
D=os.path.dirname(__file__).replace("\\","/"); sys.path.insert(0,"tools")
from role_run import call
read=lambda f:open(f,encoding="utf-8").read()
p=("Below are a job's order and the data file a worker wrote for it. All code checks of the RULES pass. You cannot see a render; judge from the data.\n\n"+read(D+"/order.md")+
   "\n# THE DATA FILE\n"+read(D+"/a/data.json")+
   '\n\nName up to three things a viewer would notice as wrong (football or clarity, not the rules already checked). Answer with only JSON: [{"role":"one haiku","change":"..."}] or [].')
x=call(D+"/b","look","sonnet",p,D+"/b/look.json"); print(x["ok"],x["error"],x["dollars"],x["seconds"]); print(x["text"])
