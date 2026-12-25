"""Film the shots one by one; stop at once if the pause menu is in the pictures."""
import sys, time, menu, os; import shots as Q; from kit import *
for s in Q.SH:
    fs = [f"{OUT}/full/f{f:05d}.png" for f in range(s.a, s.b + 1)]
    if all(os.path.exists(f) for f in fs): continue
    film(s); b = menu.bad(fs)
    if b: [os.remove(f) for f in fs]; print("MENU", s.__name__, len(b), time.strftime("%H:%M:%S"), flush=True); sys.exit(1)
print("ALL CLEAN", time.strftime("%H:%M:%S"), flush=True)
