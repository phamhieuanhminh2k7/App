# Free check of tools/check_all.py itself: a copy of it runs over made-up checks in a folder of its own (none of the real ones is started).
#   python tools/test_check_all.py
import os, sys, shutil, tempfile, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp(prefix="test_check_all_"); W = os.path.join(T, "tools"); os.makedirs(W); shutil.copyfile(os.path.join(HERE, "check_all.py"), os.path.join(W, "check_all.py"))
sys.path.insert(0, W); sys.dont_write_bytecode = True; import check_all as CA
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name)
    else: bad += 1; print("wrong", name, ascii(more)[:1500])
def put(f, words="3 passed, 0 failed", code=0):
    """a made-up check: it prints these words and ends with this code"""
    open(os.path.join(W, f), "w", encoding="utf-8").write(f"print({words!r}); import sys; sys.exit({code})" if f.endswith(".py") else f"console.log({words!r}); process.exit({code});")
def go(*a): x = subprocess.run([sys.executable, os.path.join(W, "check_all.py"), *a], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "CHECKS_OUT": os.path.join(T, "out"), "PYTHONIOENCODING": "utf-8"}, timeout=300); L = x.stdout.splitlines(); return x.returncode, L[-1] if L else x.stderr, x.stdout
try:
    F = sorted({f for f, _, _ in CA.LIST if f != "*"}); [put(f) for f in F]; put("crew_check.py", "Checked 4 flows and 9 agents\nEverything fits.")
    c, l, o = go(); t("all pass, what cannot run here says why: ALL GREEN, with the skips counted", c == 0 and l.startswith("ALL GREEN: ") and "4 skipped (each with its reason above)" in l and o.count("example project (example") == 4, o)
    t("  ... each line says passed, failed and skipped", sum("3 passed, 0 failed, 0 skipped" in x for x in o.splitlines()) == len(CA.LIST) - 5 and "13 passed, 0 failed" in o, o)
    put("test_lead.py", "ok   a\nskip  the app and the real tools: no example here\nNOT RUN  the sending: the package is not installed\n7 passed, 0 failed"); c, l, o = go("test_lead"); t("skips inside a check are counted, each with its reason in one line", c == 0 and "7 passed, 0 failed, 2 skipped" in o and "skipped: the app and the real tools: no example here" in o and "skipped: the sending: the package is not installed" in o, o); t("  ... a part of the checks is never ALL GREEN", "ALL GREEN" not in o and l.startswith("Green, but only"), l)
    put("test_lead.py", "skip\n7 passed, 0 failed"); c, l, o = go("test_lead"); t("a skip without a reason is not green", c == 1 and "NO REASON GIVEN" in o and l.startswith("NOT GREEN: skipped without a reason in: test_lead.py"), o)
    put("test_lead.py", "7 passed, 2 failed", 1); c, l, o = go("test_lead"); t("cases that failed", c == 1 and "7 passed, 2 failed" in o and l.startswith("NOT GREEN: 2 cases failed"), o)
    put("test_lead.py", "7 passed, 2 failed", 0); t("  ... also when the check ends as if all were well", go("test_lead")[0] == 1)
    put("test_lead.py", "hello", 0); c, l, o = go("test_lead"); t("no count is a failure", c == 1 and "it gave no count of its cases" in o and "did not run to their end: test_lead.py" in l, o)
    put("test_lead.py", "7 passed, 0 failed", 3); c, l, o = go("test_lead"); t("it broke off after its count", c == 1 and "it broke off (it ended with 3)" in o, o)
    open(os.path.join(W, "test_lead.py"), "w").write("import nothing_of_that_name"); c, l, o = go("test_lead"); t("a check that cannot start", c == 1 and "ModuleNotFoundError" in o and l.startswith("NOT GREEN"), o); put("test_lead.py")
    os.remove(os.path.join(W, "test_sound.py")); c, l, o = go(); t("a check that is gone is missing, not passed over", c == 1 and "MISSING" in o and "missing: test_sound.py" in l, o); put("test_sound.py")
    put("test_brand_new.py", "1 passed, 1 failed", 1); c, l, o = go(); t("a new check nobody put into the list runs by itself", c == 1 and "test_brand_new.py" in o and "1 cases failed" in l, o); os.remove(os.path.join(W, "test_brand_new.py"))
    c, l, o = go("asistant"); t("a mistyped name: nothing ran, and that is a failure", c == 1 and "no check is called asistant" in o, o)
    os.environ["CHECKS_OUT"] = os.path.join(T, "out"); CA.OUT = os.path.join(T, "out"); h = CA.alone(); c, l, o = go("test_lead"); h.close(); t("a second one at the same time is refused, so two never make a video at once", c == 1 and "already run in another window" in o, o); t("  ... and may run after it", go("test_lead")[0] == 0)
    os.makedirs(os.path.join(T, "projects")); open(os.path.join(W, "test_lead.py"), "w").write("open('projects/left.json', 'w').write('x'); print('1 passed, 0 failed')"); c, l, o = go("test_lead"); t("a file left in the real projects", c == 1 and "the app's own folder changed" in l and "left.json" in o, o)
    CA.LONGEST = 1; open(os.path.join(W, "slow.py"), "w").write("import time; print('5 passed, 0 failed', flush=True); time.sleep(60)"); x, code = CA.one("slow.py", [], os.path.join(T, "slow.txt"), dict(os.environ)); t("one that never ends is ended, and that is a failure", code == "too long" and "was ended" in CA.read(x, code)[3], (x, code))
    CA.HERE = HERE; N = [f for f, _, _ in CA.order()]; E = [f for f in os.listdir(HERE) if f.startswith("test_") and f.endswith((".py", ".mjs"))]; t("every check that lies in tools has its place or a reason", all(f in N or f in CA.NOT for f in E), [f for f in E if f not in N and f not in CA.NOT]); t("  ... what makes a video stands last", N[-3:] == ["test_phone.py", "test_phone_page.mjs", "test_away_page.mjs"], N[-4:])
finally: shutil.rmtree(T, ignore_errors=True)
print(f"{ok} passed, {bad} failed"); sys.exit(1 if bad else 0)
