# the runs of the map story, from the app's folder:  python ".../run.py" make A B C1 D1 E1   |  python ".../run.py" fix A B ...
# run names: first letter = set (A sonnet alone, B haiku alone, C D E role sets); ending h = the manager is Haiku; ending n = no manager look at the end
import sys, os, json, re, time, subprocess
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "tools"); from role_run import call, SYSTEM
BASE = "research/workers by role/map story"; C = BASE + "/common"
rd = lambda f: open(f, encoding="utf-8-sig").read()
def wr(f, s):
    os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w", encoding="utf-8", newline="\n").write(s if isinstance(s, str) else json.dumps(s, indent=1, ensure_ascii=False))
ORDER = rd(C + "/ORDER.md"); GEN = rd(C + "/card_general.txt"); CAM = rd(C + "/card_camera.txt"); LINE = rd(C + "/card_line.txt"); MARK = rd(C + "/card_marks.txt")
WORDS = " | ".join(f"{w['word']}@{w['start']}" for w in json.loads(rd(C + "/words.json"))["words"])
NOTE = "When they round the Cape of Good Hope (sentence S4), show it from much closer: the Cape should be near the middle of the picture and about 2000 km should fill its width while the narrator says 'Cape of Good Hope'."
P = {"Cape": [18.47, -34.36], "Malindi": [40.12, -3.22], "Calicut": [75.78, 11.25]}
ledger = lambda d: [json.loads(l) for l in open(f"{d}/ledger.jsonl", encoding="utf-8")]

def parse(text):
    a, b = text.find("{"), text.rfind("}")
    return json.loads(text[a:b + 1])

def ask(run, role, model, prompt, name, system=None):
    """one role call; a file that is not JSON is asked for once more -> dict or None"""
    d = f"{BASE}/{run}"; wr(f"{d}/prompts/{name}.txt", ("[system]\n" + system + "\n[message]\n" if system else "") + prompt)
    for n in range(2):
        r = call(d, role, model, prompt, f"{d}/files/{name}.txt", system=system, cache=bool(system))
        if r["ok"]:
            try: j = parse(r["text"]); wr(f"{d}/files/{name}.json", j); return j
            except Exception as e: prompt += f"\n\nYour last answer was not valid JSON ({e}). Answer with the JSON only."
    return None

def check(run, film, origins, tag):
    d = f"{BASE}/{run}"; wr(f"{d}/film {tag}.json", film); wr(f"{d}/origins.json", origins)
    r = subprocess.run(["node", C + "/check.mjs", f"{d}/film {tag}.json", f"{d}/origins.json"], capture_output=True, text=True, encoding="utf-8", timeout=300)
    try: out = json.loads(r.stdout.strip().split("\n")[-1])
    except Exception: out = {"faults": [{"kind": "checker broke", "owner": "all", "text": (r.stderr or r.stdout)[-600:]}]}
    wr(f"{d}/faults {tag}.json", out); return out

listf = lambda fs: "\n".join(f"- {f['text'][:420]}" for f in fs[:14])

# ---------------- one worker who holds everything (A, B)
def solo_prompt():
    card = rd("research/kinds by skill/map story/tool/CARD.md").split("## Commands")[0]
    return ("Make the film file for this order. You are alone and do everything.\n\n" + ORDER + "\n\nThe words and their seconds: " + WORDS + "\n\n" + card + "\n" + LINE + "\nRULES OF THE PICTURE: something new every 2 to 3 seconds; far, near, far; at most 4 names at once; names never on each other or on the subtitles; never a bare second except at 0.\n\n"
            'Answer with ONLY the JSON of the film file: {"words":"words.json","camera":[...],"things":[...]}')

def solo_join(j):
    j = j or {}; j["words"] = "words.json"
    return j, {"camera": [], "things": []}

# ---------------- roles
def sheet_prompt(roles):
    return ("You are the manager of a small team that makes one film file for a map story. You do not do the roles' work. The workers are small, cheap models: each sees the order, a short card of the fields it may use, your sheet, and only the files named for it.\n\n" + ORDER + "\n\nWords@seconds: " + WORDS +
            "\n\nThe roles:\n" + "\n".join(f"- {n}: {w}" for n, w in roles) +
            "\n\nWrite ONE short sheet of shared facts that all roles read (at most 250 words): colours, which narration words things hang on, what each role owns and must NOT draw, and the rules that keep their work in agreement (what must not cover what, what must be on screen when). Plain text only. No camera numbers and no coordinates beyond the four given stops.")

def shared(sheet): return SYSTEM + "\n\n" + ORDER + "\n\nWords@seconds: " + WORDS + "\n\nTHE MANAGER'S SHEET (all roles read it):\n" + sheet + "\n\n" + GEN

def line_from_points(pts):
    """code writes the timing: which point is which stop is worked out from the coordinates"""
    by = {}
    for n, p in P.items():
        i = min(range(len(pts)), key=lambda i: (pts[i][0] - p[0]) ** 2 + (pts[i][1] - p[1]) ** 2)
        if i > 0: by[str(i)] = n
    return {"do": "line", "name": "route", "points": pts, "curve": "smooth", "color": "red", "head": "ship", "at": "leave", "by": by}

SETS = {
 # C: few big roles by what is on screen, one after another, each reads the ones before
 "C": {"stages": [["route"], ["camera"], ["marks"]], "reads": {"camera": ["route"], "marks": ["route", "camera"]},
       "roles": {"route": ("the ship's route line and nothing else", LINE, 'Answer with ONLY JSON: {"things":[ the one line ]}'),
                 "camera": ("the camera for the whole film", CAM, 'Answer with ONLY JSON: {"camera":[...]}'),
                 "marks": ("everything else on the map: the four stops' dots and names, the straight line with its km, other names, paint", MARK, 'Answer with ONLY JSON: {"things":[...]}  (never a "line": the route is made by another role)')}},
 # D: many small roles, all side by side, only the sheet; code writes the route's timing
 "D": {"stages": [["route", "stops", "names", "distance", "camera"]], "reads": {},
       "roles": {"route": ("the way the ship takes: a list of points, nothing else", "A SHIP NEEDS A POINT AT EVERY CAPE AND CORNER OF THE COAST and every point must lie in the sea (except the four stops), a few hundred km off the coast, because the drawn curve goes smoothly through every point and bulges. The program writes the timing; you give only points.", 'Answer with ONLY JSON: {"points":[[lon,lat], ...]} from Lisbon to Calicut; the four stops must be points of the list with their exact coordinates.'),
                 "stops": ("the four stops only: a dot with its name for each, nothing else", MARK, 'Answer with ONLY JSON: {"things":[ four dots ]}'),
                 "names": ("the other names only: Africa, the Atlantic, India (labels and, if wanted, paint of India). No stops, no lines", MARK, 'Answer with ONLY JSON: {"things":[...]}'),
                 "distance": ("sentence S2 only: the straight line from Lisbon to Calicut with its km (one measure), nothing else", MARK, 'Answer with ONLY JSON: {"things":[ one measure ]}'),
                 "camera": ("the camera for the whole film", CAM, 'Answer with ONLY JSON: {"camera":[...]}')}},
 # E: by kind of knowledge: where things are / when things happen, then two who turn that into the file
 "E": {"stages": [["geographer", "timekeeper"], ["cameraman", "drawer"]], "reads": {"cameraman": ["geographer", "timekeeper"], "drawer": ["geographer", "timekeeper"]},
       "roles": {"geographer": ("WHERE: you only know the map. The sea way of the ship, where each name lies, what area must be seen for each sentence", LINE, 'Answer with ONLY JSON: {"route_points":[[lon,lat],...],"point_number_of":{"Cape":n,"Malindi":n,"Calicut":n},"names":[{"text":"","place":[lon,lat]}],"see":[{"sentence":"S1","points":[[lon,lat]],"km_across":0}, ... one for each of S1 to S6]}'),
                 "timekeeper": ("WHEN: you only know the time. For each sentence: the word on which each thing appears, when it goes, when the camera should start to move", "", 'Answer with ONLY JSON: {"beats":[{"sentence":"S1","camera_moves_on":"word-1.0","appears":[{"what":"dot Lisbon","at":"word","until":"word or null"}]}, ...]}'),
                 "cameraman": ("you turn the two files into the camera", CAM, 'Answer with ONLY JSON: {"camera":[...]}'),
                 "drawer": ("you turn the two files into everything on the map: the route line (copy the points and numbers), the dots, names, the straight line", LINE + MARK, 'Answer with ONLY JSON: {"things":[...]}')}},
}

def role_prompt(s, role, files):
    what, card, ans = SETS[s]["roles"][role]
    other = "".join(f"\nTHE FILE OF THE ROLE '{r}':\n{json.dumps(files.get(r), ensure_ascii=False, separators=(',', ':'))}\n" for r in SETS[s]["reads"].get(role, []))
    return f"YOUR ROLE: {role}. You keep ONE thing for the whole film: {what}.\n{card}\n{other}\n{ans}"

def join(s, files):
    film = {"words": "words.json", "camera": [], "things": []}; o = {"camera": [], "things": []}
    def add(key, items, role):
        for x in items or []:
            if isinstance(x, dict): film[key].append(x); o[key].append(role)
    for role in SETS[s]["roles"]:
        j = files.get(role) or {}
        if role in ("geographer", "timekeeper"): continue
        if s == "D" and role == "route":
            try: add("things", [line_from_points(j["points"])], role)
            except Exception: pass
            continue
        add("camera", j.get("camera"), role); add("things", j.get("things"), role)
    o["route"] = {"C": "route", "D": "route", "E": "drawer"}[s]; o["marks"] = {"C": "marks", "D": "stops", "E": "drawer"}[s]; o["distance"] = {"C": "marks", "D": "distance", "E": "drawer"}[s]
    return film, o

def owners(s, fault):
    cam = "cameraman" if s == "E" else "camera"
    if fault["owner"] in SETS[s]["roles"]: return [fault["owner"]]
    k = fault["kind"]
    if "camera" in k or "out of the picture" in k or "sentence" in k or re.search("CAMERA|ZOOM|GLOBE|EMPTY|NOTHING", k): return [cam]
    if "route" in k or "ship" in k: return ["drawer" if s == "E" else "route"]
    return ["drawer" if s == "E" else {"C": "marks", "D": "stops"}[s]]

def redo(run, s, role, sheet, files, faults, tag):
    p = role_prompt(s, role, files) + f"\n\nYOUR FILE NOW:\n{json.dumps(files.get(role), ensure_ascii=False, separators=(',', ':'))}\n\nA program checked the joined film and found these faults that are yours:\n{faults}\n\nGive your whole file again, corrected. Change only what these faults need."
    j = ask(run, f"{tag}-{role}", "haiku", p, f"{role} {tag}", shared(sheet))
    if j is not None: files[role] = j

def brief(film):
    """what the manager reads: one line a thing, made by code"""
    L = [f"camera @{k.get('at')}: {k.get('look') or ('follow ' + str(k.get('follow')))} wide {k.get('wide')} take {k.get('take')}" for k in film["camera"]]
    for t in film["things"]:
        what = t.get("text") or t.get("name") or t.get("who") or ""
        where = t.get("place") or ([t.get("a"), t.get("b")] if t.get("a") else "")
        if t.get("do") == "line": where = json.dumps(t.get("points"), separators=(",", ":")); what = f"by {t.get('by')}"
        L.append(f"{t.get('do')} {what} {where} @{t.get('at')}" + (f" until {t['until']}" if t.get("until") else ""))
    return "\n".join(L)

def manager_look(run, s, film, faults, name, model):
    p = ("You are the manager. Below is the order and a summary of your team's film file (there is no picture), and what the program still finds wrong. Judge it once. Do not rewrite anything.\n\n" + ORDER +
         "\n\nFILM:\n" + brief(film) + "\n\nFAULTS:\n" + (listf(faults) or "none") +
         "\n\nThe roles: " + ", ".join(f"{r} ({v[0]})" for r, v in SETS[s]["roles"].items() if r not in ("geographer", "timekeeper")) +
         '\n\nAnswer with ONLY JSON: {"ok": true} or {"ok": false, "role": "one role name", "change": "what it must change, at most 60 words"}')
    return ask(run, name, model, p, name)

def money(run, log):
    led = ledger(f"{BASE}/{run}")
    log.update(calls=len(led), dollars=round(sum(x["dollars"] for x in led), 5), manager_dollars=round(sum(x["dollars"] for x in led if "manager" in x["role"]), 5),
               max_tokens_in=max(x["in"] + x["cache_read"] + x["cache_written"] for x in led), cache_read=sum(x["cache_read"] for x in led))

def make(run):
    t0 = time.time(); d = f"{BASE}/{run}"; log = {"run": run}
    if os.path.exists(f"{d}/ledger.jsonl"): raise SystemExit(run + " exists already")
    if run[0] in "AB":
        model = {"A": "sonnet", "B": "haiku"}[run[0]]
        j = ask(run, "alone", model, solo_prompt(), "alone"); film, o = solo_join(j)
        c = check(run, film, o, "1"); log["faults_first"] = len(c["faults"])
        if c["faults"]:
            p = solo_prompt() + f"\n\nYOUR FILE NOW:\n{json.dumps(film, ensure_ascii=False, separators=(',', ':'))}\n\nA program checked it and found:\n{listf(c['faults'])}\n\nGive the whole file again, corrected."
            j2 = ask(run, "repair-alone", model, p, "alone repair")
            if j2: film, o = solo_join(j2); c = check(run, film, o, "2")
        log["faults_repaired"] = log["faults_final"] = len(c["faults"])
    else:
        s = run[0]; S = SETS[s]; roles = [(r, v[0]) for r, v in S["roles"].items()]
        mm = "haiku" if run.endswith("h") else "sonnet"; log.update(manager_model=mm, end_look=not run.endswith("n"))
        sheet = call(d, "manager-sheet", mm, sheet_prompt(roles), f"{d}/files/sheet.txt")["text"]; wr(f"{d}/files/sheet.txt", sheet); files = {}; sys_text = shared(sheet)
        for n, stage in enumerate(S["stages"]):
            one = lambda role: ask(run, role, "haiku", role_prompt(s, role, files), role, sys_text)
            got = [one(stage[0])] if n == 0 else []                      # one first, the others read the shared part from the cache
            with ThreadPoolExecutor(6) as pool: got += list(pool.map(one, stage[len(got):]))
            files.update(zip(stage, got))
        film, o = join(s, files); c = check(run, film, o, "1"); log["faults_first"] = len(c["faults"])
        per = {}
        for f in c["faults"]:
            for role in owners(s, f): per.setdefault(role, []).append(f)
        log["sent_back"] = {k: len(v) for k, v in per.items()}
        if per:
            with ThreadPoolExecutor(6) as pool: list(pool.map(lambda kv: redo(run, s, kv[0], sheet, files, listf(kv[1]), "repair"), per.items()))
        film, o = join(s, files); c = check(run, film, o, "2"); log["faults_repaired"] = len(c["faults"])
        m = {} if run.endswith("n") else manager_look(run, s, film, c["faults"], "manager-look", mm) or {}; log["manager"] = m
        if m.get("ok") is False and m.get("role") in S["roles"]:
            redo(run, s, m["role"], sheet, files, "- (the manager) " + str(m.get("change")), "manager"); film, o = join(s, files); c = check(run, film, o, "3")
        log["faults_final"] = len(c["faults"]); wr(f"{d}/roles.json", files)
    wr(f"{d}/film final.json", film); wr(f"{d}/faults final.json", c)
    log["seconds_making"] = round(time.time() - t0, 1); log["kinds_final"] = [f["kind"] for f in c["faults"]]; money(run, log); wr(f"{d}/make.json", log); print(json.dumps(log))

def fix_ok(c): return bool(c.get("fix")) and all(q["x"] is not None and 250 <= q["x"] <= 830 and 450 <= q["y"] <= 1100 and q["wide"] <= 2600 for q in c["fix"])
key = lambda f: (f["kind"], re.sub(r"[\d.\-]+", "#", f["text"])[:60])

def fix(run):
    t0 = time.time(); d = f"{BASE}/{run}"; film = json.loads(rd(f"{d}/film final.json")); before = json.loads(rd(f"{d}/faults final.json")); log = {"run": run, "faults_before": len(before["faults"]), "fix_done_before": fix_ok(before)}
    if run[0] in "AB":
        model = {"A": "sonnet", "B": "haiku"}[run[0]]
        p = solo_prompt() + f"\n\nYOUR FILE NOW:\n{json.dumps(film, ensure_ascii=False, separators=(',', ':'))}\n\nThe user's note: {NOTE}\n\nGive the whole file again with that change. Change only what the note needs."
        j = ask(run, "fix-alone", model, p, "fix alone"); new, o = solo_join(j) if j else (film, {}); c = check(run, new, o, "fix"); log["looked"] = ["alone"]
    else:
        s = run[0]; S = SETS[s]; files = json.loads(rd(f"{d}/roles.json")); sheet = rd(f"{d}/files/sheet.txt")
        m = ask(run, "fix-manager", "haiku" if run.endswith("h") else "sonnet", f"A user's note on a finished map story. Which ONE role must change its file?\nNote: {NOTE}\nRoles: " + "; ".join(f"{r}: {v[0]}" for r, v in S["roles"].items()) + '\nAnswer with ONLY JSON: {"role":"name","change":"what to change, at most 50 words"}', "fix manager") or {}
        role = m.get("role") if m.get("role") in S["roles"] else ("cameraman" if s == "E" else "camera"); log["manager_named"] = m.get("role")
        redo(run, s, role, sheet, files, f"- THE USER'S NOTE: {NOTE}", "fix"); log["looked"] = [role]
        down = [r for r, reads in S["reads"].items() if role in reads]                # who reads the changed file looks again
        for r in down:
            redo(run, s, r, sheet, files, f"- the file of '{role}' was just changed for the user's note: {NOTE}", "fixdown")
        if down and s == "E": log["looked"] += down
        elif down: log["looked"] += down
        new, o = join(s, files); c = check(run, new, o, "fix")
        had = {key(f) for f in before["faults"]}; per = {}
        for f in c["faults"]:
            if key(f) not in had:
                for r in owners(s, f): per.setdefault(r, []).append(f)
        log["new_faults_after_one_role"] = sum(len(v) for v in per.values()); log["code_named"] = list(per)
        if per:
            with ThreadPoolExecutor(6) as pool: list(pool.map(lambda kv: redo(run, s, kv[0], sheet, files, f"(after the user's note: {NOTE})\n" + listf(kv[1]), "fix2"), per.items()))
            new, o = join(s, files); c = check(run, new, o, "fix2"); log["looked"] += list(per)
    wr(f"{d}/film fixed.json", new); fx = [x for x in ledger(d) if x["role"].startswith("fix")]
    log.update(faults_after=len(c["faults"]), fix_done=fix_ok(c), fix_measures=c.get("fix"), seconds_fix=round(time.time() - t0, 1), fix_dollars=round(sum(x["dollars"] for x in fx), 5), fix_manager_dollars=round(sum(x["dollars"] for x in fx if "manager" in x["role"]), 5))
    wr(f"{d}/fix.json", log); print(json.dumps(log))

if __name__ == "__main__":
    f = {"make": make, "fix": fix}[sys.argv[1]]
    def safe(r):
        try: f(r)
        except BaseException:
            import traceback; print(r, "BROKE", traceback.format_exc()[-1500:])
    with ThreadPoolExecutor(3) as pool: list(pool.map(safe, sys.argv[2:]))
