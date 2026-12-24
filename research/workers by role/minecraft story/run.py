"""One run of one organisation on the order. python "research/workers by role/minecraft story/run.py" make|fix RUNNAME..."""
import json, math, os, sys, time, threading
from concurrent.futures import ThreadPoolExecutor
HERE = "research/workers by role/minecraft story/"
sys.path[:0] = [HERE, "tools"]
import lib, role_run, solve

ORDER = open(HERE + "ORDER.md", encoding="utf-8").read()
FORMAT = open(HERE + "FORMAT.md", encoding="utf-8").read()
SLOT = threading.Semaphore(6)
NOTE = ("The dockworker Jonas should come from the other side of the street: if he came from the west of the bank door, he now comes "
        "from the east, and the other way round. Change nothing else.")

# roles: name -> (keys it gives, roles it reads, the job)
SETS = {
 "C": {"world": (["characters", "door", "sets"], [], "You keep the WORLD: who the people look like (their skins) and the places (the door, the set commands)."),
       "story": (["lines", "events"], ["world"], "You keep the STORY: the narrator's lines with their seconds, and the changes of blocks during the film."),
       "direction": (["actors", "shots"], ["world", "story"], "You keep the DIRECTION: where every figure stands and walks and looks, and the camera.")},
 "D": {"narrator": (["lines"], [], "You keep the narrator's lines and their seconds."),
       "costumes": (["characters"], [], "You keep the four skins."),
       "builder": (["door", "sets", "events"], [], "You keep the buildings: the door, the set commands, and the changes of blocks during the film."),
       "walker": (["actors"], [], "You keep where each figure stands, walks, looks and acts."),
       "camera": (["shots"], [], "You keep the camera.")},
 "E": {"timing": (["lines"], [], "You keep TIME: the narrator's lines, their seconds, and in them the second at which each thing of the story happens."),
       "map": (["door", "sets", "events"], ["timing"], "You keep the MAP: which blocks are solid where, the door, what changes when. Figures and camera of others will depend on it."),
       "wardrobe": (["characters"], ["timing"], "You keep the four skins."),
       "movement": (["actors"], ["timing", "map"], "You keep MOVEMENT: where each figure stands, walks, looks and acts, never through a block of the map."),
       "cinema": (["shots"], ["timing", "map", "movement"], "You keep the CAMERA: it must see the one spoken about, from the positions of the movement file, never from inside a block.")},
}
for _a, _b in (("F", "C"), ("G", "D")): SETS[_a] = SETS[_b]
SETS["K"] = {k: v for k, v in SETS["D"].items() if k != "camera"}
TOPIC = {"C": {"skin": "world", "set": "world", "event": "story", "words": "story", "move": "direction", "camera": "direction", "format": "direction"},
         "D": {"skin": "costumes", "set": "builder", "event": "builder", "words": "narrator", "move": "walker", "camera": "camera", "format": "walker"},
         "E": {"skin": "wardrobe", "set": "map", "event": "map", "words": "timing", "move": "movement", "camera": "cinema", "format": "movement"}}
for _a, _b in (("F", "C"), ("G", "D")): TOPIC[_a] = TOPIC[_b]
TOPIC["K"] = {**TOPIC["D"], "camera": "walker"}
# what a role is shown of the others when it repairs
REPAIR_SEES = {"skin": [], "set": ["actors"], "event": ["lines", "actors"], "words": ["characters", "actors", "events"],
               "move": ["door", "sets", "events", "lines"], "camera": ["door", "sets", "events", "lines", "actors"], "format": []}
LATE = ("camera",)


def ask(run, role, model, prompt, out, system=None, cache=False):
    with SLOT: r = role_run.call(run, role, model, prompt, out, system=system, cache=cache, timeout=600)
    print(f"  {os.path.basename(run)} {role} {model} ok={r['ok']} ${r['dollars']:.4f} {r['seconds']}s {r['error']}", flush=True)
    return r


def save(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as h:
        h.write(obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False, indent=1))


def load(path): return json.load(open(path, encoding="utf-8"))


def answer(r, keys, faults, role, topic):
    """the role's file from its answer: only its own keys"""
    if not r["ok"]: faults.append(("format", "no-answer", role, r["error"][:100])); return None
    try: d = lib.parse_json(r["text"])
    except Exception as ex:
        faults.append(("format", "not-json", role, f"{role}'s answer is not JSON: {ex}"[:200])); return None
    return {k: d[k] for k in keys if k in d}


def join(files):
    d = {}
    for f in files.values(): d.update(f)
    return d




def complete(d):
    if d.get("auto_camera"): d = {**d, "shots": solve.from_lines(d)}
    return solve.resolve(d)


def check(d, pre): return [list(f) for f in lib.check(complete(d))] + [list(f) for f in pre]
def topic_of(f): return "event" if (f[0] == "set" and f[1] in ("beat5-shut", "event")) else f[0]
def say(faults): return "\n".join(f"- {f[3]}" for f in faults)


def shared(sheet, kind="C"): return (solve.INTENT + "\n" if kind[0] in "FGK" else "") + f"You are one worker in a team that writes a story video filmed in Minecraft. You have no tools. Answer with JSON only, no other words.\n\n{ORDER}\n{FORMAT}\n# The shared sheet (the manager's; everybody keeps to it)\n{sheet}\n"


def reads_text(files, names, sets):
    out = []
    for n in names:
        if n in files: out.append(f"## The file of {n}\n{json.dumps(files[n], ensure_ascii=False, separators=(',', ':'))}")
    return "\n".join(out)


def repair_round(run, setname, files, sysp, model_for, pre, tag):
    """send every fault back to the one role it belongs to; camera last. -> roles that worked"""
    roles = SETS[setname] if setname else None
    worked = []
    for stage in (False, True):
        faults = check(join(files), pre)
        by = {}
        for f in faults:
            t = topic_of(f)
            if (t in LATE) != stage and not (setname == "C" and t == "move"): continue
            if setname == "C" and stage and t == "move": continue
            owner = f[2] if f[0] == "format" and f[2] in roles else TOPIC[setname][t]
            by.setdefault(owner, []).append(f)
        def one(owner):
            keys = roles[owner][0]; fl = by[owner]
            others = sorted({k for f in fl for k in REPAIR_SEES.get(topic_of(f), [])} - set(keys))
            whole = join(files)
            prompt = (f"{roles[owner][2]} Your file has the keys {keys}. Code found these faults in your part:\n{say(fl)}\n\n## Your file now\n{json.dumps(files.get(owner, {}), separators=(',', ':'))}\n"
                      f"## What you must agree with (not yours, do not repeat it)\n{json.dumps({k: whole.get(k) for k in others}, separators=(',', ':'))}\n\n"
                      f"Repair the faults. Answer with JSON holding your keys {keys}, complete.")
            r = ask(run, owner, model_for, prompt, f"{run}/{tag}_{owner}.txt", system=sysp, cache=True)
            bad = []
            new = answer(r, keys, bad, owner, None)
            if new: files[owner] = {**files.get(owner, {}), **new}; pre[:] = [f for f in pre if f[2] != owner]
            return owner
        if by:
            with ThreadPoolExecutor(6) as p: worked += list(p.map(one, list(by)))
    return worked


def summary(d, faults):
    """what the manager reads at the end: the timeline as code sees it, short"""
    d = complete(d); f = lib.Faults(); s = lib.Story(d, f)
    out = []
    for c in d.get("characters") or []:
        sk = c.get("skin", {}); out.append(f"{c.get('id')}: top {sk.get('top_colour')} ({sk.get('top_detail')}), mark: {sk.get('mark')}")
    for l in d.get("lines") or []:
        try:
            t0, t1 = float(l["t0"]), float(l["t1"])
            out.append(f"{t0}-{t1} \"{l['text']}\" | " + "; ".join(f"{a} {lib.where(s, a, t0)} -> {lib.where(s, a, t1)}" for a in l["about"] if a in s.pos))
        except Exception: out.append(f"unreadable line {l}")
    out.append(f"door {d.get('door')}; block changes {d.get('events')}; {len(d.get('sets') or [])} set commands; {len(s.shots)} shots")
    out.append("code found: " + (say(faults) if faults else "nothing"))
    return "\n".join(out)


def manager_sheet(run, setname, model):
    roles = "\n".join(f"- {n}: gives {k[0]}; reads {k[1] or 'only your sheet'}. {k[2]}" for n, k in SETS[setname].items())
    intent = solve.INTENT if setname in "FGK" else ""
    prompt = (f"{intent}You manage a team of cheap, small-minded workers. Each keeps ONE file about one thing. You do not do their work.\n\n{ORDER}\n{FORMAT}\n## The roles\n{roles}\n\n"
              "Write the ONE shared sheet all of them read, at most 200 words, plain text: only the facts they must agree on "
              "(where the bank wall and door are, where each character stands at second 0, where each ends up, at which seconds each beat happens, each one's colour). Numbers, no explanations.")
    r = ask(run, "manager-sheet", model, prompt, f"{run}/sheet.md")
    return r["text"] if r["ok"] else ""


def manager_look(run, d, faults, roles, model):
    prompt = (f"You are the manager. The team's video, as code sees it:\n{summary(d, faults)}\n\nThe order was:\n{ORDER}\nRoles: {list(roles)}.\n"
              "Does it keep the order and make sense? Answer with one line only: \"yes\", or \"no: <role>: <the one thing to change, under 40 words>\".")
    r = ask(run, "manager-look", model, prompt, f"{run}/look.txt")
    return r["text"].strip() if r["ok"] else ""


def make(run, kind):
    """kind: A, B, C, D, E, C-hm (haiku manager), C-nm (no manager at the end)"""
    os.makedirs(run, exist_ok=True)
    t0 = time.time(); pre = []; notes = {"kind": kind}
    if kind == "H":
        keys = ["characters", "door", "sets", "lines", "actors", "events"]
        fmt = FORMAT.split('"shots": [')[0] + "There are no shots: code makes the camera from the narrator lines.\n"
        prompt = f"Make the whole video alone, as data.\n\n{ORDER}\n{fmt}\nAnswer with one JSON object holding {keys}. JSON only."
        d = answer(ask(run, "alone", "haiku", prompt, f"{run}/first.txt"), keys, pre, "alone", None) or {}
        d["auto_camera"] = True
        first = check(d, pre); save(f"{run}/faults_first.json", first)
        if first:
            fx = (f"You made this video as data. Code found these faults:\n{say(first)}\n\n{ORDER}\n{fmt}\n## Your data\n{json.dumps(d, separators=(',', ':'))}\n\n"
                  "Repair them. Answer with JSON holding only the top-level keys you change, each complete.")
            new = answer(ask(run, "alone", "haiku", fx, f"{run}/repair.txt"), keys, pre, "alone-repair", None)
            if new: d = {**d, **new}; pre = []
        files = {"alone": d}
    elif kind in ("A", "B"):
        model = "sonnet" if kind == "A" else "haiku"
        prompt = f"Make the whole video alone, as data.\n\n{ORDER}\n{FORMAT}\nAnswer with one JSON object holding characters, door, sets, lines, actors, events, shots. JSON only."
        r = ask(run, "alone", model, prompt, f"{run}/first.txt")
        keys = ["characters", "door", "sets", "lines", "actors", "events", "shots"]
        d = answer(r, keys, pre, "alone", None) or {}
        save(f"{run}/first.json", d); first = check(d, pre); save(f"{run}/faults_first.json", first)
        if first:
            fx = (f"You made this video as data. Code found these faults:\n{say(first)}\n\n{ORDER}\n{FORMAT}\n## Your data\n{json.dumps(d, separators=(',', ':'))}\n\n"
                  "Repair them. Answer with JSON holding only the top-level keys you change, each complete.")
            new = answer(ask(run, "alone", model, fx, f"{run}/repair.txt"), keys, pre, "alone-repair", None)
            if new: d = {**d, **new}; pre = []
        files = {"alone": d}
    else:
        base, _, var = kind.partition("-")
        model = "haiku" if var == "hm" else "sonnet"
        roles = SETS[base]
        sheet = manager_sheet(run, base, model)
        sysp = shared(sheet, kind); files = {}
        if base == "K": files["code"] = {"auto_camera": True}
        left = list(roles); first_sent = False
        while left:
            ready = [n for n in left if all(x in files for x in roles[n][1])]
            if not first_sent: ready = ready[:1]     # one role first, the others read the shared part from the cache
            def one(n):
                keys, reads, job = roles[n]
                prompt = f"Your role: {n}. {job}\n{reads_text(files, reads, base)}\n\nAnswer with JSON holding only your keys {keys}."
                return n, answer(ask(run, n, "haiku", prompt, f"{run}/{n}.txt", system=sysp, cache=True), keys, pre, n, None) or {}
            with ThreadPoolExecutor(6) as p:
                for n, f in p.map(one, ready): files[n] = f; save(f"{run}/{n}.json", f)
            left = [n for n in left if n not in files]; first_sent = True
        first = check(join(files), pre); save(f"{run}/faults_first.json", first)
        notes["repaired_by"] = repair_round(run, base, files, sysp, "haiku", pre, "repair") if first else []
        if var != "nm":
            faults = check(join(files), pre)
            verdict = manager_look(run, join(files), faults, roles, model); notes["verdict"] = verdict
            v = verdict.lower()
            if v.startswith("no:"):
                who = next((n for n in roles if v[3:].strip().startswith(n)), None)
                if who:
                    keys = roles[who][0]
                    prompt = (f"{roles[who][2]} The manager says: {verdict}\n## Your file now\n{json.dumps(files[who], separators=(',', ':'))}\n"
                              f"## The others\n{json.dumps({k: v for k, v in join(files).items() if k not in keys}, separators=(',', ':'))}\nAnswer with JSON holding your keys {keys}, complete.")
                    new = answer(ask(run, who, "haiku", prompt, f"{run}/after_look_{who}.txt", system=sysp, cache=True), keys, pre, who, None)
                    if new:
                        before = len(check(join(files), pre)); trial = {**files, who: {**files[who], **new}}
                        notes["look_change_faults"] = [before, len(check(join(trial), pre))]
                        files.clear(); files.update(trial)
        d = join(files)
    notes["minutes"] = round((time.time() - t0) / 60, 2)
    final = check(d, pre)
    save(f"{run}/files.json", files); save(f"{run}/result.json", d); save(f"{run}/faults_final.json", final); save(f"{run}/notes.json", notes)
    try:
        j = lib.job(complete(d)); save(f"{run}/job.json", json.dumps({"frames": j})); notes["job"] = lib.check_job(j) or "ok"
    except Exception as ex: notes["job"] = f"no job: {ex!r}"
    save(f"{run}/notes.json", notes)
    print(kind, run, "first", len(first), "final", len(final), notes, flush=True)


def side(d):
    d = complete(d)
    try:
        a = next(a for a in d["actors"] if a["id"] == "jonas"); return 1 if a["at"][0] > sum(d["door"]["x"]) / 2 + .5 else -1
    except Exception: return 0


def fix(run, ver="fix"):
    notes = load(f"{run}/notes.json"); kind = notes["kind"]; files = load(f"{run}/files.json")
    base = kind.partition("-")[0]
    fr = run + "/" + ver; os.makedirs(fr, exist_ok=True)
    before = check(join(files), []); old = json.loads(json.dumps(join(files))); t0 = time.time(); pre = []
    keys_all = ["characters", "door", "sets", "lines", "actors", "events", "shots"]
    if base in ("A", "B", "H"):
        model = "sonnet" if base == "A" else "haiku"
        prompt = f"{ORDER}\n{FORMAT}\n## The video you made\n{json.dumps(old, separators=(',', ':'))}\n\nThe user says: {NOTE}\nAnswer with JSON holding only the top-level keys you change, each complete."
        new = answer(ask(fr, "alone", model, prompt, f"{fr}/answer.txt"), keys_all, pre, "alone", None) or {}
        files["alone"].update(new); looked = ["alone"]
    else:
        roles = SETS[base]; sysp = shared(open(f"{run}/sheet.md", encoding="utf-8").read(), kind)
        who = TOPIC[base]["move"]; keys = roles[who][0]; whole = join(files)
        prompt = (f"{roles[who][2]} The user says: {NOTE}\nChange only what the note touches.\n## Your file now\n{json.dumps(files[who], separators=(',', ':'))}\n"
                  f"## The others (not yours)\n{json.dumps({k: whole.get(k) for k in ('door', 'sets', 'lines') if k not in keys}, separators=(',', ':'))}\n"
                  f"Answer with JSON holding your keys {keys}, complete.")
        new = answer(ask(fr, who, "haiku", prompt, f"{fr}/{who}.txt", system=sysp, cache=True), keys, pre, who, None) or {}
        files[who] = {**files[who], **new}; looked = [who]
        # who else must look: code checks; only faults that the change brought
        have = {tuple(f[:3]) for f in before}
        now = [f for f in check(join(files), pre) if tuple(f[:3]) not in have]
        notes["fix_new_faults"] = len(now)
        by = {}
        for f in now: by.setdefault(TOPIC[base][topic_of(f)], []).append(f)
        for owner, fl in sorted(by.items(), key=lambda kv: any(f[0] == "camera" for f in kv[1])):
            k2 = roles[owner][0]; whole = join(files)
            sees = sorted({k for f in fl for k in REPAIR_SEES.get(topic_of(f), [])} - set(k2))
            done = f"The user's note was: {NOTE}" if ver == "fix" else "A change the user asked for is ALREADY MADE in the files: Jonas starts on the side he starts on now. Keep it; never move him back."
            prompt = (f"{roles[owner][2]} {done}\nAfter the change of another file, code finds these faults in your part. Change only what they touch.\n{say(fl)}\n"
                      f"## Your file now\n{json.dumps(files[owner], separators=(',', ':'))}\n## What changed and what you must agree with\n{json.dumps({k: whole.get(k) for k in sees}, separators=(',', ':'))}\n"
                      f"Answer with JSON holding your keys {k2}, complete.")
            new = answer(ask(fr, owner, "haiku", prompt, f"{fr}/{owner}_2.txt", system=sysp, cache=True), k2, pre, owner, None)
            if new: files[owner] = {**files[owner], **new}; looked.append(owner)
    d = join(files); final = check(d, pre)
    have = {tuple(f[:3]) for f in before}
    res = {"looked": looked, "seconds": round(time.time() - t0, 1), "faults_before": len(before), "faults_after": len(final),
           "new_faults": [f[3] for f in final if tuple(f[:3]) not in have], "applied": side(old) != 0 and side(d) == -side(old),
           "keys_changed": [k for k in keys_all if old.get(k) != d.get(k)]}
    save(f"{fr}/result.json", d); save(f"{fr}/fix.json", res); save(f"{run}/notes.json", notes)
    print(run, "fix", res, flush=True)


if __name__ == "__main__":
    what, names = sys.argv[1], sys.argv[2:]
    def go(n):
        try:
            if what == "make": make(HERE + n, n.split(" ")[0])
            else: fix(HERE + n, what)
        except Exception:
            import traceback; print(n, traceback.format_exc(), flush=True)
    with ThreadPoolExecutor(len(names)) as p: list(p.map(go, names))
