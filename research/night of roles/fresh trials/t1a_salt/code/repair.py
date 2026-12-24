import sys,shutil
F="research/night of roles/fresh trials/t1a_salt"
def sub(f,a,b):
    p=f"{F}/code/{f}"; s=open(p,encoding="utf-8").read(); assert a in s,(f,a); open(p,"w",encoding="utf-8",newline="\n").write(s.replace(a,b))
# 1 a spoken word stays in the line
sub("flow.py",'lab = str(e.get("label", label) or ""); painted = {}','lab = str(e.get("label", label) or ""); painted = {}\n            if any(plain(w) in pl for w in lab.split() if plain(w)): lab = ""')
# 2 a word may only fall when it ends its phrase (else it lands out of reading order)
sub("flow.py",'if act[0] in ("press", "spring", "hit", "shake"):','if act[0] == "press" and j != len(raw) - 1: pass\n                elif act[0] in ("press", "spring", "hit", "shake"):')
# 3 a little word is never alone, also beside the key word
sub("flow.py",'                j += 1\n            x0, y0','                    if j + 1 < len(out): out[j + 1] = out[j] + out[j + 1]; del out[j]; continue\n                    if j: out[j - 1] += out[j]; del out[j]; continue\n                j += 1\n            x0, y0')
# 4 nothing drawn or printed under 55 px; no neighbour captions (they were under 55 px)
sub("stage.py",'if nx - nw * s / 2 < 1080 and min(nw, nh) * s > 1.5:','if nx - nw * s / 2 < 1080 and nh * s >= 55:')
sub("stage.py",'if min(1, p) > .8 and nw * s > 40: d.text','if False: d.text')
sub("stage.py",'if px > 34 and fw > 60:','if px >= 75 and fw > 60:')
shutil.copytree(f"{F}/code/runs/salt",f"{F}/code/runs/salt2")
