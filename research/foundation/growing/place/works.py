"""the approved works 1..10 (and, with argument drift, the drift ones), one after the other"""
import sys; sys.path.insert(0,"research/foundation/growing/place")
from lib import *
TASTE=read(H+"taste.md")
def sonnet_prompt(i,st,rules=None):
    ids=list(CARDS)
    return f"""{JOB}

YOUR JOB: choose which moments of the script below get something, which card, when it comes and goes, where it stands and how big. Not every sentence needs something. Help the viewer understand and feel each beat; keep a rhythm.

{ROWS}

{rules_text(st['rules'])}

CARDS THIS CLIENT ALREADY APPROVED, and where they were used:
{shelf_text(st)}

ALL CARDS OF THE DATABASE
{cards_text(ids)}

{examples(st)}

THE NEW SCRIPT (sentence, its seconds, every word with its number)
{script(i)}

Answer with only the JSON list of rows, in the order of time."""
def judge(i,rows,rnd,taste):
    P=picture(i,rows,H+f"pictures/work {i} round {rnd}.png")
    q=f"""You stand in for ONE client who ordered a video. The worker does not know what you like: only your notes tell him.

WHAT THE VIDEO IS: {script_brief(i)}

WHAT YOU LIKE (never quote this list, never say that a list exists):
{taste}

Look at the picture. Is it what you like? Give at most 3 notes, the ones that bother you most, in the loose words of a client who is no professional ("too small", "why is there a woman now", "take that away"), each about something you SEE. Each names the letter of the still it is about, or null when it is about the whole video. If everything you like is kept, approve without notes. Do not invent complaints beyond what you like, unless something is plainly wrong for the sentence.
Answer with only JSON: {{"approve": true|false, "notes": [{{"text": "...", "row": "a"|null}}], "breaks": ["T-numbers that are broken now, all of them, also those you did not note"]}}"""
    r=look(RUN,"judge work","opus",[P],q); a=find_json(r["text"]) or {}
    return a.get("approve"),[n for n in a.get("notes") or [] if n.get("text")][:3],a.get("breaks"),r
FORMS="""A CHECK is one of these closed forms (a program runs it on the rows of EVERY later video). Optional "where" picks rows by their fields, for example {"section":"objects"} or {"last_sentence":true}; a list as value means any of them.
{"field": F, "op": "min"|"max"|"in"|"not_in"|"equals", "value": ..., "where": {...}}   on every row that fits "where"
{"count": "rows"|"distinct:F"|"filled:F", "op": "min"|"max", "value": n, "where": {...}}   how many rows / different values / rows whose field is not empty
{"gap": ["from","to"], "op": "min"|"max", "value": seconds}   the empty time between one thing's end and the next one's beginning
{"length": ["from","to"], "op": "min"|"max", "value": seconds, "where": {...}}   how long a thing stands
{"last": F, "op": ..., "value": ...} or {"first": F, ...}   the last / first row of the video
Fields F: card (id), section (effects, objects, marks, signs, transitions, stickers), place, column (left, middle, right), size (share of the width), sound (id or null), sentence (number, 1 = the first sentence), last_sentence (true/false), until_sentence_end (true/false: it stays until its sentence is over), moment, from, to (seconds)."""
def take(i,note,before,after,rules):
    base=f"""A client gave a note on a video. Turn it into RULES for all his later videos: one rule for every separate wish in the note (usually one, at most 3).

THE JOB THE NOTE IS ABOUT: things (cards) are laid on a video at chosen words. The parts of the job: moments (which words get something, how many), choosing (which card, which sound), timing (when it comes and goes, how long, the pause between), placing (where, how big).

THE NOTE: "{note['text']}"  (about {'row '+note['row'] if note.get('row') else 'the whole video'})
ROWS BEFORE THE NOTE
{chr(10).join(r['id']+' '+json.dumps({k:r[k] for k in FIELDS},ensure_ascii=False) for r in before)}
ROWS AFTER IT (the client saw these next)
{chr(10).join(r['id']+' '+json.dumps({k:r[k] for k in FIELDS},ensure_ascii=False) for r in after)}
WHAT THE CARDS ARE: {'; '.join(line(c,'what') for c in dict.fromkeys(r['card'] for r in before+after))}

RULES KEPT SO FAR
{chr(10).join(r['id']+': '+r['rule'] for r in rules) or '(none)'}

{FORMS}

Leave no wish of the note out. Write each rule as ONE general sentence that would also be right for another script (name the sort of moment, never this video's words). When the client wants or refuses a certain thing, the rule NAMES that card by its id, as it stands in the rows (his "light" or "man" is one certain card, not "a grey object"). Not wider than the note.
"part": the one part the note is about. "same": the id of a kept rule that already says it (then the rest may be null), else null. "replaces": ids of kept rules that the note makes wrong or that your sentence now says better, else [].
"check": the closed form if one of them says the rule fully or in its main part, else null.
Answer with only a JSON list of 1 to 3 of these: [{{"part": "moments"|"choosing"|"timing"|"placing", "rule": "...", "check": {{...}}|null, "same": null, "replaces": []}}]"""
    ids=[r["id"] for r in rules]
    def ck(v): return [f"rule {n+1}: {x}" for n,q in enumerate(v) for x in one(q)] if isinstance(v,list) and v else ["must be a JSON list of rules"]
    def one(v):
        if not isinstance(v,dict): return ["must be a JSON object"]
        if v.get("same"): return [] if v["same"] in ids else ["same names no kept rule"]
        f=[]
        if v.get("part") not in("moments","choosing","timing","placing"): f.append("part is wrong")
        if not v.get("rule"): f.append("rule is missing")
        if any(x not in ids for x in v.get("replaces") or []): f.append("replaces names no kept rule")
        if v.get("check"):
            w=check_ok(v["check"])
            if w: f.append("check: "+w)
            else:
                if not run_check(v["check"],before): f.append("check: it finds no fault in the rows BEFORE the note, so it does not say what the client meant (write a better one, or null)")
                b=run_check(v["check"],after)
                if b: f.append("check: it still finds faults in the rows AFTER the note, which the client accepted: "+"; ".join(b[:3])+" (write a better one, or null)")
        return f
    a=ask_json(RUN,"take note","haiku",base,ck); L=a["value"] if isinstance(a["value"],list) else [{"part":"choosing","rule":note["text"],"check":None}]; out=[]
    for v in L[:3]:
        if not isinstance(v,dict): continue
        bad=one(v); v["check_left"]=bad
        if any(x.startswith("check") for x in bad): v["check"]=None
        if v.get("same") and v["same"] not in ids: v["same"]=None
        if not v.get("same") and not v.get("rule"): continue
        v["replaces"]=[x for x in v.get("replaces") or [] if x in ids]; out.append(v)
    return out,a
def make(i,st,num,taste,first=None,who="sonnet"):
    """one approved work. first: rows already made by somebody (the drift: only failed parts are made again)"""
    t0=time.time(); d={"sonnet":0,"judge":0,"take":0}; notes=[]; hist=[]
    if first is None:
        a=ask_json(RUN,"make work","sonnet",sonnet_prompt(i,st),lambda v:faults(i,v,st["rules"])); d["sonnet"]+=a["dollars"]; sec=a["seconds"]; v=a["value"]; firstf,left=a["first"],a["faults"]
        if shape(i,v): v=[x for x in v if not shape(i,[x])]
        rows=finish(i,v)
    else: rows=first; sec=0; firstf=left=[]
    versions=[rows]; taken=[]; rules=list(st["rules"]); made=[]
    for rnd in (1,2,3):
        ok,ns,br,r=judge(i,rows,rnd,taste); d["judge"]+=r["dollars"]; hist.append({"round":rnd,"approve":ok,"breaks":br,"notes":ns})
        if ok or not ns or rnd==3: break
        q=f"""{sonnet_prompt(i,st)[:-len('Answer with only the JSON list of rows, in the order of time.')]}
YOUR ROWS (the letter is how the client names them)
{chr(10).join(x['id']+' '+row_line(x) for x in rows)}

THE CLIENT SAW IT AND SAYS
{chr(10).join('- '+('row '+n['row']+': ' if n.get('row') else 'the whole video: ')+n['text'] for n in ns)}

Change what the notes ask for, everywhere in the video where the same thing is wrong, and leave every other row exactly as it is. Answer with only the whole JSON list of rows."""
        a=ask_json(RUN,"apply notes","sonnet",q if first is None else q.replace("Change what the notes ask for","The client's newest words stand above every older rule. Change what the notes ask for"),lambda v:faults(i,v,st["rules"] if first is None else [])); d["sonnet"]+=a["dollars"]; sec+=a["seconds"]
        v=[x for x in (a["value"] or []) if not shape(i,[x])]; new=finish(i,v) if v else rows
        for n in ns: made.append((n,rnd,rows,new))
        rows=new; versions.append(rows)
    for n,rnd,b,af in made:
        L,ans=take(i,n,b,af,rules); d["take"]+=ans["dollars"]
        for k in L:
            k.update(id=f"r{num}{LET[len(taken)]}",note=n["text"],row=n.get("row"),round=rnd,first_try=not ans["first"])
            if k["replaces"]: rules=[r for r in rules if r["id"] not in k["replaces"]]
            if not k.get("same"): rules.append(k)
            taken.append(k)
    before=set(st["shelf"]); vis=[r["card"] for r in rows]
    w={"id":i,"input":INP[i],"rows":rows,"pieces":[{"id":c,"card":{"what":ALL[c]["what"]},"file":None,"new":c not in before} for c in dict.fromkeys(vis+[r["sound"] for r in rows if r["sound"]])],
       "notes":[{"text":k["note"],"row":k["row"],"part":k.get("part"),"rule":k.get("rule"),"check":k.get("check"),"round":k["round"]} for k in taken],"dollars":round(sum(d.values()),4),"money":{k:round(v,4) for k,v in d.items()},
       "seconds":round(sec),"clock":round(time.time()-t0),"standin":True,"who":who,"taken":taken,"rounds":hist,"first_faults":firstf,"left":left,"versions":versions,"coverage_shelf":round(sum(c in before for c in vis)/max(1,len(vis)),2)}
    save(H+f"works/{i}.json",w)
    print(f"work {i}: rows {len(versions[0])}->{len(rows)}, notes {len(made)} rules {len(taken)} {[h['breaks'] for h in hist]} approve {hist[-1]['approve']} ${w['dollars']} {w['money']} {w['seconds']}s shelf {w['coverage_shelf']}",flush=True)
    for k in taken: print("    ",k["note"][:110],"=>",k.get("same") or k.get("rule"),"|",json.dumps(k.get("check")),flush=True)
    return w
if __name__=="__main__":
    for n in range(1,11):
        if os.path.exists(H+f"works/{n}.json"): continue
        make(str(n),store(n-1),n,TASTE)
