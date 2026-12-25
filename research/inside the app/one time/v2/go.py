import sys; from shots import *
# go.py look [names] : 3 stills a shot ; go.py film [names]
def run_cmds(c): 
    print(mc_film.run([{"cmd":["tick unfreeze"],"cam":[X+350,-40,0,0,20],"settle":40},{"cmd":c,"settle":40}],OUT+"/x",name="ot2c",game="mod4"))
mode=sys.argv[1]; names=sys.argv[2:]; nums=[]
for i,(a,n,fn,tod,o,k) in enumerate(SH):
    if names and n not in names: continue
    b=(SH[i+1][0]-1) if i+1<len(SH) else TOTAL
    if k.get("pre"): run_cmds(k["pre"])
    if mode=="look":
        pk=sorted({a+1,(a+b)//2,b-1}); film(n,a,b,fn,tod,o,only=pk); nums+=pk
    else:
        film(n,a,b,fn,tod,o); nums+=[a+round((b-a)*q/5) for q in range(6)]
        os.makedirs(OUT+"/lab",exist_ok=True); json.dump({f:LAB[f] for f in LAB if a<=f<=b},open(f"{OUT}/lab/{n}.json","w"))
    if k.get("post"): run_cmds(k["post"])
    sheet(nums,f"{mode}.png","try" if mode=="look" else "film",200,9 if mode=="look" else 12)
