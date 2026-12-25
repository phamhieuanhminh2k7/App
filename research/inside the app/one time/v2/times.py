import os,re
T="research/inside the app/user/topics/"
S=["This wooden rowing boat does 262 kilometres an hour.","To see how wrong that is, start on foot.","This guy walks at about fifteen, which is already a jog.","When he sprints, he hits twenty, wearing a full suit of iron.","So he builds a whole railway, and the minecart does twenty-nine.","Usain Bolt would overtake it on foot.","Then he drops a five-plank boat on blue ice and starts rowing.","Now seventy-three blocks fly past every second.","But each block of blue ice takes eighty-one normal ice.","So one second of track eats almost six thousand.","And there's a pig in the back seat."]
def syl(w):
    if "262" in w: return 7
    return max(1,len(re.findall(r"[aeiouy]+",re.sub(r"(?<=[^aeiouyl])es?\b","",w.lower()))))
def load():
    p=T+"2 seconds.txt"; W={}; real=os.path.exists(p)
    if real:
        t=open(p,encoding="utf-8").read(); total=int(re.search(r"has (\d+) pictures",t)[1])
        for m in re.finditer(r"Line (\d+), pictures (\d+)-(\d+): (.*)",t):
            W[int(m[1])]=[(a,int(b)) for a,b in re.findall(r"(\S+)@(\d+)",m[4])]+[("",int(m[3]))]
    else:
        f=1.; 
        for i,l in enumerate(S):
            r=[]
            for w in l.split(): r.append((w,round(f))); f+=syl(w)*5.6+(5 if w[-1]=="," else 0)
            r.append(("",round(f))); W[i+1]=r; f+=8
        total=round(f)+8
    return W,total,real
if __name__=="__main__":
    W,t,r=load(); print(t,r); [print(k,v) for k,v in W.items()]
