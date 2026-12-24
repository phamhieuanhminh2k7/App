# One turn at the PC's lock for several programs in a row (the line is long when many work): python slow.py batch.py jobs.txt     one command a line (python file and its words); stops at the first that fails
import shlex, subprocess, sys
for l in open(sys.argv[1], encoding="utf-8"):
    if not l.strip() or l[0] == "#": continue
    c = shlex.split(l.replace("#go on", "")); print("\n>>", l.strip()[:200], flush=True); r = subprocess.run([sys.executable, *c] if c[0].endswith(".py") else c).returncode
    if r and not l.rstrip().endswith("#go on"): print("STOPPED: ended with", r); sys.exit(r)
print("ALL DONE")
