import sys,os,json
sys.path.insert(0,'tools'); D=os.path.relpath(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,D)
from role_run import call,call_many
import checks,run
sys.stdout.reconfigure(encoding='utf-8')
R=D+'/b'; os.makedirs(R,exist_ok=True)
O=run.ORDER
sheet=O[:O.index('FILE FORM')].replace('You write only DATA.','Several workers each write one part of the DATA.')
detail={l.split(':')[0]:l for l in O[O.index('FILE FORM'):].split('\n') if ':' in l}
MOVE='{"who":"XXX","at":NN,"spot":"XXX"}  ("at" is the second the figure ARRIVES; code makes it set off in time; it stands until then)'
ROLES={
'heist':('You own the thief, the lookout and the painting. Nobody else moves them. Lines 2,3,5,6,8,10,11 are yours. Plan the thief so that guards can stay out of the rooms he is in.',
  '{"moves":[rows like '+MOVE+'],"grab":[{"who":"XXX","at":NN,"act":"take"},{"who":"XXX","at":NN,"act":"give","to":"XXX"}]}  who is thief or lookout only',[]),
'guards':('You own guard1 and guard2. Lines 1,4,9,12 are yours. Never put a guard in a room the thief is in at that time (read his file; a walk passes through the rooms between).',
  '{"moves":[rows like '+MOVE+']}  who is guard1 or guard2 only',['heist']),
'cat':('You own the cat. Lines 7,8,13 are yours (on line 8 it must already be in the gallery and stay there). Do not stand on any other figure.',
  '{"moves":[rows like '+MOVE+']}  who is cat only',['heist','guards']),
'show':('You own the view and the word tags, for all 13 lines.',
  '{"view":[{"at":NN,"follow":"XXX","zoom":NN}],"words":[{"line":NN,"text":"XXX"}]}\n'+detail['view']+'\n'+detail['words'],['heist','guards','cat']),
}
files={}
def prompt(r,extra=''):
    own,form,reads=ROLES[r]
    s=f"YOUR ROLE: {r}. {own}\n\nFILE FORM (answer with only this JSON; NN and XXX are not usable values)\n{form}\n"
    for x in reads: s+=f"\nFILE OF {x} (read it, you cannot change it):\n{files[x]}\n"
    return s+extra
def join():
    d={'moves':[],'grab':[],'view':[],'words':[]}; bad=[]
    for r,t in files.items():
        try:
            j=checks.parse(t)
            for k in d: d[k]+=j.get(k,[])
        except Exception as e: bad.append((0,r,'file',f'does not parse: {e}'))
    return d,bad
def allfaults(variant=None):
    d,bad=join(); F,S=checks.check(d,variant); return bad+F
def do(r,extra,tag):
    x=call(role=r,model='haiku',prompt=prompt(r,extra),system=sheet,run=R,out=f'{R}/{r}_{tag}.json')
    print(r,tag,x['ok'],x['dollars'],x['seconds'],x['error'],flush=True); return x['text']
if __name__=='__main__':
    for r in ROLES:   # waves: each reads the ones before
        files[r]=do(r,'','v1')
    F=allfaults(); print('first try',len(F),'\n'+checks.fmt(F))
    open(R+'/faults1.txt','w',encoding='utf-8').write(checks.fmt(F))
    best,bF=dict(files),F
    for rnd in (2,3):
        if not bF: break
        files.clear(); files.update(best)
        for r in ROLES:
            mine=[x for x in allfaults() if x[1]==r]
            if not mine: continue
            files[r]=do(r,f"\nYOUR FILE FROM BEFORE:\n{files[r]}\n\nCODE FOUND THESE FAULTS:\n{checks.fmt(mine)}\n\nChange only what these need, keep every rule, answer with the whole file.",f'v{rnd}')
        F=allfaults(); print('round',rnd-1,len(F),'\n'+checks.fmt(F))
        open(f'{R}/faults{rnd}.txt','w',encoding='utf-8').write(checks.fmt(F))
        if len(F)<len(bF): best,bF=dict(files),F
    files.clear(); files.update(best)
    d,_=join(); json.dump(d,open(R+'/best.json','w',encoding='utf-8'))
    for r in ROLES: open(f'{R}/{r}_best.json','w',encoding='utf-8').write(files[r])
    print('BEST',len(bF))
