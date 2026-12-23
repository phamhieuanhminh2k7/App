# On another PC: makes this PC trust the projects (skill files) that came with the copy from GitHub.
# A skill file is signed with the key of the PC that wrote it (skills/.machine, never shared), so on a new PC it opens but does not run.
# This signs every skills/*.flow and skills/*.skill again with THIS PC's own key. Run it once after the copy, and only on files you trust:
#   python tools/trust_skill.py            -> signs them all and says which
#   python tools/trust_skill.py --look     -> only says which are trusted here and which are not
import os, sys, json, glob
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(APP, "engine")); sys.stdout.reconfigure(encoding="utf-8")
import skills as S
look = "--look" in sys.argv
for f in sorted(glob.glob(os.path.join(S.SKILLS, "*.flow")) + glob.glob(os.path.join(S.SKILLS, "*.skill"))):
    d = json.load(open(f, encoding="utf-8")); d.pop("trusted", None); was = S.trusted(d)
    if d.get("outside") and not was: print("from a file:     " + os.path.basename(f) + " (trust it in the app: there it says what will run)"); continue
    if not was and not look:
        d["sig"] = S._sig(d); tmp = f + ".tmp"
        json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(tmp, f)
    print(("trusted already: " if was else "NOT trusted:     " if look else "signed now:      ") + os.path.basename(f))
