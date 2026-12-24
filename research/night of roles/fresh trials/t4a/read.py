import sys, json, re
sys.path.insert(0,"tools"); sys.stdout.reconfigure(encoding="utf-8")
from role_run import call
import build as _b, flow, stage
T="research/night of roles/fresh trials/t4a/"
NOTES=[re.match(r"\d+\. \[at ([\d.]+) s\] (.*)",l).groups() for l in open(T+"notes.txt",encoding="utf-8").read().splitlines() if re.match(r"\d+\.",l)]
CN={"#16161A":"near-black","#D9301A":"red","#FFFFFF":"white","#FFC400":"amber","#F4EFD9":"cream","#FFB52E":"orange","#12131A":"near-black","#B3261E":"dark red","#F2EEE6":"off-white","#FF6A45":"coral","#C8271A":"red"}
def lines(v):
    r=flow.Run(v); d=r.phrases(); sc=json.load(open(r.dir+"/score.json",encoding="utf-8")); tr=json.load(open(r.dir+"/track.json",encoding="utf-8"))
    starts=[0]+[max(0,round(r.W[p["ids"][0]]["s"]*30)-2) for p in d["phrases"][1:]]+[r.n]
    out=[]
    for i,(p,q) in enumerate(zip(d["phrases"],sc["screens"])):
        words=[]
        for l in q["lines"]:
            if l.get("painted"): words.append(f'"{l["say"]}" (falls on the thing)'); continue
            words.append(f'"{l["say"].replace("*","")}" {CN.get(l.get("colour"),"")}'+(" (big key word)" if "*" in l["say"] else ""))
        acts="; ".join(f'word {a["of"]} does {a["do"]}' for a in q.get("acts",[]) if a["do"]!="fade")
        things=[f'{d["thing"]} (gold, place {p["place"]}): {p["line"]}']+[f'{b} (yellow, stands beside)' for b in p["beside"]]
        for a in tr.get("added",[]):
            if a["from"]<starts[i+1] and a["to"]>starts[i]: things.append(f'{a["name"]} ({a["colour_name"]})')
        out.append(f'screen {i+1} | {starts[i]/30:.1f}-{starts[i+1]/30:.1f} s | said: {p["text"]} | background: {p["ground"]} | words: {", ".join(words)}'+(f' | {acts}' if acts else "")+" | things: "+"; ".join(things))
    return "\n".join(out)
def read(i, v, extra=""):
    sec,note=NOTES[i-1]; prev=NOTES[i-2] if i>1 else None
    msg=f"""A user watches a finished short video and writes a note. Read the note into a form. You change nothing.
THE VIDEO, one line a screen:
{lines(v)}

The player stands at {sec} s. "This" means what is on screen there.
Earlier note: {f'at {prev[0]} s: "{prev[1]}"' if prev else 'none'}
THE NOTE: "{note}"

Answer ONLY a JSON list, one entry for each wish:
[{{"kind": one of size|colour|move|time|speed|energy|simpler|remove|add|idea|text|longer|look|undo|nothing,
"target": "thing" (the carried seed/tree) | "background" | "word" | the name of a thing beside it | "screen" | "new",
"name": the name as written above (or of the new thing), "screens": [numbers], "direction": e.g. smaller, bigger, warmer, later, earlier, calmer, livelier, "" ,
"word": a spoken word if one matters else "", "text": new text or description of a new drawing else "", "assumed": what you had to guess, one short sentence}}]
If the video does not have the thing the note is about, use kind "nothing" and say so in "assumed". Do not put another thing in its place."""
    if extra: msg+="\n\n"+extra
    res=call(T+"calls","read","haiku",msg,T+f"calls/note{i}{'b' if extra else ''}.txt",effort="low")
    t=re.sub(r"```\w*","",res["text"] or "").strip()
    print("ok",res["ok"],"$%.5f"%res["dollars"],"%.1fs"%res["seconds"]); print(t)
if __name__=="__main__":
    read(int(sys.argv[1]), sys.argv[2], sys.argv[3] if len(sys.argv)>3 else "")
