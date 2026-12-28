# Every free check of the app, one after the other (no model, nothing paid, nothing that is heard). One line for each: how many cases passed, failed and were
# skipped, with the reason of each skip under it; then: did any of them touch the real folders? The last line is "ALL GREEN" only when nothing failed,
# nothing was skipped without a reason, and no check is missing. A check that did not start, or gave no count, is a failure.
# usage: python tools/check_all.py [a part of a name ...]      without a name all of them, about half an hour. The whole words of each lie in <temp>\app checks\
#        python tools/check_all.py --list                      only what would run, and in what order
import os, re, sys, time, glob, shutil, tempfile, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); OUT = os.environ.get("CHECKS_OUT") or os.path.join(tempfile.gettempdir(), "app checks")
EXAMPLE = os.path.join(APP, "example", "i_solved_it"); PROJECT = os.path.join(EXAMPLE, "project.json"); LONGEST = 1500
example = lambda: "" if os.path.isfile(PROJECT) else "its example project (example\\i_solved_it) is not on this PC"
def material():
    """why the walk with the real tools cannot run here, or nothing: asked of the code that knows it"""
    if example(): return example()
    a = subprocess.run([sys.executable, "-c", "import sys; sys.path[:0] = sys.argv[1:]; import project_standin as P; print('WHY', P.ready())", os.path.join(APP, "engine"), HERE], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120); L = [l[4:].strip() for l in a.stdout.splitlines() if l.startswith("WHY")]
    return L[0] if L else ""                                                   # it could not be asked: the check itself will say what is wrong
# (file, what follows it, why it cannot run on this PC or None). Quick ones first, then the pages; what makes a video stands last. They run strictly one after
# the other, and a second check_all is refused, so two of them never make a video at the same time.
LIST = [("crew_check.py", [], None), ("test_check_all.py", [], None), ("test_tools.py", [], None), ("test_measure.py", [], None), ("test_pack.py", [], None), ("test_script_check.py", [], None), ("test_stickers.py", [], None), ("test_animkit.py", [], None), ("test_sound.py", [], None), ("test_check.py", [], example), ("test_changes.py", [PROJECT, "<empty>"], example), ("test_engine.py", [PROJECT, "<empty>"], example),
        ("test_money.py", [], None), ("test_lead.py", [], None), ("test_desk.py", [], None), ("test_relay.py", [], None), ("test_security.py", [], None), ("test_skills.py", [], None), ("test_flow.py", [], None), ("test_runs.py", [], None),
        ("test_flowpages.mjs", [], None), ("test_flowpages.mjs", ["8799", "--count"], None), ("test_settings_page.mjs", [], None), ("*", [], None),
        ("test_flowpages.mjs", ["8798", "--engine"], material), ("test_phone.py", [], None), ("test_phone_page.mjs", [], None), ("test_away_page.mjs", [], None)]
# not run, and why: they lie in tools\ with the name of a check, but cannot say "right" or "wrong"
NOT = {"test_cutouts.py": "it measures and judges nothing, and needs the owner's private recordings", "test_preview.mjs": "it measures how smoothly his open app plays and judges nothing"}
def order():
    """-> [(file, what follows, needs)]: the list, and in the place of the star every other check that lies in tools\\"""
    there = sorted(os.path.basename(f) for e in ("py", "mjs") for f in glob.glob(os.path.join(HERE, f"test_*.{e}"))); known = {f for f, _, _ in LIST} | set(NOT); new = [(f, [], None) for f in there if f not in known]
    return [y for x in LIST for y in (new if x[0] == "*" else [x])]
def read(text, code):
    """what a check printed, and how it ended -> (passed, failed, [(what was skipped, why)], what is wrong with the check itself)"""
    L = [l.strip() for l in text.splitlines() if l.strip()]; skips = []
    for l in L:
        m = re.match(r"(?:skip|skipped|not run)\b[\s:]*(.*)|note:\s*(.*\bskipped\b.*)", l, re.I)
        if m:
            s = (m[1] or m[2] or "").strip(); what, _, why = s.partition(": ")
            if not why: why = (re.search(r"\((.{5,})\)$|:\s*(\S.*)$", s) or [""])[0].strip(" :()") or (s if re.search(r"\b(no|not|needs|without|missing)\b", s) else "")
            skips.append((s, why.strip()))
    n = next((m for l in reversed(L) if (m := re.search(r"(\d+) (?:checks )?(?:passed|ok)\b\D{0,12}(\d+) (?:failed|wrong)\b", l))), None)
    if n: good, bad = int(n[1]), int(n[2])
    elif (m := re.search(r"^Checked (\d+) flows and (\d+) agents", text, re.M)): good = int(m[1]) + int(m[2]); w = re.search(r"^(\d+) things are wrong", text, re.M); bad = int(w[1]) if w else 0      # crew_check
    else: good, bad = sum(bool(re.match(r"ok\b", l)) for l in L), sum(bool(re.match(r"(FAIL|FAILED|NOT CAUGHT|WRONG)\b", l)) for l in L)      # the older ones give no sum: their lines are counted
    wrong = "" if good + bad else "it gave no count of its cases"
    if code == "too long": wrong = f"it was not done after {LONGEST} seconds and was ended"
    elif code and not bad: wrong = f"it broke off (it ended with {code}): " + (L[-1][:160] if L else "it said nothing")
    elif not code and re.search(r"^\s*Traceback \(most recent call last\)", text, re.M) and not n: wrong = wrong or "it broke off in the middle"
    return good, bad, skips, wrong
def end(p):
    """a check that takes too long: it and the programs it started, nothing else"""
    subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True) if os.name == "nt" else p.kill(); p.wait()
def one(f, more, log, env):
    """-> (what it printed, how it ended or why it did not start)"""
    box = None; prog = sys.executable if f.endswith(".py") else shutil.which("node")
    if not prog: return "", "node is not installed here"
    if "<empty>" in more: box = tempfile.mkdtemp(prefix="check_"); more = [box if x == "<empty>" else x for x in more]
    try:
        with open(log, "w", encoding="utf-8") as h:
            try: p = subprocess.Popen([prog, os.path.join(HERE, f), *more], cwd=APP, env=env, stdin=subprocess.DEVNULL, stdout=h, stderr=subprocess.STDOUT)
            except OSError as e: return "", f"{e}"
            try: code = p.wait(LONGEST)
            except subprocess.TimeoutExpired: end(p); code = "too long"
            except BaseException: end(p); raise
        return open(log, encoding="utf-8", errors="replace").read(), code
    finally: box and shutil.rmtree(box, ignore_errors=True)
sys.path.insert(0, os.path.join(APP, "engine")); 
try: import places; WORKSPACE = places.proposed() or places.space()
except ImportError: WORKSPACE = "workspace"                                    # its own check runs it without an app
def real():
    """what no check may touch: the app itself (it writes nothing into its own folder), and his workspace -> name -> (size, time)"""
    out = {}
    for d in ("engine", "preview", "crew", "format", "resources", "projects", "skills", "logs", "trash", "cache", WORKSPACE):
        for p, dirs, files in os.walk(os.path.join(APP, d)):
            out[os.path.relpath(p, APP)] = "folder"
            if os.path.basename(p) == "heavy.lock.line": continue
            for f in files:
                if f.startswith("heavy.lock"): continue                        # the PC's one lock for heavy work: every program here takes its turn at it
                try: s = os.stat(os.path.join(p, f)); out[os.path.relpath(os.path.join(p, f), APP)] = (s.st_size, s.st_mtime_ns)
                except OSError: pass
    return out
def alone():
    """only one check_all at a time on this PC: the lock goes by itself with the program, however it ends"""
    h = open(os.path.join(OUT, "running.lock"), "a+")
    try:
        if os.name == "nt": import msvcrt; h.seek(0); msvcrt.locking(h.fileno(), msvcrt.LK_NBLCK, 1)
        else: import fcntl; fcntl.flock(h, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: h.close(); return None
    return h
def main(want):
    os.makedirs(OUT, exist_ok=True); A = order(); names = [" ".join([f, *("example" if x == PROJECT else x for x in m)]) for f, m, _ in A]
    if want == ["--list"]: [print(n) for n in names]; [print(f"not run: {f}: {w}") for f, w in NOT.items() if os.path.isfile(os.path.join(HERE, f))]; return 0
    lost = [w for w in want if not any(w in n for n in names)]
    if lost: print(f"FAIL  no check is called {', '.join(lost)}. There are:"); [print("      ", n) for n in names]; return 1
    lock = alone()
    if not lock: print("FAIL  the checks already run in another window: two at once would make videos at the same time. Nothing was run."); return 1
    env = {k: v for k, v in os.environ.items() if k not in ("APP_NOTE", "WORKSPACE", "LOGS_HOME", "CHECKS_OUT")}; env["PYTHONIOENCODING"] = "utf-8"
    before, ran, P, F, S, broke, missing, silent = real(), 0, 0, 0, 0, [], [], []
    for (f, more, needs), name in zip(A, names):
        if want and not any(w in name for w in want): continue
        if not os.path.isfile(os.path.join(HERE, f)): missing.append(name); print(f"FAIL  {name:42} MISSING: the file is not in tools\\", flush=True); continue
        why = needs() if needs else ""
        if why: S += 1; print(f"skip  {name:42} not run\n         skipped: the whole check: {why}", flush=True); continue
        t0 = time.time(); log = os.path.join(OUT, re.sub(r"[^\w.-]+", "_", name) + ".txt"); text, code = one(f, more, log, env)
        good, bad, skips, wrong = (0, 0, [], f"it did not start: {code}") if isinstance(code, str) and code != "too long" else read(text, code)
        ran += 1; P += good; F += bad; S += len(skips); wrong and broke.append(name); silent += [name for _, y in skips if not y]
        print(f"{'FAIL' if bad or wrong else 'ok  '}  {name:42} {good} passed, {bad} failed, {len(skips)} skipped   ({time.time() - t0:.0f} s)", flush=True)
        if wrong: print("         " + wrong, flush=True)
        for s, y in skips: print("         skipped: " + (s[:260] if y else f"{s[:200]} - NO REASON GIVEN"), flush=True)
        [print("         " + l[:300], flush=True) for l in [l.strip() for l in text.splitlines() if re.match(r"\s*(FAIL|NOT CAUGHT)", l)][:12]]
    if not want:
        for f, w in NOT.items():
            if os.path.isfile(os.path.join(HERE, f)): S += 1; print(f"skip  {f:42} not run\n         skipped: the whole check: {w}")
    after = real(); moved = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k)); print(f"{'ok  ' if not moved else 'FAIL'}  the app's own folder and his workspace: {'nothing changed' if not moved else str(len(moved)) + ' changed (by a check, or by the app if it is open): ' + ', '.join(moved[:8])}   ({len(before)} looked at)")
    lock.close(); red = [x for x in (f"{F} cases failed" if F else "", f"did not run to their end: {', '.join(broke)}" if broke else "", f"missing: {', '.join(missing)}" if missing else "", f"skipped without a reason in: {', '.join(dict.fromkeys(silent))}" if silent else "", "the app's own folder changed" if moved else "") if x]
    sums = f"{ran} checks ran, {P} cases passed, {F} failed, {S} skipped" + (" (each with its reason above)" if S and not silent else "")
    print(f"NOT GREEN: {'; '.join(red)}. {sums}" if red else f"ALL GREEN: {sums}" if not want else f"Green, but only what was asked for: {sums}"); return 1 if red else 0
if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8", errors="replace"); sys.exit(main(sys.argv[1:]))
