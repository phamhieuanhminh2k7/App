import sys; sys.path.insert(0,"research/foundation/growing/place")
from curve import *
def order(jobs): 
    t=time.time(); r=many(jobs,AT_ONCE); bad=[x for x in r if isinstance(x,dict) and x.get("error")]; print(len(jobs),"runs",round(time.time()-t),"s, broken:",len(bad),bad[:2],spent(RUN),flush=True)
if __name__=="__main__":
    what=sys.argv[1]; K=[int(x) for x in (sys.argv[2] if len(sys.argv)>2 else "1,2,3,5,8").split(",")]
    if what=="handover": order([job_choose(k,h,r,way,"used","haiku",way in("shelf","all") and r<2) for k in K for way in("shelf","all","both","db","lookup") for h,r in runs(k)])
    if what=="forms": order([job_choose(k,h,r,"shelf",f,"haiku",False) for k in K for f in("name","fits","all") for h,r in runs(k)])
    if what=="parts": order([job_part(k,h,r,p,"haiku",r<2 and p!="moments") for k in K for p in("moments","timing","placing") for h,r in runs(k)]+[job_part(k,h,0,p,"code",True) for k in K for p in("timing","placing") for h in held(k)])
    if what=="sonnet": order([job_part(k,h,r,p,"sonnet",p!="moments") for k in K for p in("moments","timing","placing") for h,r in runs(k,1)]+[job_choose(k,h,r,"both","used","sonnet",True) for k in K for h,r in runs(k,1)]+[job_whole(k,h,r,"sonnet") for k in K for h,r in runs(k,1)])
    if what=="sonnet2": OPT.update(long=True); order([job_whole(k,h,r,"sonnet",True,tag="habits") for k in K for h,r in runs(k,1)])
    if what=="timing2":
        OPT.update(looks=True,said=True,long=True)
        order([job_part(k,h,0,"timing","code",True,"long") for k in K for h in held(k)]+[job_part(k,h,r,"timing","haiku",r<2,"long") for k in K for h,r in runs(k)])
    if what=="whole2":                                                         # his own words, the looks of a new card, timing and placing by code
        OPT.update(looks=True,said=True,long=True); order([job_whole(k,h,r,"haiku",True,"shelf",tp,"used","words+looks") for k in K for tp in sys.argv[3].split(",") for h,r in runs(k)])
    if what=="whole": order([job_whole(k,h,r,"haiku",True,sys.argv[3] if len(sys.argv)>3 else "shelf",sys.argv[4] if len(sys.argv)>4 else "haiku") for k in K for h,r in runs(k)])
