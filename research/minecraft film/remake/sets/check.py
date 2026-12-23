"""Every shot's smoothness by the camera helper's measure; cuts are the shots' borders."""
import sys, os
sys.path.insert(0, "research/minecraft film/remake/sets"); from shots import *; import smooth_ as sm
cuts = [s.a for s in Shot.all]; r = sm.check(OUT, cuts); print(r["pictures"], "pictures")
for s in sorted(Shot.all, key=lambda s: s.a):
    b = [x for x in r["bad"] if s.a < x[0] <= s.b]
    if b: print(s.name, b)
