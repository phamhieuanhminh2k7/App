import sys,os,json
sys.path.insert(0,'tools'); D=os.path.relpath(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,D)
import checks,run,roles
from role_run import call
sys.stdout.reconfigure(encoding='utf-8')
WISH="The painting should change hands INSIDE the storage room, not through the door: the lookout comes in to get it, and both stand on storage spots when it happens."
def change(o):
    o=o.replace("At the loading door, the painting changes hands.","In the storage room, the painting changes hands.")
    o=o.replace("-> thief gives the painting to lookout","-> thief gives the painting to lookout while BOTH stand on storage spots")
    return o
def load(p): return checks.parse(open(D+'/'+p,encoding='utf-8').read())
def others(a,b):
    f=lambda d:[json.dumps(r,sort_keys=True) for k in ('moves','grab','view','words') for r in d[k] if r.get('who') not in ('thief','lookout') and k!='grab']
    x,y=f(a),f(b); return len(set(x)^set(y))
def show(tag,d):
    F,_=checks.check(d,'storage'); print(tag,len(F),'\n'+checks.fmt(F)); return F
ORDER=change(run.ORDER)
# (a) one Haiku, whole file
old=open(D+'/a/best.json',encoding='utf-8').read(); show('a before the fix (new check)',checks.parse(old))
p=ORDER+"\n\nYOUR FILE FROM BEFORE:\n"+old+"\n\nTHE USER ASKS FOR THIS CHANGE:\n"+WISH+"\n\nChange only what this needs, keep every rule, answer with the whole file."
r=call(role='fix',model='haiku',prompt=p,out=D+'/a/fix1.json',run=D+'/a/fixrun'); print(r['ok'],r['dollars'],r['seconds'])
F=show('a fix try 1',checks.parse(r['text'])); best=r['text']
if F:
    r2=call(role='repair',model='haiku',prompt=ORDER+"\n\nYOUR FILE FROM BEFORE:\n"+best+"\n\nCODE FOUND THESE FAULTS:\n"+checks.fmt(F)+"\n\nChange only what these need, keep every rule, answer with the whole file.",out=D+'/a/fix2.json',run=D+'/a/fixrun'); print(r2['ok'],r2['dollars'],r2['seconds'])
    F2=show('a fix try 2',checks.parse(r2['text']))
    if len(F2)<len(F): best=r2['text']
print('a rows of others changed',others(checks.parse(old),checks.parse(best)))
# (b) the one role that owns it
for n in roles.ROLES: roles.files[n]=open(f'{D}/b/{n}_best.json',encoding='utf-8').read()
oldd,_=roles.join(); show('b before the fix (new check)',oldd)
roles.sheet=change(roles.sheet); roles.R=D+'/b/fixrun'; os.makedirs(roles.R,exist_ok=True)
roles.files['heist']=roles.do('heist',f"\nYOUR FILE FROM BEFORE:\n{roles.files['heist']}\n\nTHE USER ASKS FOR THIS CHANGE:\n{WISH}\n\nChange only what this needs, keep every rule, answer with the whole file.",'fix1')
d,_=roles.join(); F=show('b fix try 1',d)
prev=dict(roles.files)
if [x for x in F if x[3] and x[1]!='guards'] :
    for n in roles.ROLES:
        mine=[x for x in roles.allfaults('storage') if x[1]==n]
        if not mine or (n=='guards' and all('walking at least' in x[3] for x in mine)): continue
        roles.files[n]=roles.do(n,f"\nYOUR FILE FROM BEFORE:\n{roles.files[n]}\n\nCODE FOUND THESE FAULTS:\n{checks.fmt(mine)}\n\nChange only what these need, keep every rule, answer with the whole file.",'fix2')
    d2,_=roles.join(); F2=show('b fix try 2',d2)
    if len(F2)<len(F): d=d2
    else: roles.files.update(prev)
json.dump(d,open(D+'/b/fixed.json','w',encoding='utf-8'))
print('b rows of others changed',others(oldd,d))
