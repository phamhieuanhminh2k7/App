# one call with changes to the owner: python change.py <way> <src> <out> <changes file> <role>
import sys
sys.path.insert(0, "tools"); sys.path.insert(0, "research/workers by role/skill/trials/jobH5 v6")
from run import *
w, src, out, ch, role = sys.argv[1:6]
p = order(w) + f"\n\nYOUR FILE:\n{rd(w+'/'+src)}\n\nCHANGES ASKED:\n{open(ch,encoding='utf-8').read()}\n\nChange only what these need; everything else stays letter for letter. Every rule still holds. Answer with the whole file."
r = ask(w, role, p, f"{D}/{w}/{out}")
if r["ok"]:
    n, l = check(f"{D}/{w}/{out}", "--hills" in sys.argv); print(n, "faults"); print("\n".join(l[:30]))
