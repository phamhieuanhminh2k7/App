import sys, subprocess
sys.path.insert(0, "tools"); sys.path.insert(0, "research/workers by role/skill/trials/jobH5 v6")
from run import *
w, src = sys.argv[1], sys.argv[2]
summ = subprocess.run(["node", f"{D}/summary.js", f"{D}/{w}/{src}"], capture_output=True, text=True, encoding="utf-8").stdout
p = (rd("order.txt") + "\n" + rd("sheet_b.txt") + f"\nThe worker's file:\n{rd(w+'/'+src)}\n\nWhat code made of it (true summary; frame 1080x1920; subtitles sit at y 1580-1800; drawings are ready-made, you cannot change them, only places, show lists and flows):\n{summ}\n"
     "Code limits: places never overlap (120 gap); a pipe runs through no other place; a named place is at least 180 px on screen; words at least 32 px; code already checked all of these.\n"
     "Up to three things a viewer would notice as wrong: answer only a JSON list [{\"change\":...,\"where\":...}] or []. None may break a rule of the order.")
r = ask(w, "look", p, f"{D}/{w}/look.json", model="sonnet"); print(r["text"])
