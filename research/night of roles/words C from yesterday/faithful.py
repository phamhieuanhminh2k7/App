# do the pieces, given yesterday's settings, draw yesterday's pictures? compares every 7th frame of the paint function
import importlib.util, os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "../../..")
def load(p, n):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m
K = load(os.path.join(R, "research/kinds by skill/words on screen/tool/kinetic.py"), "kinetic")
old = load(os.path.join(R, "research/kinds by skill/words on screen/remake/hero/moves.py"), "old"); new = load(os.path.join(H, "yesterday/pieces.py"), "new")
look = {"font": "impact", "colours": {}, "accent": "accent"}; bad = []
for f in range(0, 1422, 7):
    a, b = K.Kit(look, .25), K.Kit(look, .25); old.hero(a, f, None); new.hero(b, f, None); d = float(np.abs(a.a - b.a).mean())
    if d > .5: bad.append((f, round(d, 2)))
print("frames compared", len(range(0, 1422, 7)), "different", len(bad), bad[:30])
