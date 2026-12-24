import sys,json,time; sys.dont_write_bytecode=True
D="research/workers by role/skill/trials/job10 v1"
sys.path.insert(0,"tools"); sys.path.insert(0,D)
from role_run import call, call_many
from checks import *
R=D+"/run"
SHEET="""SUBTITLE CARDS for a 19.5 second video. A transcript of 39 words; each word has an id (w01..w39) and the second it starts. Code writes the card text and the seconds; you only point at ids.
A card is a run of neighbouring words from ONE sentence, 1 to 4 words. Every word is in exactly one card, in order.
A card's id is "c" plus the number of its first word (card starting at w07 is c07).
One stressed word at most per sentence: the word that carries the point.
Roles: cards owns where each card begins and ends. stress owns the stressed words. holds owns whether a card stays up until the next one.
Use only ids that are given to you. If something you need is not here, write MISSING: name."""
WORDS="WORDS (id second word), one sentence per block:\n"+"\n\n".join(k+":\n"+"\n".join("%s %.1f %s"%(x,W[IX[x]]["t"],W[IX[x]]["word"]) for x in v) for k,v in SENT.items())
ROLE={
"cards":"""YOUR ROLE: cards. You own one thing: how the words are grouped into cards, through the whole video.
File form (example, the NN values cannot be used):
{"cards":[{"id":"cNN","from":"wNN","to":"wNN"}]}
A one-word card has the same id in from and to.
Break where a speaker would breathe or where the meaning turns; do not leave a lonely small word at the end of a card. A card never joins two sentences. 1 to 4 words.
Do not write the words, the seconds or any note about your reasons.
%s
Answer with only the file."""%WORDS,
"stress":"""YOUR ROLE: stress. You own one thing: which word is stressed, through the whole video. At most one per sentence; a sentence may have none. Stress the word a viewer must not miss.
File form (example, the NN values cannot be used):
{"stress":[{"sentence":"sNN","word":"wNN"}]}
Usable words per sentence, and nothing else:
%s
Do not write anything but the file.
Answer with only the file."""%"\n".join(k+": "+", ".join("%s=%s"%(x,W[IX[x]]["word"]) for x in v if W[IX[x]]["word"].strip(".,").lower() not in FUNC) for k,v in SENT.items())}
def holds_order(cards):
    lines=[]
    for r in cards["cards"]:
        ids=[w["id"] for w in W[IX[r["from"]]:IX[r["to"]]+1]]
        lines.append("%s starts %.1f, last word starts %.1f: %s"%(r["id"],W[IX[ids[0]]]["t"],W[IX[ids[-1]]]["t"]," ".join(W[IX[x]]["word"] for x in ids)))
    return """YOUR ROLE: holds. You own one thing: for every card, whether it stays on screen until the next card ("until_next") or goes away 0.7 s after its last word starts, leaving the screen empty for a moment ("clear").
Use "until_next" while the thought is running on. Use "clear" only where the speaker stops and a short empty screen helps the next line land.
File form (example, cNN cannot be used):
{"holds":[{"card":"cNN","stay":"until_next"}]}
One row per card, in order, "stay" is exactly "until_next" or "clear".
THE CARDS (the video ends at 19.5):
%s
Answer with only the file."""%"\n".join(lines)
def run(names,prompts,tag):
    jobs=[{"role":n+tag,"model":"haiku","prompt":prompts[n],"system":SHEET,"out":R+"/%s%s.txt"%(n,tag)} for n in names]
    res=call_many(jobs,run=R,at_once=6); got={}
    for n,j,r in zip(names,jobs,res):
        open(R+"/%s%s.prompt.txt"%(n,tag),"w",encoding="utf-8").write(SHEET+"\n-----\n"+prompts[n])
        if not r["ok"]: print("CALL FAILED",n,r["error"]); got[n]=None; continue
        try: got[n]=parse(r["text"])
        except Exception as e: got[n]=None; print(n,"does not parse",e)
    return got
def save(name,d): json.dump(d,open(D+"/"+name,"w",encoding="utf-8"),indent=0,ensure_ascii=False)
def checks(c,s,h,maxw):
    F=check_cards(c,maxw)+check_stress(s)
    if not F: F+=check_holds(h,c)
    if not F: F+=check_joined(join(c,s,h))
    return F
def repair(role,have,faults,prompts,tag):
    p=prompts[role]+"\n\nYOUR FILE AS IT IS:\n%s\n\nFAULTS FOUND BY CODE:\n%s\nChange only what these need, answer with the whole file."%(json.dumps(have),"\n".join(faults))
    return run([role],{role:p},tag)[role]
