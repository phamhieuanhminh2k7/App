# Waits in the PC's one line for heavy work and, when it is our turn, runs the commands that are ready: python turn.py <name>
# The commands stand in C:/Users/Quan/raw-work/resources/turns/<name>.json: [[program, arg, ...], ...]. Not there yet when the turn comes: the place is given up and asked for again.
import os, sys, json, time, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")); sys.path.insert(0, os.path.join(APP, "engine")); import safe
name = sys.argv[1]; T = "C:/Users/Quan/raw-work/resources/turns/"; f = T + name + ".json"
while True:
    with safe.heavy("resource database: " + name):
        if os.path.isfile(f):
            with open(T + name + ".log", "w", encoding="utf-8") as log:
                for c in json.load(open(f, encoding="utf-8")):
                    t = time.time(); r = subprocess.run(c, cwd=APP, stdout=log, stderr=subprocess.STDOUT, creationflags=0x08000000); log.write(f"\n== {r.returncode} in {time.time() - t:.0f} s: {' '.join(c)[:200]}\n"); log.flush()
            os.replace(f, T + name + ".done.json"); break
    time.sleep(2)
