from lib import *
for h in habits(upto(4)): print(h["part"],h["rule"],h["check"])
print([ [round(b["from"]-a["to"],2) for f in [sorted(flat(w["input"],w["rows"]),key=lambda r:r["from"])] for a,b in zip(f,f[1:])] for w in upto(4).works], [[(r["y"]-r["h"]/2) for r in w["rows"]] for w in upto(4).works],[[r["piece"] for r in w["rows"]] for w in upto(4).works])
