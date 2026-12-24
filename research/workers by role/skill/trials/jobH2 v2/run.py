import sys,os,json,time
sys.path.insert(0,'tools'); sys.path.insert(0,os.path.dirname(__file__))
from role_run import call
import checks
sys.stdout.reconfigure(encoding='utf-8')
D=os.path.relpath(os.path.dirname(os.path.abspath(__file__)))
ORDER=open(D+'/order.txt',encoding='utf-8').read()
def faults(text,variant=None):
    try: F,S=checks.check(checks.parse(text),variant)
    except Exception as e: return [(0,'heist','file',f'does not parse or has a wrong shape: {type(e).__name__}: {e}'[:200])]
    return F
def one(model,prompt,out,run,role):
    r=call(role=role,model=model,prompt=prompt,out=out,run=run)
    print(role,model,r['ok'],r['error'],r['dollars'],r['seconds'],flush=True)
    return r
def alone(model,run,order=ORDER,variant=None):
    os.makedirs(run,exist_ok=True)
    r=one(model,order,run+'/v1.json',run,'whole')
    F=faults(r['text'],variant); open(run+'/faults1.txt','w',encoding='utf-8').write(checks.fmt(F))
    print('first try',len(F),'faults\n'+checks.fmt(F))
    best,bF=r['text'],F
    if F:
        p=order+"\n\nYOUR FILE FROM BEFORE:\n"+r['text']+"\n\nCODE FOUND THESE FAULTS:\n"+checks.fmt(F)+"\n\nChange only what these need, keep every rule, answer with the whole file."
        r2=one(model,p,run+'/v2.json',run,'repair')
        F2=faults(r2['text'],variant); open(run+'/faults2.txt','w',encoding='utf-8').write(checks.fmt(F2))
        print('after repair',len(F2),'faults\n'+checks.fmt(F2))
        if len(F2)<len(bF): best,bF=r2['text'],F2
    open(run+'/best.json','w',encoding='utf-8').write(best)
    return best,bF
if __name__=='__main__':
    alone(sys.argv[1],D+'/'+sys.argv[2])
