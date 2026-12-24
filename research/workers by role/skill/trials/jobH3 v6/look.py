import json, sys, copy
sys.path.insert(0,"../../../../../tools"); from run import *
d,_=load("b/v2r.json"); W=build(copy.deepcopy(d))
summary="\n".join(f"line {l['line']}: holder {l['holder']}, moves {l['move']}, camera {l['camera']}, do {l['do']}, label {l['label']!r}" for l in W["lines"])
p=f"""You look at the files of a 60 second animation (no picture exists for you). A program computes places, moving, camera and draws the letter on its holder.
{SHEET.replace('Check every rule before you answer.','')}

THE DRAWINGS AS WRITTEN:
{json.dumps(d['drawings'],separators=(',',':'))}
WHAT THE PROGRAM DOES:
{summary}
Draw order, back to front: {", ".join(ORDERD)}. Every drawing stands with its bottom middle on the ground line unless moved up.

Name up to three things a viewer would notice as wrong: answer only [{{"change": "...", "where": "drawing name"}}] or []. Only drawings and labels can be changed. None may break a rule above."""
ask("b","look","sonnet",p,"b/look.json"); print(open("b/look.json",encoding="utf-8").read())
