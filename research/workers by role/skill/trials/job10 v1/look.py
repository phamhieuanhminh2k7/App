import sys,json
exec(open("research/workers by role/skill/trials/job10 v1/run.py",encoding="utf-8").read())
def look(out,tag):
    p="""THE ORDER: subtitle cards for a short video. Each card 1 to 4 words with start and end, at most one stressed word per sentence, the stressed words carry the point. The video ends at 19.5.
THE RESULT, one card per line: start end "text" [stressed word]. Code already checked word order, lengths and overlaps.
%s
Say no only for what a viewer would notice as wrong. Name the one most important change.
Roles: cards (where cards begin and end), stress (which word is stressed), holds (whether a card stays until the next).
Answer only {"ok":true} or {"ok":false,"role":"...","change":"..."}"""%"\n".join('%s %s "%s" [%s]'%(x["start"],x["end"],x["text"],x.get("stress","")) for x in out)
    r=call(role="look"+tag,model="sonnet",prompt=p,out=R+"/look%s.txt"%tag,run=R)
    open(R+"/look%s.prompt.txt"%tag,"w",encoding="utf-8").write(p)
    print(r["ok"],r["text"],r["error"])
