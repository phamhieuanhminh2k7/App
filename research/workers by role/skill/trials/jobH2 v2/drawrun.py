import sys,os,json,re,math,importlib.util
sys.path.insert(0,'tools'); D=os.path.relpath(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,D)
from role_run import call
import checks
if '--write' in sys.argv:
    x=call(role='drawing',model='sonnet',prompt=open(D+'/draw_order.txt',encoding='utf-8').read(),run=D+'/draw',out=D+'/draw/raw.py')
    open(D+'/draw.py','w',encoding='utf-8').write(re.sub(r'^```\w*\n|\n?```\s*$','',x['text'].strip()))
    print(x['ok'],x['dollars'],x['seconds'])
sp=importlib.util.spec_from_file_location('draw',D+'/draw.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
for name in sys.argv[1:]:
    if name=='--write': continue
    path,*v=name.split(':')
    F,S=checks.check(checks.parse(open(D+'/'+path,encoding='utf-8').read()),v[0] if v else None)
    n=0;bad=[]
    for s in S:
        for sh in m.draw(s):
            n+=1
            for k,val in sh.items():
                nums=[val] if isinstance(val,(int,float)) else ([c for p in val for c in p] if k=='points' else [])
                if any(not math.isfinite(c) for c in nums): bad.append((s['t'],sh['k'],k))
            if sh['k']=='text' and not (0<=sh['x']<=1080 and 0<=sh['y']<=1920): bad.append((s['t'],'text out',sh['s']))
    print(path,'faults',len(F),'frames',len(S),'shapes',n,'draw faults',len(bad),bad[:3])
