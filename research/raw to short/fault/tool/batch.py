# Several heavy steps in ONE turn at the PC's lock, one after another:  python slow.py batch.py steps.txt    (a line = the words after "python", " | " between them; a step that fails is told, the rest goes on unless the line begins with "!")
import subprocess, sys, time
for l in open(sys.argv[1], encoding="utf-8").read().splitlines():
    if not l.strip() or l[0] == "#": continue
    must = l[0] == "!"; a = [x.strip() for x in l.lstrip("!").split(" | ")]; t = time.time(); r = subprocess.run([sys.executable, *a], capture_output=True, text=True, encoding="utf-8", errors="replace"); o = [x for x in (r.stdout + r.stderr).splitlines() if x.strip() and not x.startswith(("INFO:", "WARNING:", "I0000", "W0000"))]; print(f"--- {' '.join(a)[-150:]} ({time.time() - t:.0f} s, {'ok' if not r.returncode else 'FAILED'})", *(o[-12:] if not r.returncode else o[-25:]), sep="\n", flush=True)
    if r.returncode and must: sys.exit(1)
