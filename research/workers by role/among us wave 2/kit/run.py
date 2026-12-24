# from the app's folder: python "research/workers by role/among us wave 2/kit/run.py" kit 1 2 | make 2.1 4.1 ... | fix 2.1 ...
# run names: <way>.<n>; way 3 takes way 2's files of the same n and adds the look. Models only through tools/role_run.py.
import os, sys, json, re, copy, subprocess, shutil, time
from concurrent.futures import ThreadPoolExecutor
sys.path[:0] = ["tools", "research/workers by role/among us wave 2/kit"]
from role_run import call
import world, script as SC
from formats import HEAD, FILES, SCRIPT
sys.stdout.reconfigure(encoding="utf-8")
BASE = "research/workers by role/among us wave 2"; KIT = BASE + "/kit"; RUNS = BASE + "/runs"
read = lambda f: open(f, encoding="utf-8-sig").read()
def write(f, t):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "w", encoding="utf-8", newline="\n") as h: h.write(t)
ORDER = read(KIT + "/ORDER.md"); LOOK = read(KIT + "/LOOK.txt")
NAMES = ["map", "cast", "story", "moves", "camera", "words"]
NOTES = {"a": "the kill should happen in another room", "b": "make the impostor's colour green instead of red", "c": "slower before the vote"}

def ask(run, role, model, prompt, system=None):
    r = call(run, role, model, prompt, None, system=system or HEAD + "\n\n" + ORDER, timeout=600)
    write(f"{run}/io/{int(time.time()*1000)}-{role.replace(':','_')}.txt", "### PROMPT\n" + prompt + "\n### ANSWER\n" + r["text"] + ("\n" + r["error"] if not r["ok"] else ""))
    return r["text"]
def unfence(t):
    m = re.search(r"```[a-zA-Z]*\n(.*?)```", t, re.S); return (m.group(1) if m else t).strip()
def jload(t):
    t = unfence(t)
    for a in range(len(t)):
        if t[a] == "{":
            try: return json.JSONDecoder().raw_decode(t[a:])[0]
            except ValueError: return None
def parts(text):
    p = re.split(r"(?m)^[#* ]*=== *FILE +([\w.]+).*$", text)
    return {p[i]: unfence(p[i + 1]) for i in range(1, len(p) - 1, 2)}
def jsons(text):
    got = {}
    for n, body in parts(text).items():
        k = n.split(".")[0]
        if k in NAMES or k == "script": 
            v = jload(body)
            if v is not None: got[k] = v
    return got
D = lambda plan, names: "\n".join(f"=== FILE {n}.json (given, do not repeat)\n{json.dumps(plan.get(n), separators=(',', ':'))}" for n in names if plan.get(n))

# ---------- the kit
def test_look(path):
    r = subprocess.run(["node", KIT + "/testlook.js", path], capture_output=True, text=True, encoding="utf-8", timeout=120)
    return (r.stdout or r.stderr).strip()
def checked_look(run, role, model, path, fixer_system):
    err = test_look(path)
    if err:
        t = ask(run, "repair:" + role, model, f"{LOOK}\n\nYour look.js below fails this test:\n{err}\n\n```js\n{read(path)}\n```\nAnswer with the whole corrected look.js only.", fixer_system)
        if t:
            shutil.copy(path, path + ".first"); write(path, unfence(t))
            if test_look(path) and not test_look(path + ".first"): shutil.copy(path + ".first", path)
    return err, test_look(path)
def kit(n):
    run = f"{RUNS}/kit{n}"; system = "You are a fine illustrator who writes canvas drawing code. Answer with only the code."
    t = ask(run, "kit", "sonnet", LOOK, system); write(f"{run}/look.js", unfence(t))
    err, left = checked_look(run, "kit", "sonnet", f"{run}/look.js", system)
    print("kit", n, "first fault:", err[:300] or "none", "| left:", left[:300] or "none")

# ---------- checking and repairing
def check(plan, tidy=False):
    try: data, F, forced = world.compile(plan, tidy)
    except Exception as e: data, F, forced = None, [("story", f"code could not read the files: {e!r}")], []
    return data, F, forced
def role_prompt(role, plan, extra=""):
    reads = {"map": [], "cast": [], "story": ["map", "cast"], "moves": ["map", "cast", "story"], "camera": ["map", "cast", "story", "moves"], "words": ["cast", "story"]}[role]
    job = {"map": "the PLACE (rooms and corridors)", "cast": "WHO the crew are", "story": "WHAT HAPPENS and when", "moves": "WHERE EVERYBODY GOES", "camera": "the CAMERA", "words": "the WORDS on screen"}[role]
    return f"You hold one thing for the whole video: {job}.\n{D(plan, reads)}\n\nWrite this file:\n{FILES[role]}{extra}"
def one_role(run, role, plan, tag, extra=""):
    v = jload(ask(run, tag, "haiku", role_prompt(role, plan, extra)))
    if v is not None: plan[role] = v
def repair_roles(run, plan, rounds=2):
    for k in range(rounds):
        _, F, _ = check(plan)
        if not F: break
        # one owner a round, the earliest in the chain: what hangs on it is looked at afterwards
        by = {o: [t for q, t in F if q == o] for o in NAMES if any(q == o for q, _ in F)}
        upstream = [o for o in ("map", "cast", "story") if o in by]; todo = upstream[:1] or list(by)
        def do(o):
            trial = dict(plan)
            one_role(run, o, trial, f"repair:{o}", f"\n\nYour file now:\n{json.dumps(plan.get(o))}\n\nCode found these faults:\n- " + "\n- ".join(by[o]) + "\nChange only what these need. Answer with the whole file.")
            return o, trial.get(o)
        with ThreadPoolExecutor(3) as pool:
            for o, v in pool.map(do, todo):
                trial = dict(plan, **{o: v})
                if len([1 for q, _ in check(trial)[1] if q == o]) < len(by[o]): plan[o] = v
    return plan

ALLFILES = "Write these six files, each after a line `=== FILE <name>.json`, and no other text:\n" + "\n\n".join(FILES[n] for n in NAMES)
def repair_one(run, model, plan, rounds=2, system=None):
    for k in range(rounds):
        _, F, _ = check(plan)
        if not F: break
        t = ask(run, "repair", model, f"{ALLFILES}\n\nThe files now:\n{D(plan, NAMES)}\n\nCode found these faults:\n- " + "\n- ".join(f"{o}: {t}" for o, t in F) +
                "\nChange only what these need. Answer with ONLY the files that change, each whole, after its `=== FILE` line.", system)
        trial = dict(plan, **jsons(t))
        if len(check(trial)[1]) < len(F): plan.update(trial)
    return plan
def script_prompt(): return SCRIPT + "\n\n" + FILES["map"] + "\n\n" + FILES["cast"]
def run_script(sc):
    try: return SC.expand(sc), ""
    except Exception as e: return None, f"the script is not complete or not in the asked form: {e!r}"
def repair_script(run, sc, rounds=2, wanted=None):
    def faults(sc):
        plan, err = run_script(sc)
        if not plan: return [err]
        if wanted: plan["cast"]["_wanted"] = wanted
        return [t for _, t in check(plan)[1] if not t.startswith("code could not")] or []
    for k in range(rounds):
        F = faults(sc)
        if not F: break
        v = jload(ask(run, "repair:script", "haiku", f"{script_prompt()}\n\nYour script now:\n{json.dumps(sc)}\n\nCode worked out the times from it and found:\n- " + "\n- ".join(F) + "\nChange only what these need. Answer with the whole script.json."))
        if v and len(faults(v)) < len(F): sc = v
    return sc

def best(plan):
    """code tidies the walking only when that leaves fewer faults than the workers' own moves"""
    a, b = check(plan), check(plan, tidy=True)
    return a if len(a[1]) <= len(b[1]) else b
def finish(name, plan, folder, first, extra):
    _, before, _ = check(plan)
    data, after, forced = best(plan)
    for n in NAMES: write(f"{folder}/{n}.json", json.dumps(plan.get(n), indent=1))
    if data:
        data["map"].pop("byname", None) if False else None
        write(f"{folder}/data.json", json.dumps(data))
    res = dict(run=name, faults_first=first, faults_after_models=before, faults_left=after, forced=forced, **extra)
    write(f"{folder}/result.json", json.dumps(res, indent=1))
    print(name, "faults first", len(first), "after models", len(before), "after code", len(after), "forced", len(forced))
    for o, t in after[:6]: print("    left:", o, t)

def make(name):
    way, n = name.split("."); folder = f"{RUNS}/{name}"; run = folder + "/make"; plan = {}
    if way == "1":
        system = "You make the whole animation yourself: data files and the drawing code. Answer only in the asked file form.\n\n" + HEAD + "\n\n" + ORDER
        t = ask(run, "alone", "sonnet", ALLFILES.replace("six files", "seven files (look.js first)") + "\n\n" + LOOK, system)
        p = parts(t); write(f"{folder}/look.js", p.get("look.js", "")); plan = jsons(t)
        err, left = checked_look(run, "look", "sonnet", f"{folder}/look.js", "Answer with only the code.")
        first = check(plan)[1]; repair_one(run, "sonnet", plan, system=system); extra = {"look_fault": err, "look_left": left}
    else:
        shutil.copy(f"{RUNS}/kit{n}/look.js", folder + "/look.js") if os.path.isdir(folder) else (os.makedirs(folder), shutil.copy(f"{RUNS}/kit{n}/look.js", folder + "/look.js"))
        extra = {}
    if way == "2":
        with ThreadPoolExecutor(2) as pool: list(pool.map(lambda r: one_role(run, r, plan, r), ["map", "cast"]))
        one_role(run, "story", plan, "story"); one_role(run, "moves", plan, "moves")
        with ThreadPoolExecutor(2) as pool: list(pool.map(lambda r: one_role(run, r, plan, r), ["camera", "words"]))
        first = check(plan)[1]; repair_roles(run, plan, 3)
    if way == "3":
        src = f"{RUNS}/2.{n}"
        for k in NAMES: plan[k] = json.loads(read(f"{src}/{k}.json"))
        data, F, _ = check(plan, tidy=True); first = json.loads(read(src + "/result.json"))["faults_first"]
        t = ask(run, "manager:look", "sonnet", "Six cheap workers each wrote one file; code joined them. This is the joined video as text (seconds, events, camera, words). "
                "You see no picture. Ask for up to three changes a viewer would notice as wrong or unclear, or none. None may break a rule of the order.\n"
                f"Roles: map, cast, story, moves, camera, words.\n\n{world.summary(plan, data)}\n\nFaults code still sees: {[t for _, t in F] or 'none'}\n\nAnswer only JSON: {{\"changes\":[{{\"role\":\"words\",\"change\":\"...\"}}]}}")
        ch = (jload(t) or {}).get("changes", [])[:3]; extra = {"look_changes": ch}; kept = []
        for o in dict.fromkeys(c.get("role") for c in ch if c.get("role") in NAMES):
            trial = dict(plan)
            one_role(run, o, trial, f"look:{o}", f"\n\nYour file now:\n{json.dumps(plan.get(o))}\n\nThe manager asks:\n- " + "\n- ".join(c["change"] for c in ch if c.get("role") == o) + "\nChange only what this needs. Answer with the whole file.")
            if len(check(trial)[1]) <= len(check(plan)[1]) or len(check(trial, True)[1]) <= len(check(plan, True)[1]): plan[o] = trial[o]; kept.append(o)
        repair_roles(run, plan, 1); extra["look_kept"] = kept
    if way == "4":
        t = ask(run, "alone", "haiku", ALLFILES); plan = jsons(t)
        first = check(plan)[1]; repair_one(run, "haiku", plan, 3)
    if way == "5":
        sc = jload(ask(run, "script", "haiku", script_prompt())) or {}
        p, err = run_script(sc); first = [("script", err)] if err else check(p)[1]
        sc = repair_script(run, sc, 3); write(f"{folder}/script.json", json.dumps(sc, indent=1)); plan, err = run_script(sc)
        if not plan: print(name, "FAILED", err); return
    finish(name, plan, folder, first, extra)

# ---------- fixes
def wish(k, old, new):
    o, s = old["story"], new["story"]
    if k == "a": return s["kill1"]["room"] != o["kill1"]["room"]
    if k == "b": c = new["cast"]; return {p["name"]: p["colour"] for p in c["crew"]}.get(c["impostor"]) == "green"
    if k == "c":
        gap = lambda s: min(v["t"] for v in s["votes"]) - s["found"]["t"]
        return gap(s) >= gap(o) + 1.5 and s["eject"]["t"] >= o["eject"]["t"] + 1.5
def mentions(k, old, new):
    """what code can name as depending on the change, besides the checks"""
    out = {}
    if k == "a":
        room = old["story"]["kill1"]["room"]
        if any(room.lower() in w.get("text", "").lower() for w in new["words"]["words"]): out["words"] = f"a line still names {room}, but the kill moved to {new['story']['kill1']['room']}"
        k1 = new["story"]["kill1"]["t"]
        if any(x.get("look") == room and k1 - 3 < x["t"] < k1 + 2 for x in new["camera"]["shots"]): out["camera"] = f"a shot still looks at {room} at the kill"
    if k == "b":
        if any(re.search(r"\bred\b", w.get("text", "").lower()) for w in new["words"]["words"]): out["words"] = "a line still says red; the impostor is green now"
    return out

def fix(name, k):
    way, n = name.split("."); folder = f"{RUNS}/{name}"; run = f"{folder}/fix_{k}"; shutil.rmtree(run, ignore_errors=True)
    old = {x: json.loads(read(f"{folder}/{x}.json")) for x in NAMES}; plan = copy.deepcopy(old); note = NOTES[k]
    wanted = "green" if k == "b" else None
    if wanted: plan["cast"]["_wanted"] = wanted
    said = f"The owner watched the video and says: \"{note}\"." + (" (From now on the impostor is GREEN, not red; whoever was green takes another colour.)" if wanted else "")
    looked, routed = [], None; t0 = time.time()
    if way in "23":
        routed = (jload(ask(run, "router", "haiku", f"{said}\nThe video is made by these roles, each holding one file: map (the rooms), cast (names, colours, who is the impostor), story (what happens at which second, in which room, the votes), "
                            "moves (who walks where), camera (what is looked at), words (the lines on screen). Which ONE role must change its file first? Answer only JSON {\"role\":\"...\"}")) or {}).get("role")
        if routed not in NAMES: routed = {"a": "story", "b": "cast", "c": "story"}[k]; 
        keep = "\nEverything the note does not touch stays letter for letter. Answer with the whole file."
        one_role(run, routed, plan, f"fix:{routed}", f"\n\nYour file now:\n{json.dumps(plan.get(routed))}\n\n{said}{keep}"); looked.append(routed)
        if wanted: plan["cast"]["_wanted"] = wanted
        for r in range(3):
            _, F, _ = check(plan); m = mentions(k, old, plan)
            by = {o: [t for q, t in F if q == o] + ([m[o]] if o in m else []) for o in NAMES if o in m or any(q == o for q, _ in F)}
            if not by: break
            upstream = [o for o in ("map", "cast", "story") if o in by]; todo = upstream[:1] or list(by)
            for o in todo:
                trial = dict(plan)
                one_role(run, o, trial, f"look_again:{o}", f"\n\nYour file now:\n{json.dumps(plan.get(o))}\n\n{said}\nAnother file was changed for this. Code now finds in yours:\n- " + "\n- ".join(by[o]) + "\nChange only what these need. Answer with the whole file.")
                looked.append(o)
                if len(check(trial)[1]) <= len(check(plan)[1]): plan[o] = trial[o]
    elif way in "14":
        model = "sonnet" if way == "1" else "haiku"; system = None
        t = ask(run, "fix", model, f"{ALLFILES}\n\nThe files now:\n{D(plan, NAMES)}\n\n{said}\nChange only what this needs. Answer with ONLY the files that change, each whole, after its `=== FILE` line.", system)
        got = jsons(t); looked = list(got); plan.update(got)
        if wanted: plan["cast"]["_wanted"] = wanted
        repair_one(run, model, plan, 2)
    else:
        sc = json.loads(read(f"{folder}/script.json"))
        v = jload(ask(run, "fix:script", "haiku", f"{script_prompt()}\n\nYour script now:\n{json.dumps(sc)}\n\n{said}\nChange only what this needs (\"slower\" is done with \"extra\" seconds on the beats before). Answer with the whole script.json."))
        if v and run_script(v)[0]: sc = v
        sc = repair_script(run, sc, 2, wanted); write(f"{run}/script.json", json.dumps(sc, indent=1)); plan, err = run_script(sc); looked = ["script"]
        if wanted: plan["cast"]["_wanted"] = wanted
    data, F, forced = best(plan)
    try: ok = bool(wish(k, old, plan))
    except Exception: ok = False
    changed = [x for x in NAMES if json.dumps(plan.get(x), sort_keys=True).replace('"_wanted": "green", ', '') != json.dumps(old.get(x), sort_keys=True)]
    for x in NAMES: write(f"{run}/{x}.json", json.dumps(plan.get(x), indent=1))
    if data: write(f"{run}/data.json", json.dumps(data))
    res = {"run": name, "fix": k, "wish_met": ok, "faults_left": F, "forced": forced, "routed": routed, "looked": looked, "changed": changed, "silent": mentions(k, old, plan), "clock": round(time.time() - t0, 1)}
    write(f"{run}/result.json", json.dumps(res, indent=1))
    print(name, k, "wish", ok, "faults", len(F), "looked", looked, "changed", changed, "s", res["clock"])

if __name__ == "__main__":
    cmd, names = sys.argv[1], sys.argv[2:]
    if cmd == "kit":
        with ThreadPoolExecutor(2) as pool: list(pool.map(kit, names))
    elif cmd == "make":
        with ThreadPoolExecutor(4) as pool: list(pool.map(make, names))
    elif cmd == "fix":
        def all3(n):
            for k in "abc":
                try: fix(n, k)
                except Exception as e: import traceback; print(n, k, "CRASH", traceback.format_exc()[-800:])
        with ThreadPoolExecutor(4) as pool: list(pool.map(all3, names))
