# Every free check of the app, one after the other (no model, nothing paid, nothing that is heard), one line for each; then: did any of them touch the real folders?
# usage: python tools/check_all.py [a part of a name ...]      without a name all of them, about twenty minutes. The whole words of each lie in <temp>\app checks\
import os, re, sys, time, glob, tempfile, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); OUT = os.path.join(tempfile.gettempdir(), "app checks"); os.makedirs(OUT, exist_ok=True); sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ALL = [["python", "test_flow.py"], ["python", "test_measure.py"], ["python", "test_lead.py"], ["python", "test_phone.py"], ["python", "test_desk.py"], ["python", "test_relay.py"], ["python", "test_security.py"], ["python", "crew_check.py"], ["python", "test_skills.py"],
       ["node", "test_flowpages.mjs"], ["node", "test_flowpages.mjs", "8799", "--count"], ["node", "test_phone_page.mjs"], ["node", "test_away_page.mjs"], ["node", "test_settings_page.mjs"], *(["node", os.path.basename(f)] for f in sorted(glob.glob(os.path.join(HERE, "test_place_*.mjs"))))]
def real():
    """every file of the owner's that no check may touch: name -> (size, time)"""
    out = {}
    for d in ("projects", "skills", "logs", "trash", "cache"):
        for p, dirs, files in os.walk(os.path.join(APP, d)):
            out[os.path.relpath(p, APP)] = "folder"
            for f in files:
                try: s = os.stat(os.path.join(p, f)); out[os.path.relpath(os.path.join(p, f), APP)] = (s.st_size, s.st_mtime_ns)
                except OSError: pass
    return out
want = sys.argv[1:]; env = {k: v for k, v in os.environ.items() if k not in ("APP_NOTE", "PROJECTS_HOME", "SKILLS_HOME", "LOGS_HOME")}; env["PYTHONIOENCODING"] = "utf-8"; before, bad = real(), 0
for c in ALL:
    name = " ".join(c[1:])
    if want and not any(w in name for w in want): continue
    t0 = time.time(); log = os.path.join(OUT, re.sub(r"[^\w.-]+", "_", name) + ".txt")
    with open(log, "w", encoding="utf-8") as f:
        try: code = subprocess.run([sys.executable if c[0] == "python" else c[0], os.path.join(HERE, c[1]), *c[2:]], cwd=APP, env=env, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, timeout=1500).returncode
        except subprocess.TimeoutExpired: code = "too long"
    L = [l.strip() for l in open(log, encoding="utf-8", errors="replace") if l.strip()]; last = next((l for l in reversed(L) if re.search(r"\d+ (checks )?(passed|ok)|Everything fits", l)), L[-1] if L else "it said nothing"); bad += code != 0
    print(f"{'ok  ' if code == 0 else 'FAIL'}  {name:42} {last[:90]}   ({time.time() - t0:.0f} s)", flush=True)
    if code: [print("        ", l[:300], flush=True) for l in L if l.startswith("FAIL")][:12]
after = real(); moved = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k)); print(f"{'ok  ' if not moved else 'FAIL'}  the real projects, skills, logs, trash and cache: {'nothing changed' if not moved else str(len(moved)) + ' changed (by a check, or by the app if it is open): ' + ', '.join(moved[:8])}   ({len(before)} looked at)")
sys.exit(1 if bad or moved else 0)
