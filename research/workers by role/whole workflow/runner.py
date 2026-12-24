# The whole workflow, run in different organisations. python runner.py make A:alone B1:sonnet C1:haiku D1:none | fix A B1 ... | table
# (from this folder's grandparent app folder: python "research/workers by role/whole workflow/runner.py" ...)
import os, sys, json, re, time, shutil, subprocess, threading
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "tools"); from role_run import call
sys.stdout.reconfigure(encoding="utf-8")
H = "research/workers by role/whole workflow"
rd = lambda f: open(f, encoding="utf-8-sig").read()
def wr(f, s):
    os.makedirs(os.path.dirname(f) or ".", exist_ok=True); open(f, "w", encoding="utf-8", newline="\n").write(s)
def has(f): return os.path.exists(f)
ORDER, SHELF = rd(f"{H}/ORDER.md"), json.loads(rd(f"{H}/shelf.json"))
CARD = rd("research/workers by role/explainer 2d/CARD short.md")
WORKER = "You are one worker in a team that makes one video together. You have no tools. Do exactly your job and only your job; other workers do the rest. Answer with only what is asked, no words before or after.\n\n" + ORDER

def ask(R, who, model, prompt, system=WORKER, effort=None):
    tag = re.sub(r"\W+", "-", who); n = 1
    while has(f"{R}/raw/{n:02d}-{tag}.txt") or has(f"{R}/raw/{n:02d}-{tag}.prompt"): n += 1
    wr(f"{R}/raw/{n:02d}-{tag}.prompt", prompt)
    r = call(R, who, model, prompt, f"{R}/raw/{n:02d}-{tag}.txt", system=system, effort=effort, timeout=600)
    if not r["ok"]: print("FAILED", R, who, r["error"][:200], flush=True)
    return r["text"]

def unfence(t):
    m = re.search(r"```[a-z]*\n(.*?)```", t, re.S); return (m.group(1) if m else t).strip() + "\n"
def jsonin(t):
    t = unfence(t)
    for i, ch in enumerate(t):
        if ch in "[{":
            try: return json.JSONDecoder().raw_decode(t[i:])[0]
            except ValueError: continue
    return None
def jl(R, f, default=None):
    try: return json.loads(rd(f"{R}/{f}"))
    except (OSError, ValueError): return default
def lines_of(R): return [l.strip() for l in rd(f"{R}/script.txt").splitlines() if l.strip()] if has(f"{R}/script.txt") else []
def nwords(s): return len([w for w in s.split() if re.sub(r"[^A-Za-z0-9]", "", w)])

def num(d, k, default):
    try: return float((d or {}).get(str(k), default))
    except (TypeError, ValueError, AttributeError): return default

def clock(R):
    """code, no model: the second of every word from the script, the pace marks and the pauses"""
    L = lines_of(R)
    if not L: return
    P, Q = jl(R, "pace.json"), jl(R, "pauses.json"); words, lines, t = [], [], 0.3
    for i, l in enumerate(L, 1):
        ws = l.split(); pace = max(0.5, min(1.6, num(P, i, 1.0))); long = nwords(l) / (2.6 * pace); weight = [len(re.sub(r"[^A-Za-z0-9]", "", w)) + 2 for w in ws]; x = t
        for w, k in zip(ws, weight):
            d = long * k / sum(weight); words.append({"w": w, "s": round(x, 3), "e": round(x + d * 0.92, 3), "line": i}); x += d
        lines.append({"text": l, "s": round(t, 3), "e": round(t + long, 3)}); t += long + max(0, min(3, num(Q, i, 0.4)))
    wr(f"{R}/times.json", json.dumps({"estimated": True, "fps": 30, "length": round(t, 2), "lines": lines, "words": words}, indent=1))

def syntax(code):
    p = subprocess.run(["node", "-e", "const vm=require('vm');let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{try{new vm.Script('(()=>{'+s+'\\n})')}catch(e){console.log(e.message);}})"], input=code, capture_output=True, text=True, encoding="utf-8")
    return p.stdout.strip()

def join(R):
    """code joins: the shared sheet, the event list, each role file in a room of its own, one scene that calls every layer"""
    if not has(f"{R}/sheet.js") or not has(f"{R}/roles"): return
    B = {e["id"]: e for e in (jl(R, "beats.json") or []) if isinstance(e, dict) and "id" in e}
    out = ["globalThis.ROLE_ERRORS = {};", "const S = { col: {}, zone: {} };"]
    sheet = rd(f"{R}/sheet.js"); e = syntax(sheet)
    out.append(f"ROLE_ERRORS.sheet = {json.dumps('does not parse: ' + e)};" if e else f"try {{\n{sheet}\n}} catch (e) {{ ROLE_ERRORS.sheet = e.message; }}")
    out += ["globalThis.SHEET_COL = S.col;", f"S.events = {json.dumps(B)};",
            'S.ev = id => { const e = S.events[id]; if (!e) throw Error("there is no event " + id); return at(e.line + ":" + e.word); };', "const __d = {}, __top = {};"]
    if any("until" in e for e in B.values()): out.append("{ const at0 = Pen.prototype.at; Pen.prototype.at = function (o, draw) { const e = o && typeof o === 'object' && S.events[o.id]; if (e && (this.t < S.ev(o.id) - 0.25 || this.t > line(Math.min(TIMES.lines.length, e.until || e.line)).e + 0.35)) return; return at0.call(this, o, draw); }; }")
    names = [n for n in ("bank", "people", "money", "labels", "all") if has(f"{R}/roles/{n}.js")]
    for n in names:
        code = rd(f"{R}/roles/{n}.js"); e = syntax(code)
        if e: out.append(f"ROLE_ERRORS[{json.dumps(n)}] = {json.dumps('does not parse: ' + e)};"); continue
        out.append(f"try {{ (() => {{\n{code}\nif (typeof draw === 'function') __d[{json.dumps(n)}] = draw; if (typeof drawTop === 'function') __top[{json.dumps(n)}] = drawTop;\n}})(); }} catch (e) {{ ROLE_ERRORS[{json.dumps(n)}] = e.message; }}")
    out.append(f"scene(0, TIMES.length, (g, t) => {{ g.fill(S.col.bg || '#d6e8f5'); for (const set of [__d, __top]) for (const n of {json.dumps(names)}) if (set[n]) {{ g.c.save(); try {{ set[n](g, t); }} catch (e) {{ ROLE_ERRORS[n] = ROLE_ERRORS[n] || e.message + ' (second ' + t.toFixed(1) + ')'; }} finally {{ g.c.restore(); }} }} }});")
    wr(f"{R}/video.js", "\n".join(out) + "\n")

_nodes = threading.Semaphore(3)
_locks = {}
def check(R, jobs, maxlen=61, name="check.json"):
    with _locks.setdefault(R, threading.Lock()): return _check(R, jobs, maxlen, name)
def _check(R, jobs, maxlen, name):
    clock(R)
    if "picture" in jobs: join(R)
    with _nodes:
        p = subprocess.run(["node", f"{H}/check.mjs", R, jobs, str(maxlen), name], capture_output=True, text=True, encoding="utf-8", timeout=300)
    if p.returncode: print("CHECK BROKE", R, p.stderr[-1500:], flush=True); raise SystemExit(1)
    return json.loads(rd(f"{R}/{name}"))
ALL = "script,direction,beats,picture,subs,sound"

# ---------------- the roles ----------------
def script_block(R): return "THE SCRIPT (line number, then the sentence):\n" + "\n".join(f"{i}. {l}" for i, l in enumerate(lines_of(R), 1))
def arithmetic(R):
    L = lines_of(R); n = sum(map(nwords, L)); speak = n / 2.6
    return f"Code counted: {len(L)} lines, {n} words; at pace 1.0 they take {speak:.1f} s and the video starts with 0.3 s of silence, so the pauses after the {len(L)} lines must add up to about {max(2, 60 - 0.3 - speak):.1f} s."
def beats_text(R): return "THE EVENT LIST:\n" + json.dumps(jl(R, "beats.json", []), indent=0)

JOBS = {"idea": "Decide the idea of the video. JSON: {\"hook\": the riddle or threat of line 1, \"mia\": [three things that happen to the depositor Mia], \"payoff\": the last line's point}",
 "lines": "Write the script: one sentence a line, nothing else, no numbering. The facts in the given order. Count the words: 130 to 148 together.",
 "pace": "You mark only the PACE of each line (0.85 slow and weighty to 1.15 quick; most near 1.0). JSON {\"1\": 1.0, \"2\": 0.95, ...} for every line.",
 "pauses": "You mark only the PAUSE after each line, in seconds (0.15 to 1.6; longer after a turn). JSON {\"1\": 0.5, ...} for every line. Make them add up to what code says.",
 "stress": "You mark only the one STRESSED word of each line, written exactly as in the line. JSON {\"1\": \"word\", ...} for every line.",
 "beats": "You write the EVENT LIST of the picture: what is SEEN to happen, on which word. 16 to 22 events, in order, every line 1 to 3 of them. JSON list: {\"id\": \"ev_01\", \"line\": 1, \"word\": \"one word of that line\", \"owner\": \"bank\"|\"people\"|\"money\"|\"labels\", \"what\": \"one short sentence: what appears or changes\"}. Owners: bank = the building, its door, its cash store; people = Mia and every other person, the queue; money = coins and notes that move, loans, houses, the central bank's cash, the protection; labels = written words and numbers (at most 8 events).",
 "bank": "You draw ONLY the bank: the building (group id \"bank\", its biggest filled form in S.col.bank, visible from second 0), its door and its cash store, how the store empties or fills.",
 "people": "You draw ONLY people: Mia (group id \"mia\", visible from second 0, she goes through the whole video, her face changes) and the others (group id \"people\"), the queue.",
 "money": "You draw ONLY money and what money becomes: coins and notes that move, loans going out, houses, cash sold off, the central bank's cash, the protection.",
 "labels": "You draw ONLY written labels and numbers, at most 8 short ones, in drawTop(g, t), where nobody else draws (top of the picture, y 90 to 420). One at a time: take a label away before the next.",
 "breaks": "You cut each line into subtitle pieces of 2 to 5 words, the words exactly as written, in order, none left out. JSON {\"1\": [\"piece\", \"piece\"], ...} for every line.",
 "emph": "You pick for each line the ONE word the subtitle shows in another colour, written exactly as in the line. JSON {\"1\": \"word\", ...} for every line.",
 "music": "You choose the music by card: one card for the whole video. JSON {\"id\": \"card id\", \"from\": 0, \"why\": \"one sentence\"}",
 "sfx": "You choose the sound effects: 3 to 8 of them, each on an EVENT of the list (code takes its second from the event), a card that fits it, at least 0.6 s apart. JSON list: [{\"event\": \"ev_03\", \"sound\": \"card id\"}]"}
FILE = {"idea": "angle.json", "lines": "script.txt", "pace": "pace.json", "pauses": "pauses.json", "stress": "stress.json", "beats": "beats.json", "bank": "roles/bank.js", "people": "roles/people.js", "money": "roles/money.js", "labels": "roles/labels.js", "breaks": "breaks.json", "emph": "emph.json", "music": "music.json", "sfx": "sfx.json"}
DRAWERS = ("bank", "people", "money", "labels")
DRAW_RULES = ("Answer with ONLY the JavaScript of your file. It defines `function draw(g, t) {...}` (and may define `function drawTop(g, t)` for things over everybody). Do not call scene(). "
    "Each of YOUR events (owner = your role) is drawn inside its own group g.at({ id: \"ev_05\" }, g => {...}), with nothing in that group before S.ev(\"ev_05\") - 0.25 and something shown from then on. "
    "Never write a second as a number: every moment is S.ev(id), line(n).s or line(n).e plus or minus a little. Never call at() yourself. Use the colours of S.col, never a colour code of your own for the bank. Stay in your zone S.zone; nothing on y 1385 to 1515.")
def draw_system(R): return WORKER + "\n\n" + CARD + "\n# THE SHARED SHEET (it ran before your file; S is there)\n```js\n" + rd(f"{R}/sheet.js") + "```\n"
def inputs(R, name):
    if name == "idea": return ""
    if name == "lines": return "THE IDEA:\n" + rd(f"{R}/angle.json")
    if name == "pauses": return arithmetic(R) + "\n" + script_block(R)
    if name in ("pace", "stress", "breaks"): return script_block(R)
    if name == "emph": return script_block(R) + "\nThe narrator stresses: " + json.dumps(jl(R, "stress.json", {}))
    if name == "beats": return script_block(R) + "\nStressed words: " + json.dumps(jl(R, "stress.json", {}))
    if name == "music": return script_block(R) + f"\nThe video is {jl(R, 'times.json')['length']} s long. THE MUSIC CARDS:\n" + json.dumps(SHELF["music"])
    if name == "sfx": return script_block(R) + "\n" + beats_text(R) + "\nTHE SOUND CARDS:\n" + json.dumps(SHELF["sounds"])
    return script_block(R) + "\n" + beats_text(R)

def save(R, name, text):
    f = FILE[name]
    if not text: return False
    if f.endswith(".json"):
        v = jsonin(text)
        if v is None: wr(f"{R}/{f}", unfence(text)); return False
        wr(f"{R}/{f}", json.dumps(v, indent=1, ensure_ascii=False))
    elif name == "lines": wr(f"{R}/{f}", "\n".join(re.sub(r"^\s*\d+[.)]\s*", "", l).strip() for l in unfence(text).splitlines() if l.strip()) + "\n")
    else: wr(f"{R}/{f}", unfence(text))
    return True

def role_call(R, name, note="", extra="", tag=None):
    prompt = f"YOUR ROLE: {name}. {JOBS[name]}" + (f" {DRAW_RULES}" if name in DRAWERS else "") + (f"\nYOUR JOB MANAGER SAYS: {note}" if note else "") + f"\n\n{inputs(R, name)}{extra}"
    t = ask(R, tag or name, "haiku", prompt, draw_system(R) if name in DRAWERS else WORKER)
    return t

def repair(R, name, faults, note="", tag="repair"):
    old = rd(f"{R}/{FILE[name]}") if has(f"{R}/{FILE[name]}") else ""
    extra = f"\n\n===== your file as it is now =====\n{old}\n===== end =====\nThe joined video was checked and these faults are in YOUR file:\n- " + "\n- ".join(faults[:9]) + "\nAnswer with your WHOLE corrected file, same form as asked."
    save(R, name, role_call(R, name, note, extra, f"{tag}:{name}"))

GROUPS = {"script": (["script"], [["idea"], ["lines"]]), "direction": (["direction"], [["pace", "pauses", "stress"]]), "beats": (["beats"], [["beats"]]),
          "picture": (["picture"], [list(DRAWERS)]), "subs": (["subs"], [["breaks", "emph"]]), "sound": (["sound"], [["music", "sfx"]])}
FAULTJOB = {"script": "script", "direction": "direction", "beats": "picture", "picture": "picture", "subs": "subtitles", "sound": "sound"}
def job_faults(res, job):
    if job == "beats": return [f for f in res["faults"] if f["role"] == "beats"]
    if job == "picture": return [f for f in res["faults"] if f["job"] == "picture" and f["role"] != "beats"]
    return [f for f in res["faults"] if f["job"] == FAULTJOB[job]]

def brief_of(R, job, res):
    L = [f"Code faults left in this job: " + (json.dumps([f"{f['role']}: {f['msg'][:160]}" for f in job_faults(res, job)][:10]) if job_faults(res, job) else "none")]
    if job == "picture": L.append("Each event, when its word is, and where it was drawn:\n" + "\n".join(res["events"]) + "\nTexts on screen: " + json.dumps(res["texts"]) + "\nColours S.col: see the sheet. Different pictures (at 5 a second) within each line: " + json.dumps(res["stills"]))
    else:
        for n in sum(GROUPS[job][1], []):
            if has(f"{R}/{FILE[n]}"): L.append(f"--- {FILE[n]}\n" + rd(f"{R}/{FILE[n]}")[:2500])
        if job != "script": L.append(script_block(R))
    return "\n".join(L)

def run_job(R, job, jm, info):
    jobs_arg, stages = GROUPS[job]; names = sum(stages, []); note = ""
    have = {"script": "script", "direction": "script,direction", "beats": "script,direction,beats", "picture": ALL.replace(",subs,sound", ""), "subs": "script,direction,subs", "sound": "script,direction,beats,sound"}[job]
    label = "picture" if job == "beats" else job
    if jm: note = ask(R, f"jm:{job}:note", jm, f"You manage the {label} job of this video; your roles ({', '.join(names)}) each keep one file:\n" + "\n".join(f"- {n}: {JOBS[n]}" for n in names) + (f"\n\n{script_block(R)}" if lines_of(R) else "") + "\nWrite them ONE short note (at most 90 words) of what will make their files fit together and be good. You write no file.", effort="low" if jm == "sonnet" else None).strip()[:900]
    for stage in stages:
        with ThreadPoolExecutor(4) as pool: list(pool.map(lambda n: save(R, n, role_call(R, n, note)), stage))
    name = f"check-{job}.json"; res = check(R, have, name=name); info["first"][job] = len(job_faults(res, job)); info["first_faults"][job] = [f["type"] for f in job_faults(res, job)]
    for rnd_no in (1, 2):
        by = {}
        for f in job_faults(res, job):
            n = f["role"] if f["role"] in names else ({"sheet": None}.get(f["role"], names[0]))
            if n: by.setdefault(n, []).append(f"{f['type']}: {f['msg']}")
        if not by: break
        for n, fs_ in by.items(): info["tries"][n] = info["tries"].get(n, 1) + 1
        with ThreadPoolExecutor(4) as pool: list(pool.map(lambda kv: repair(R, kv[0], kv[1]), by.items()))
        res = check(R, have, name=name)
    info["after"][job] = len(job_faults(res, job))
    if jm:
        v = jsonin(ask(R, f"jm:{job}:look", jm, f"You manage the {label} job (roles: {', '.join(names)}). You judge the result from this; you see no pictures.\n{brief_of(R, job, res)}\n\nIs it good enough? Answer ONLY JSON {{\"ok\": true|false, \"role\": \"the ONE role that must change, or empty\", \"change\": \"one sentence, concrete\"}}", effort="low" if jm == "sonnet" else None) or "") or {}
        info["looks"][job] = v
        if v.get("ok") is False and v.get("role") in names:
            keep = rd(f"{R}/{FILE[v['role']]}"); repair(R, v["role"], [f"YOUR JOB MANAGER: {v.get('change', '')}"], tag="jm-fix"); r2 = check(R, have, name=name)
            if len(job_faults(r2, job)) > len(job_faults(res, job)): wr(f"{R}/{FILE[v['role']]}", keep); info["looks"][job]["undone"] = True; check(R, have, name=name)
            else: info["after"][job] = len(job_faults(r2, job))

SHEET_ASK = ("You are the manager of the whole video. Write the SHARED SHEET the picture roles read so that their four files fit together (roles: " + "; ".join(f"{n}: {JOBS[n]}" for n in DRAWERS) + "). "
    "The sheet is plain JavaScript that only assigns to the object S (already there): S.col = {bg, ground, bank, bankDark, mia, people, money, paper, ink} (six-digit colours; bank is the bank building's own colour, a blue); "
    "S.zone = {bank: {x0,y0,x1,y1}, people: {...}, money: {...}, labels: {...}} (x 40..1040, y 90..1360, the zones must not fight: labels on top); S.mia = {x, y, h} (y = her feet); S.door = {x, y}; S.vault = {x, y, w, h}; S.ground = y of the ground. "
    "Say nothing about time. Short comments where a role could misread. At most 40 lines. Answer with ONLY the JavaScript.")

def summary_for_boss(R, res):
    T = jl(R, "times.json"); P, Q = jl(R, "pace.json", {}), jl(R, "pauses.json", {})
    out = [f"Length {T['length']} s.", "Script (start second, pace, pause):"] + [f"{i}. [{T['lines'][i-1]['s']:.1f}s pace {num(P, i, 1)} pause {num(Q, i, .4)}] {l}" for i, l in enumerate(lines_of(R), 1)]
    out += ["Picture events (when the word is, where drawn):"] + res["events"] + ["Texts on screen: " + json.dumps(res["texts"]), "Music: " + json.dumps(jl(R, "music.json")), "Sounds (second): " + ", ".join(f"{c['at']} {c['sound']} on {c['event']}" for c in res["cues"]),
            "Faults code still finds: " + (json.dumps([f"{f['job']}/{f['role']}: {f['msg'][:140]}" for f in res["faults"]][:14]) if res["faults"] else "none")]
    return "\n".join(out)

def final_look(R, res, info):
    p = ("You are the manager of the whole video. You judge only the finished result, from this summary made by code; you see no pictures. Judge what code cannot: is the script true to the facts and worth watching, does each event SHOW its sentence, do sounds and music fit.\n\nTHE ORDER:\n" + ORDER + "\n" + summary_for_boss(R, res) +
         "\n\nAnswer ONLY JSON {\"ok\": true|false, \"score\": 1 to 10, \"role\": \"the ONE role that must change (idea, lines, pace, pauses, stress, beats, bank, people, money, labels, breaks, emph, music, sfx), or empty\", \"change\": \"one sentence, concrete\", \"worst\": \"the weakest thing, one sentence\"}")
    v = jsonin(ask(R, "boss:look", "sonnet", p, effort="low") or "") or {}; info["boss"] = v; return v

def make(name, jm):
    R = f"{H}/{name}"; shutil.rmtree(R, ignore_errors=True); os.makedirs(f"{R}/roles"); os.makedirs(f"{R}/raw"); t0 = time.time()
    info = {"name": name, "jm": jm, "first": {}, "first_faults": {}, "after": {}, "tries": {}, "looks": {}}
    for job in ("script", "direction"): run_job(R, job, jm, info)
    wr(f"{R}/sheet.js", unfence(ask(R, "boss:sheet", "sonnet", SHEET_ASK + "\n\n" + script_block(R), effort="low")))
    run_job(R, "beats", jm, info)
    infos = {j: {"first": {}, "first_faults": {}, "after": {}, "tries": {}, "looks": {}} for j in ("picture", "subs", "sound")}
    with ThreadPoolExecutor(3) as pool: list(pool.map(lambda j: run_job(R, j, jm, infos[j]), infos))
    for i in infos.values():
        for k in i: info[k].update(i[k])
    res = check(R, ALL); v = final_look(R, res, info)
    role = v.get("role")
    if v.get("ok") is False and role in FILE and has(f"{R}/{FILE[role]}"):
        keep = rd(f"{R}/{FILE[role]}"); before = len(res["faults"]); repair(R, role, [f"THE MANAGER OF THE WHOLE: {v.get('change', '')}"], tag="boss-fix"); r2 = check(R, ALL)
        if len(r2["faults"]) > before + 1: wr(f"{R}/{FILE[role]}", keep); info["boss_undone"] = True; r2 = check(R, ALL)
        res = r2
    info.update(final=len(res["faults"]), seconds=round(time.time() - t0)); wr(f"{R}/run.json", json.dumps(info, indent=1)); print(name, "done", info["first"], "final", len(res["faults"]), info["seconds"], "s", flush=True)

# ---------------- A: one Sonnet, one call a job ----------------
def alone(name, jm=None):
    R = f"{H}/{name}"; shutil.rmtree(R, ignore_errors=True); os.makedirs(f"{R}/roles"); os.makedirs(f"{R}/raw"); t0 = time.time()
    info = {"name": name, "jm": "alone", "first": {}, "first_faults": {}, "after": {}, "tries": {}, "looks": {}}
    sysA = "You make one job of a video by yourself. You have no tools. Answer with only what is asked, no words before or after.\n\n" + ORDER
    def blocks(t): return {m.group(1).strip(): m.group(2) for m in re.finditer(r"```file:([^\n`]+)\n(.*?)```", t or "", re.S)}
    def job(j, prompt, names, have, key=None):
        def put(t):
            for f, body in blocks(t).items():
                if f == "sheet.js": wr(f"{R}/sheet.js", body)
                elif f == "code.js": wr(f"{R}/roles/all.js", body)
                else:
                    n = next((n for n in FILE if FILE[n] == f), None)
                    if n: save(R, n, body)
        put(ask(R, f"alone:{j}", "sonnet", prompt, sysA))
        mine = lambda r: [x for x in r["faults"] if x["job"] in ([FAULTJOB[k] for k in have.split(",") if k == j] or [FAULTJOB[j]])]
        res = check(R, have, name=f"check-{j}.json"); info["first"][j] = len(mine(res)); info["first_faults"][j] = [f["type"] for f in mine(res)]
        for _ in (1, 2):
            if not mine(res): break
            info["tries"][j] = info["tries"].get(j, 1) + 1
            old = "".join(f"```file:{f}\n{rd(R + '/' + p)}```\n" for f, p in names if has(f"{R}/{p}"))
            put(ask(R, f"repair:{j}", "sonnet", prompt + "\n\nYour files as they are now:\n" + old + "The joined video was checked and these faults are in your files:\n- " + "\n- ".join(f"{f['type']}: {f['msg']}" for f in mine(res)[:12]) + "\nAnswer with only the files that must change, each whole, same block form.", sysA))
            res = check(R, have, name=f"check-{j}.json")
        info["after"][j] = len(mine(res))
    form = "Answer with each file as a block that starts with ```file:NAME and ends with ```."
    def names(*f): return [(x, x) for x in f]
    job("script", f"Write the idea and the script. {JOBS['lines']} {form} Files: script.txt", names("script.txt"), "script")
    job("direction", f"Mark the narrator's direction. {form} Files: pace.json ({JOBS['pace']}) pauses.json ({JOBS['pauses']}) stress.json ({JOBS['stress']})\n\n{arithmetic(R)}\n{script_block(R)}", names("pace.json", "pauses.json", "stress.json"), "script,direction")
    job("picture", f"Make the whole picture. {form} Three files.\nsheet.js: plain JavaScript that only assigns to the object S (already there): S.col = {{bg, ground, bank, bankDark, mia, people, money, paper, ink}} six-digit colours (bank = the bank building's own colour, a blue), plus any places you want to share.\n"
        f"beats.json: {JOBS['beats']}\ncode.js: the drawing for the kit of the card, everything in one file (bank, people, money, labels). {DRAW_RULES.replace('Answer with ONLY the JavaScript of your file. ', '').replace('(owner = your role)', '(all of them)')}\nYou must draw: the bank (group id \"bank\", biggest filled form S.col.bank), Mia (group id \"mia\"), the others (group id \"people\"), all from the start.\n\n{CARD}\n{script_block(R)}",
        [("sheet.js", "sheet.js"), ("beats.json", "beats.json"), ("code.js", "roles/all.js")], "script,direction,beats,picture")
    job("subs", f"Make the subtitle files. {form} Files: breaks.json ({JOBS['breaks']}) emph.json ({JOBS['emph']})\n\n{script_block(R)}", names("breaks.json", "emph.json"), "script,direction,subs")
    job("sound", f"Choose the sound. {form} Files: music.json ({JOBS['music']}) sfx.json ({JOBS['sfx']})\n\n{inputs(R, 'music')}\n\n{beats_text(R)}\nSOUND CARDS:\n{json.dumps(SHELF['sounds'])}", names("music.json", "sfx.json"), "script,direction,beats,sound")
    res = check(R, ALL); final_look(R, res, info)
    info.update(final=len(res["faults"]), seconds=round(time.time() - t0)); wr(f"{R}/run.json", json.dumps(info, indent=1)); print(name, "done", info["first"], "final", len(res["faults"]), info["seconds"], "s", flush=True)

# ---------------- E: the best idea after A to D ----------------
def code_subs(R):
    C, E, S = {}, {}, jl(R, "stress.json", {})
    for i, l in enumerate(lines_of(R), 1):
        pieces, cur = [], []
        ws = l.split()
        for k, w in enumerate(ws):
            cur.append(w); left = len(ws) - k - 1
            if (w[-1] in ",;:" and len(cur) >= 2 and left != 1) or (len(cur) >= 4 and left != 1) or len(cur) == 5: pieces.append(" ".join(cur)); cur = []
        if cur: pieces.append(" ".join(cur))
        C[i] = pieces; E[i] = S.get(str(i)) or ws[-1]
    wr(f"{R}/breaks.json", json.dumps(C, indent=1)); wr(f"{R}/emph.json", json.dumps(E, indent=1))
def code_pauses(R):
    """code, no model: a pause after every line, longer before a turn, scaled so the video is 60 s"""
    L = lines_of(R); P = jl(R, "pace.json", {}); speak = sum(nwords(l) / (2.6 * num(P, i, 1.0)) for i, l in enumerate(L, 1))
    base = [2.0 if i < len(L) and L[i].split()[0].lower() in ("but", "then", "now", "so") else 1.0 for i in range(1, len(L) + 1)]
    k = max(0.15, 60 - 0.3 - speak) / sum(base)
    wr(f"{R}/pauses.json", json.dumps({str(i): round(max(0.15, min(1.6, b * k)), 2) for i, b in enumerate(base, 1)}, indent=1))

E_TIME = (" CODE OWNS THE TIME: each group g.at({ id: \"ev_05\" }, ...) is shown and hidden by code from its word to the end of its last line, so draw your thing inside it with NO condition on t. "
    "Use ease(t, S.ev(\"ev_05\"), S.ev(\"ev_05\") + 0.6) only to move or grow it.")
def plan_ask(R):
    return ("You are the manager of the whole video. In ONE answer write the two things the four drawing roles work from. They are: " + "; ".join(f"{n}: {JOBS[n]}" for n in DRAWERS) +
        "\n\nBlock 1, ```file:sheet.js : " + SHEET_ASK.split("The sheet is")[1].replace("Say nothing about time. ", "Say nothing about time. S.col.bank is used by the bank building ONLY. ").replace("Answer with ONLY the JavaScript.", "") +
        "\nBlock 2, ```file:beats.json : " + JOBS["beats"].replace("\"what\": ", "\"until\": last line in which it stays, \"what\": ") +
        " For each event say in \"what\" where it is, how large (at least 250 points for the main thing of a sentence) and what it must make the viewer understand. Things that would lie on each other must not stay on screen together.\n\n" + script_block(R))

def make_e(name, jm=None):
    R = f"{H}/{name}"; shutil.rmtree(R, ignore_errors=True); os.makedirs(f"{R}/roles"); os.makedirs(f"{R}/raw"); t0 = time.time()
    info = {"name": name, "jm": "E", "first": {}, "first_faults": {}, "after": {}, "tries": {}, "looks": {}}
    wr(f"{R}/script.txt", "")
    t = ask(R, "boss:script", "sonnet", "You are the manager of the whole video. Write the script yourself. " + JOBS["lines"], effort="low"); save(R, "lines", t)
    res = check(R, "script"); info["first"]["script"] = len(res["faults"])
    if res["faults"]:
        info["tries"]["lines"] = 2
        save(R, "lines", ask(R, "boss:script-repair", "sonnet", "Your script:\n" + rd(f"{R}/script.txt") + "\nFaults code found:\n- " + "\n- ".join(f["msg"] for f in res["faults"]) + "\nAnswer with ONLY the whole corrected script, one sentence a line.", effort="low")); res = check(R, "script")
    info["after"]["script"] = len(res["faults"])
    with ThreadPoolExecutor(2) as pool: list(pool.map(lambda n: save(R, n, role_call(R, n)), ["pace", "stress"]))
    code_pauses(R); code_subs(R); res = check(R, "script,direction,subs")
    for n in ("pace", "stress"):
        fs_ = [f["msg"] for f in res["faults"] if f["role"] == n]
        if fs_: info["tries"][n] = 2; repair(R, n, fs_); code_pauses(R); code_subs(R)
    res = check(R, "script,direction,subs"); info["after"]["direction"] = len([f for f in res["faults"] if f["job"] == "direction"])
    def plan(extra):
        t = ask(R, "boss:plan", "sonnet", plan_ask(R) + extra, effort="low")
        for m in re.finditer(r"```file:([^\n`]+)\n(.*?)```", t or "", re.S):
            if m.group(1).strip() == "sheet.js": wr(f"{R}/sheet.js", m.group(2))
            else: save(R, "beats", m.group(2))
    plan(""); res = check(R, "script,direction,beats"); bad = job_faults(res, "beats"); info["first"]["beats"] = len(bad)
    if bad: plan("\n\nCode found faults in your first answer:\n- " + "\n- ".join(f["msg"] for f in bad)); res = check(R, "script,direction,beats"); info["tries"]["beats"] = 2
    info["after"]["beats"] = len(job_faults(res, "beats"))
    def draw_(n):
        prompt = f"YOUR ROLE: {n}. {JOBS[n]} {DRAW_RULES}{E_TIME}\n\n{inputs(R, n)}"
        save(R, n, ask(R, n, "haiku", prompt, draw_system(R)))
    def sound_(n): save(R, n, role_call(R, n))
    with ThreadPoolExecutor(6) as pool: list(pool.map(lambda f: f[0](f[1]), [(draw_, n) for n in DRAWERS] + [(sound_, "music"), (sound_, "sfx")]))
    res = check(R, ALL); info["first"]["picture"] = len(job_faults(res, "picture")); info["first_faults"]["picture"] = [f["type"] for f in job_faults(res, "picture")]
    for _ in (1, 2, 3):
        by = {}
        for f in res["faults"]:
            if f["role"] in FILE: by.setdefault(f["role"], []).append(f"{f['type']}: {f['msg']}")
        if not by: break
        for n in by: info["tries"][n] = info["tries"].get(n, 1) + 1
        with ThreadPoolExecutor(4) as pool: list(pool.map(lambda kv: repair(R, kv[0], kv[1] + ([E_TIME] if kv[0] in DRAWERS else [])), by.items()))
        res = check(R, ALL)
    v = final_look(R, res, info); role = v.get("role")
    if v.get("ok") is False and role in DRAWERS + ("music", "sfx"):
        keep = rd(f"{R}/{FILE[role]}"); before = len(res["faults"]); repair(R, role, [f"THE MANAGER OF THE WHOLE: {v.get('change', '')}", E_TIME], tag="boss-fix"); r2 = check(R, ALL)
        if len(r2["faults"]) > before + 1: wr(f"{R}/{FILE[role]}", keep); info["boss_undone"] = True; r2 = check(R, ALL)
        res = r2
    info.update(final=len(res["faults"]), seconds=round(time.time() - t0)); wr(f"{R}/run.json", json.dumps(info, indent=1)); print(name, "done", info["first"], "final", len(res["faults"]), info["seconds"], "s", flush=True)

# ---------------- the three fixes ----------------
NEW3 = "But that money sits in somebody's house, and nobody can pull it back today."
NOTES = {"fix1": f'The third sentence should say "{NEW3}" instead.', "fix2": "Make the bank red, not blue.", "fix3": "Slower in the middle."}
def key(f): return (f["job"], f["role"], f["type"], re.sub(r"\d+(\.\d+)?", "#", f["msg"]))
def newfaults(a, b, skip=("SCRIPT", "LENGTH")): old = {key(f) for f in a["faults"]}; return [f for f in b["faults"] if key(f) not in old and f["type"] not in skip]
def copy_run(src, dst):
    shutil.rmtree(dst, ignore_errors=True); shutil.copytree(src, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns("raw", "scratch", "ledger*", "fix*", "check*")); os.makedirs(f"{dst}/raw")
def money(R):
    if not has(f"{R}/ledger.jsonl"): return 0, 0, []
    rows = [json.loads(l) for l in open(f"{R}/ledger.jsonl", encoding="utf-8") if l.strip()]
    return len(rows), round(sum(r["dollars"] for r in rows), 4), [r["role"] for r in rows]
def moved(a, b):
    return sum(abs(x - y) > 0.05 for x, y in zip([w["s"] for w in a["words"]], [w["s"] for w in b["words"]]))
def red(rgb): return bool(rgb) and rgb[0] > 140 and rgb[0] > rgb[1] + 60 and rgb[0] > rgb[2] + 60

def merge_line(R, name, note):
    """the role gives only the new line's entry; code puts it in"""
    f = f"{R}/{FILE[name]}"; old = jl(R, FILE[name], {})
    t = role_call(R, name, "", f'\n\nONE LINE CHANGED. {note}\nYour entry for line 3 was {json.dumps(old.get("3"))}. Answer with ONLY JSON holding the new entry for line 3: {{"3": ...}}', f"fix:{name}")
    v = jsonin(t)
    if isinstance(v, dict) and "3" in v: old["3"] = v["3"]; wr(f, json.dumps(old, indent=1))

def drawer_fix(R, name, what):
    old = rd(f"{R}/roles/{name}.js")
    t = role_call(R, name, "", f"\n\n===== your file as it is now =====\n{old}\n===== end =====\n{what}\nChange only what this touches. If your file needs no change answer with the one word UNCHANGED, otherwise with your WHOLE corrected file.", f"fix:{name}")
    if t and t.strip()[:9].upper() != "UNCHANGED" and "function draw" in t: save(R, name, t); return True
    return False

def alone_fix(R, which, note, files):
    old = "".join(f"```file:{f}\n{rd(R + '/' + p)}```\n" for f, p in files if has(f"{R}/{p}"))
    t = ask(R, f"alone:{which}", "sonnet", f"Here are the files of a finished video.\n{old}\nA NOTE FROM THE USER: {note}\nChange only what the note touches. Word seconds are computed by code from script, pace and pauses; events are tied to words. Answer with ONLY the files that must change, each whole, as blocks starting ```file:NAME and ending ```.",
            "You make and fix a video by yourself. You have no tools.\n\n" + ORDER + "\n\n" + CARD)
    got = []
    for m in re.finditer(r"```file:([^\n`]+)\n(.*?)```", t or "", re.S):
        f, body = m.group(1).strip(), m.group(2)
        path = {"code.js": "roles/all.js"}.get(f, f); wr(f"{R}/{path}", body); got.append(f)
    return got
AFILES = [("script.txt", "script.txt"), ("pace.json", "pace.json"), ("pauses.json", "pauses.json"), ("stress.json", "stress.json"), ("sheet.js", "sheet.js"), ("beats.json", "beats.json"), ("code.js", "roles/all.js"), ("breaks.json", "breaks.json"), ("emph.json", "emph.json"), ("music.json", "music.json"), ("sfx.json", "sfx.json")]

def fix1(src, mode):
    R = f"{src}/fix1"; copy_run(src, R); before = check(R, ALL); T0 = jl(R, "times.json"); t0 = time.time(); info = {"looked": [], "changed": [], "named_by_code": []}
    if mode == "alone":
        info["changed"] = alone_fix(R, "fix1", NOTES["fix1"], AFILES); info["looked"] = ["the one Sonnet"]
    else:
        L = lines_of(R); was = L[2]; L[2] = NEW3; wr(f"{R}/script.txt", "\n".join(L) + "\n"); clock(R)
        said = f'Line 3 of the script was "{was}" and is now "{NEW3}".'; words = [re.sub(r"[^a-z0-9']", "", w.lower()) for w in NEW3.split()]
        named = [n for n in ("stress", "emph") if re.sub(r"[^a-z0-9']", "", str(jl(R, FILE[n], {}).get("3", "")).lower()) not in words] + ["breaks"]
        info["named_by_code"] = named + ["beats (events of line 3)"]
        if mode == "e": named = [n for n in named if n == "stress"]; info["named_by_code"] = named + ["beats (events of line 3)"]
        with ThreadPoolExecutor(3) as pool: list(pool.map(lambda n: merge_line(R, n, said), named))
        if mode == "e": code_pauses(R); code_subs(R)
        beats = jl(R, "beats.json", []); old3 = [e for e in beats if e["line"] == 3]
        t = role_call(R, "beats", "", f"\n\nONE LINE CHANGED. {said}\nThe events of line 3 were: {json.dumps(old3)}\nAnswer with ONLY a JSON list of the events of line 3 as they should be now (keep an id when the event stays; change its word to one of the new line).", "fix:beats")
        v = jsonin(t)
        if isinstance(v, list) and v:
            new3 = [dict(e, line=3) for e in v if isinstance(e, dict) and "id" in e]; at_ = next((i for i, e in enumerate(beats) if e["line"] >= 3), len(beats))
            beats = [e for e in beats if e["line"] != 3]; beats[at_:at_] = new3; wr(f"{R}/beats.json", json.dumps(beats, indent=1))
        else: new3 = old3
        o, n = {e["id"]: e for e in old3}, {e["id"]: e for e in new3}
        diff = {i for i in set(o) | set(n) if o.get(i, {}).get("what") != n.get(i, {}).get("what") or o.get(i, {}).get("owner") != n.get(i, {}).get("owner")}
        owners = sorted({(n.get(i) or o.get(i))["owner"] for i in diff} | {o[i]["owner"] for i in diff if i in o})
        owners = [x for x in owners if has(f"{R}/roles/{x}.js")]; info["named_by_code"] += [f"drawer {x}" for x in owners]
        what = said + f"\nThe events of line 3 were: {json.dumps(old3)}\nThey are now: {json.dumps(new3)}"
        with ThreadPoolExecutor(4) as pool: info["changed"] = [x for x, c in zip(owners, pool.map(lambda x: drawer_fix(R, x, what), owners)) if c]
        res = check(R, ALL); more = newfaults(before, res, ("SCRIPT",)); info["new_before_repair"] = [f"{f['role']}:{f['type']}" for f in more]
        by = {}
        for f in more:
            if f["role"] in FILE: by.setdefault(f["role"], []).append(f"{f['type']}: {f['msg']}")
        with ThreadPoolExecutor(4) as pool: list(pool.map(lambda kv: repair(R, kv[0], kv[1], tag="fix-repair"), by.items()))
    res = check(R, ALL); finish(R, info, before, res, T0, t0, ("SCRIPT",))

def fix3(src, mode):
    R = f"{src}/fix3"; copy_run(src, R); before = check(R, ALL); T0 = jl(R, "times.json"); t0 = time.time(); info = {"looked": [], "changed": [], "named_by_code": []}
    if mode == "alone": info["changed"] = alone_fix(R, "fix3", NOTES["fix3"], AFILES)
    else:
        t = role_call(R, "pace", "", f"\n\nA NOTE FROM THE USER: {NOTES['fix3']} Your file as it is now: {json.dumps(jl(R, 'pace.json'))}\nAnswer with your whole corrected file; change only the lines in the middle.", "fix:pace")
        save(R, "pace", t); info["named_by_code"] = ["pace"]; info["changed"] = ["pace"]
        if mode == "e": code_pauses(R)
        res = check(R, ALL, 75)
        if any(f["role"] == "music" for f in newfaults(before, res)): info["named_by_code"].append("music"); repair(R, "music", [f["msg"] for f in res["faults"] if f["role"] == "music"], tag="fix-repair")
    res = check(R, ALL, 75); finish(R, info, before, res, T0, t0)

def fix2(src, mode):
    R = f"{src}/fix2"; copy_run(src, R); before = check(R, ALL); T0 = jl(R, "times.json"); t0 = time.time(); info = {"looked": [], "changed": [], "named_by_code": []}
    sheet = rd(f"{R}/sheet.js")
    new, n = re.subn(r"""(\bbank["']?\s*[:=]\s*)(["'])#[0-9a-fA-F]{6}\2""", r"\1\2#c8453c\2", sheet)
    new, n2 = re.subn(r"""(\bbankDark["']?\s*[:=]\s*)(["'])#[0-9a-fA-F]{6}\2""", r"\1\2#8a2a25\2", new)
    wr(f"{R}/sheet.js", new); res = check(R, ALL)
    a, b = before["colours"], res["colours"]; others = [k for k in a if k != "bank" and a[k] != b.get(k)]
    info["code_only"] = {"places_changed": n + n2, "bank_red": red(b.get("bank")), "other_groups_changed_colour": others, "new_faults": len(newfaults(before, res))}
    if mode == "alone":
        copy_run(src, R); info["changed"] = alone_fix(R, "fix2", NOTES["fix2"], AFILES)
    elif not red(b.get("bank")): drawer_fix(R, "bank", "A NOTE FROM THE USER: " + NOTES["fix2"]); info["changed"] = ["bank"]
    res = check(R, ALL); info["bank_red_after"] = red(res["colours"].get("bank")); finish(R, info, before, res, T0, t0)

def finish(R, info, before, res, T0, t0, skip=("SCRIPT", "LENGTH")):
    calls, dollars, roles = money(R); T = jl(R, "times.json")
    info.update(calls=calls, dollars=dollars, seconds=round(time.time() - t0, 1), looked=roles, length=T["length"], words_that_moved=moved(T0, T),
                events_moved=sum(x.split(" line ")[0] is not None for x in []) , new_faults=[f"{f['role']}:{f['type']}:{f['msg'][:100]}" for f in newfaults(before, res, skip)], faults_before=len(before["faults"]), faults_after=len(res["faults"]))
    wr(f"{R}/fix.json", json.dumps(info, indent=1)); print(R.split("/", 2)[-1], "calls", calls, "$", dollars, info["seconds"], "s new faults", len(info["new_faults"]), flush=True)

if __name__ == "__main__" and sys.argv[1] == "fix":
    def gofix(a):
        name, mode = a.split(":"); src = f"{H}/{name}"
        for f in (fix1, fix2, fix3):
            try: f(src, mode)
            except BaseException:
                import traceback; print(a, f.__name__, traceback.format_exc(), flush=True)
    with ThreadPoolExecutor(4) as pool: list(pool.map(gofix, sys.argv[2:]))
elif __name__ == "__main__":
    def go(a):
        n, m = a.split(":")
        try: alone(n) if m == "alone" else make_e(n) if m == "e" else make(n, None if m == "none" else m)
        except Exception:
            import traceback; print(a, traceback.format_exc(), flush=True)
    with ThreadPoolExecutor(4) as pool: list(pool.map(go, sys.argv[2:]))
