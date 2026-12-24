import re,sys,json,io,os
F="research/night of roles/fresh trials/t1a_salt"
def sub(f,a,b):
    p=f"{F}/code/{f}"; s=open(p,encoding="utf-8").read(); assert a in s,(f,a); open(p,"w",encoding="utf-8",newline="\n").write(s.replace(a,b))
sub("stage.py",'os.path.join(HERE, "../../kinds by skill/words on screen/tool/paints.py")','os.path.join(HERE, "paints.py")')
sub("flow.py",'s.ask("orchestrator", "opus", msg)','s.ask("orchestrator", "sonnet", msg)')
sub("flow.py",'ANSWER with ONLY these lines:\nTHING:','''WHAT MAKES THESE FILMS LIKED (words plus pictures that act out what is said): a named thing or act: the thing shows it; a number that matters: first and big; a size or growth: TRUE scale beside something known; not or wrong: struck through just after heard; again or many: repeat or a burst; the biggest moment: a still hold, then the change ON the word; but or yet: another ground; the last thought: the first look comes back, 1 to 4 words, still. A new ground only at a turn. A picture on about two moments in three, never two moments in a row bare. A state never says the opposite of the voice and stays at least 1 s; something changes at least every 3 s; never the last state on the last word. A word printed on the thing belongs to it alone.

ANSWER with ONLY these lines:
THING:''')
sub("flow.py",'safe.heavy(f"words D: check {os.path.basename(s.dir)}")','safe.heavy("fresh trial t1a: check")')
sub("flow.py",'safe.heavy(f"words D: stills")','safe.heavy("fresh trial t1a: stills")')
sub("flow.py",'safe.heavy(f"words D: film {os.path.basename(s.dir)}")','safe.heavy("fresh trial t1a: film")')
sys.path.insert(0,f"{F}/code"); import kin
txt=open(f"{F}/job.txt",encoding="utf-8").read().split("SCRIPT (use it word for word):")[1].strip()
t=kin.estimate(txt,wpm=156)
json.dump(t,open(f"{F}/times.json","w",encoding="utf-8"),ensure_ascii=False,indent=0)
print(len(t["words"]),t["length"],t["words"][-1]["e"])
