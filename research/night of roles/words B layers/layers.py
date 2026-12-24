# WORDS ON SCREEN, cut in LAYERS. One Opus plan; Haiku tasks fill small tables tied to words; code builds the score.
#   python layers.py make RUN TIMES.json       plan, workers, reviewers, score.json, checks
#   python layers.py build RUN                 score.json again from the tables (no model)
#   python layers.py fix RUN NEWRUN "note"     a copy of RUN, only what the note touches changed
import sys, os, json, re, shutil, time, copy, statistics
HERE = os.path.dirname(os.path.relpath(__file__)) or "."
sys.path.insert(0, "tools"); sys.path.insert(0, "research/kinds by skill/words on screen/tool")
import role_run, kinetic
from concurrent.futures import ThreadPoolExecutor
plain = kinetic.plain; LITTLE = kinetic.LITTLE

# ---------- the sheet of the look (code owns every hex) ----------
SETS = {  # name: ground, text, accent, what it feels like
 "paper": ("#F3EEE2", "#16161A", "#D9301A", "calm printed page, cool cream, red pen"),
 "night": ("#12131A", "#F2EEE6", "#FF6A45", "dark, late, the cost, the past"),
 "blue":  ("#1E37D8", "#FFFFFF", "#FFD84A", "cool, bright, the plan, the method"),
 "green": ("#0E3B2E", "#F4EFD9", "#FFB52E", "deep, steady, growth"),
 "black": ("#0A0A0A", "#FFFFFF", "#FFC400", "hard, a warning"),
 "cream": ("#F9E7C8", "#3A1D10", "#C8431A", "WARM light, soft paper in evening sun"),
 "brown": ("#3B1C12", "#FFF1DC", "#FF9A3C", "WARM dark, lamp light"),
 "orange":("#B93A0B", "#FFF6E8", "#FFE08A", "WARM loud, energy"),
 "wine":  ("#6B1526", "#FFEFE2", "#FFB347", "WARM deep, serious")}
INS = ["pop", "rise", "drop", "slam", "left", "right", "stretch", "letters"]
ACTS = ["punch", "shake", "split", "repeat", "lean", "lift", "strike", "letters", "scatter", "fall"]
ENTERS = ["clear", "cut", "push", "zoom", "flood", "wipe"]
CATALOGUE = {
 "reader": "READER: picks the one word of a phrase that carries it (it becomes the giant coloured word) and says if a phrase is talk (quiet, smaller) or a moment (loud).",
 "layout": "LAYOUT: groups the words of a phrase into lines (code works out every size and place). Call only where the grouping matters; otherwise code groups them.",
 "colour": "COLOUR: chooses the ground colour set; call ONLY on the phrase where the look turns (and on phrase 1). The ground then stays until the next call.",
 "motion": "MOTION: how the phrase arrives (cut, push, zoom into, flood, wipe), how its key word comes in, and one act that shows the meaning (split, shake, repeat, scatter, lean...). Call where movement says something.",
 "shapes": "SHAPES: one simple figure or mark tied to a word of the phrase: underline, box, strike, ring, a filling bar, a field of dots, a running number, a pile of pages. Call for at most a third of the phrases; only where a figure tells something the words do not."}
PIECES = {
 "night_sky": "a crescent moon among stars (night); on the 2nd word it is struck out",
 "pages": "a heap of pages growing up to a ceiling line; or (piles 2-3) the heap splits into smaller named heaps",
 "book": "an open book; its lines can blur; it can close, and open again",
 "leak": "a full jar that leaks, the level sinks (something lost, forgotten)",
 "cards": "2 or 3 cards with a short word on each (examples, items of a list)",
 "days": "calendar squares ticked one by one, named (now, later, spread over days)",
 "blocks": "named blocks at TRUE height side by side (compare amounts: 37 against 47)",
 "split_up": "one big block breaks into small ones spread along a line (all at once against spread out)",
 "sunrise": "a sun rises over the horizon (a new day, tomorrow, later)",
 "paper": "one sheet (a list, an exam, a study) with a title and a big mark: ? , check, cross or a number",
 "again": "a ring arrow goes round (once more, come back, repeat)",
 "many": "hundreds of small sheets fly together into a field (a great many studies, people, things)"}
CATALOGUE["picture"] = "PICTURE: a small DRAWN thing beside the words that ACTS what is said, with names written on it, and changes on the words you say. Only these exist: " + "; ".join(f"{k} = {v}" for k, v in PIECES.items()) + ". This is what the owner likes most: call it on MOST phrases (two of every three or more). Name the piece, its names/values, and on which spoken word it does what."
TASKS = {"reader": ["key", "volume"], "layout": ["lines"], "colour": ["ground"], "motion": ["enter", "act"], "shapes": ["figure"], "picture": ["pick"]}

def jdump(x, f): json.dump(x, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def jload(f): return json.load(open(f, encoding="utf-8"))
def parse(t):
    t = t.strip(); a = min([i for i in (t.find("{"), t.find("[")) if i >= 0] or [0]); d, _ = json.JSONDecoder().raw_decode(t[a:]); return d

# ---------- units: code cuts the script where a screen could safely end ----------
def units(W):
    U, cur = [], []
    for i, w in enumerate(W):
        cur.append(i); nxt = W[i + 1] if i + 1 < len(W) else None
        if nxt is None or (re.search(r"[.!?:,;]$", w["w"]) and nxt["s"] - w["s"] >= .4 and nxt["s"] - W[cur[0]]["s"] >= .6): U.append(cur); cur = []
    return U
def text(W, ids): return " ".join(W[i]["w"] for i in ids)

def doubles(F):
    """frame by frame: the same word twice at one moment, and words of the phrase before still lying under the new ones"""
    kit = kinetic.Kit(F.look, .1); found = {}
    def seen(x, f):
        out = []
        for t in x.things:
            if t.kind != "word": continue
            z = F.state(t, f, kit)
            if z and z["alpha"] > .25: out.append((t, z))
        return out
    for i, x in enumerate(F.screens):
        for t in x.things:
            if any(a["do"] == "repeat" for a in getattr(t, "fx", [])): found[x.n] = f"screen {x.n}: '{t.text}' stands there twice (copies of it)"
        how = x.enter["how"]
        if not i or how not in ("clear", "push"): continue
        for f in range(x.t0, x.t0 + x.enter["over"]):
            q = (f - x.t0) / x.enter["over"]; fade = 1 - min(1, 2 * q) if how == "clear" else 1
            old = seen(F.screens[i - 1], f) if fade > .25 else []
            for n in [t for t in x.things if t.kind == "space" and t.id == "pic"] if how == "clear" else []:        # a drawing appearing over words still fading
                for o, y in old:
                    if abs(n.x - y["x"]) < (n.w + o.w) / 2 - 12 and abs(n.y - y["y"]) < (n.h + o.h) / 2 - 12: found.setdefault(x.n, f"screen {x.n}: '{o.text}' of the phrase before is left over under the drawing (frame {f})")
            for n, z in seen(x, f):
                for o, y in old:
                    same = kinetic.plain(o.text0) == kinetic.plain(n.text0) and n.carried is None
                    over = how == "clear" and abs(z["x"] - y["x"]) < (n.w + o.w) / 2 - 12 and abs(z["y"] - y["y"]) < (n.h + o.h) / 2 - 12
                    if same: found[x.n] = f"screen {x.n}: the same word '{n.text}' twice at one moment (frame {f})"
                    elif over: found.setdefault(x.n, f"screen {x.n}: '{o.text}' of the phrase before is left over under '{n.text}' (frame {f})")
    return list(found.values())

class Run:
    def __init__(s, name, times=None):
        s.dir = f"{HERE}/runs/{name}"; os.makedirs(s.dir, exist_ok=True)
        if times: jdump({"times": os.path.relpath(times, s.dir).replace("\\", "/")}, f"{s.dir}/meta.json")
        s.times_file = os.path.join(s.dir, jload(f"{s.dir}/meta.json")["times"]); s.T = jload(s.times_file); s.W = s.T["words"]; s.U = units(s.W)
    def ask(s, role, model, msg, name=None, **k):
        r = role_run.call(s.dir, role, model, msg, f"{s.dir}/{name or role}.txt", timeout=400, **k)
        if not r["ok"]: raise SystemExit(f"{role}: {r['error']}")
        return r["text"]

    # ---------- 1. the orchestrator ----------
    def plan(s, model="opus", sheet=None, compact=False, role="opus_plan"):
        U = "\n".join(f"{i+1}. {text(s.W, u)}   (starts {s.W[u[0]]['s']:.1f} s)" for i, u in enumerate(s.U))
        msg = f"""You direct a "words on screen" short: upright, the narrator's words ARE the picture, with a few simple shapes. You do this ONCE; small cheap workers then carry out your lines, and code works out every size, place and second.
THE SCRIPT, already cut into units (the voice pauses after each):
{U}

THE AGENTS you may call (one line each). An agent you do not call for a phrase costs nothing and code does the plain thing there:
{chr(10).join('- ' + v for v in CATALOGUE.values())}

DO THIS
1. Make PHRASES (screens) by joining units in order. A screen is one thought, 2 to 9 words; a long sentence may stay one screen. Every unit once. Aim for 1.3 to 3.5 seconds a screen.
2. Pick the story's hero word and its 3 or 4 turns of look. The first screen's look should come back at the end.
3. For each phrase give, per agent you call, one or two CHECKABLE lines in plain words (a reviewer must be able to say yes or no): name the word, name the thing. Call reader on every phrase that has a key word (most of them). Call motion on 8 to 14 phrases, picture on two thirds of the phrases or more, shapes on 2 to 4, colour only where the look turns.
4. For each phrase the handover from the one before: "ground": "same" or "changes"; "move": how the change should feel (a hit, a next step, a dive into it, calm).
The picture is WORDS PLUS SMALL DRAWINGS THAT ACT THE SENTENCE (call the PICTURE agent); type alone is not enough. A figure from SHAPES only where no drawing fits (never both on one phrase). Give away nothing before it is said.

ANSWER with only this JSON:
{{"hero":"word","phrases":[{{"units":[1],"why":"four words","call":{{"reader":["..."],"motion":["..."]}},"handover":{{"ground":"same","move":"calm"}}}}]}}"""
        if sheet:                                                              # a cheaper planner from the rules Opus wrote once
            head, tail = msg.split("THE SCRIPT, already cut", 1); script, rest = tail.split("THE AGENTS you may call", 1); agents, rest = rest.split("DO THIS", 1)
            msg = head.replace("You do this ONCE", "You plan this video by the RULES SHEET below") + "THE RULES SHEET (written by the head director for this kind; follow it):\n" + sheet + "\n\nTHE SCRIPT, already cut" + script + "THE AGENTS you may call" + agents + "DO THIS" + rest
        if compact:
            msg = msg.split("ANSWER with only this JSON")[0] + """ANSWER with ONLY short lines, no JSON, no other text. First line: hero=WORD
Then one line per phrase: units|why left out|agent:instruction;agent:instruction|g=s or c
Agents as R L C M S P (reader, layout, colour, motion, shapes, picture). Instructions in telegram style, codes not sentences (R:night,loud  P:night_sky night on night  M:cut,slam,split@stack  C:dark warm-key, returns at end). Example line, do not copy its content: 3+4|R:sugar;P:blocks 'tea'/'cola' 5/11 on cola;M:push|c"""
        text_ = s.ask(role, model, msg)
        if compact:
            names = dict(zip("RLCMSP", "reader layout colour motion shapes picture".split())); d = {"phrases": []}
            for ln in text_.strip().splitlines():
                if ln.startswith("hero="): d["hero"] = ln[5:]; continue
                f = ln.split("|")
                if len(f) < 2 or not re.match(r"[\d+ ,-]+$", f[0]): continue
                nums = [int(x) for x in re.findall(r"\d+", f[0])]; call = {}
                for part in f[1].split(";"):
                    k, _, v = part.strip().partition(":")
                    if k in names and v: call.setdefault(names[k], []).append(v)
                d["phrases"].append({"units": nums, "call": call, "handover": {"ground": "changes" if f[-1].strip().endswith("c") else "same"}})
        else: d = parse(text_)
        # code: every unit once, in order
        got, P = 0, []
        for p in d["phrases"]:
            us = [u for u in p["units"] if u > got]
            if not us: continue
            us = list(range(got + 1, max(us) + 1)); got = us[-1]; p["units"] = us; P.append(p)
        if got < len(s.U): P.append({"units": list(range(got + 1, len(s.U) + 1)), "call": {}, "handover": {}})
        d["phrases"] = P; jdump(d, f"{s.dir}/plan.json")
    def phrases(s):
        P = jload(f"{s.dir}/plan.json")["phrases"]
        for n, p in enumerate(P, 1): p["n"] = n; p["ids"] = [i for u in p["units"] for i in s.U[u - 1]]; p["text"] = text(s.W, p["ids"])
        return P

    # ---------- 2. the small tasks ----------
    def order(s, task, P, only=None):
        agent = task.split(".")[0]; who = [p for p in P if agent in p.get("call", {}) and (only is None or p["n"] in only)]
        head = {
 "reader.key": 'For each phrase below give the ONE word that carries it (it will be drawn giant and coloured). Copy the word letter for letter from the phrase. Prefer: not, never, numbers, the surprising noun or verb. Never a little word like the, a, of, it.',
 "reader.volume": 'For each phrase below say "quiet" (talk, a tired or small moment: letters stay medium) or "loud" (a moment: letters fill the picture). Most phrases are loud; quiet at most 4 in the whole video.',
 "layout.lines": 'For each phrase below group its words into lines, top to bottom. Every word once, in order, letter for letter. 1 or 2 words a line (3 only if they are tiny words). 2 to 4 lines best. A little word (a, the, of, to, it, he, is) never stands alone: it goes on the line of the next word. Never part a number from its noun. Value: a list of lines, each a string.',
 "colour.ground": 'Choose the ground colour set for each phrase below; the ground then stays until the next phrase listed. Sets (name: what it feels like): ' + "; ".join(f"{k}: {v[3]}" for k, v in SETS.items()) + '. Neighbouring entries must differ. When the script comes home at the end, take the same set as the first phrase.',
 "motion.enter": 'For each phrase below choose how it ARRIVES: ' + ", ".join(ENTERS) + '. clear = calm (old words fade); cut = a hit or a contradiction; push = the next step (add "up", "left" or "right": "push left"); zoom = dive into the story; flood = a new colour takes everything; wipe = a sweep. Do not use the same one (other than cut or clear) twice in the list.',
 "motion.act": 'For each phrase below give how its key word comes in and at most one act. "in": one of ' + ", ".join(INS) + ' - never the same "in" as the entry before. "do": "" or one of punch (a beat), shake (trouble), split (cut apart), repeat (copies, blur, many), lean (gives way), lift (rises), strike (denied), letters (spelled out), scatter (flies apart, forgotten), fall (drops). "of": the word of the phrase it acts on, copied letter for letter. Value: {"in":"slam","do":"split","of":"stack."}',
 "shapes.figure": 'For each phrase below give ONE figure or mark; only these exist. {"kind":"underline"|"box"|"strike"|"ring","of":WORD}  {"kind":"bar","from":0-1,"to":0-1,"at":WORD}  {"kind":"dots","n":24,"lit":8,"at":WORD,"until":WORD}  {"kind":"count","from":0,"to":NUMBER,"at":WORD,"until":WORD}  {"kind":"pile","n":3-7,"at":WORD} (a heap of pages growing). WORD is copied letter for letter from that phrase. A number said in the script is the only number you may show. Do what the director line asks. If the line asks for nothing these can do: {"kind":"none"}.',
 "picture.pick": 'For each phrase below set up the ONE drawing the director asks for. Pieces: ' + '; '.join(f'{k} = {v}' for k, v in PIECES.items()) + '. Value: {"piece":NAME,"labels":[short names, 1 or 2 words each, from the director line or the script],"on":[words copied letter for letter from the phrase, in the order the piece changes],"where":"top" or "bottom"}. Settings only where the piece needs them: pages "piles":2; book "blur":true / "close":true / "reopen":true; days "n":3,"fill":2; blocks "values":[37,47],"percent":true; paper "mark":"?"|"check"|"cross"|"1885". night_sky strikes only if a 2nd word is given. Do not use the same "where" three times running.'}[task]
        body = "\n".join(f"{p['n']}. \"{p['text']}\"  -- director: {' / '.join(p['call'][agent])}" for p in who)
        return who, f"You are one small worker in the {agent.upper()} agent of a words-on-screen video.\n{head}\n\nPHRASES (number, words, the director's line):\n{body}\n\nCheck every entry against the director's line and the rules before you answer. ANSWER with only one JSON object: keys are the phrase numbers as strings, one entry for EVERY phrase listed."

    def work(s, P, tasks=None):
        def one(task):
            who, msg = s.order(task, P)
            if not who: return
            for k in (1, 2):
                try: d = parse(s.ask(task, "haiku", msg, effort="low")); assert isinstance(d, dict); break
                except Exception: d = {}
            jdump(d, f"{s.dir}/{task}.json")
        with ThreadPoolExecutor(6) as ex: list(ex.map(one, tasks or [f"{a}.{t}" for a in TASKS for t in TASKS[a]]))
    def table(s, task): f = f"{s.dir}/{task}.json"; return jload(f) if os.path.exists(f) else {}

    # ---------- 3. a reviewer inside each agent ----------
    def review(s, P):
        def one(agent):
            who = [p for p in P if agent in p.get("call", {})]
            if not who: return
            rows = "\n".join(f"{p['n']}. words \"{p['text']}\" | lines to meet: {' / '.join(p['call'][agent])} | worker's entry: " + json.dumps({t: s.table(f"{agent}.{t}").get(str(p['n'])) for t in TASKS[agent]}, ensure_ascii=False) for p in who)
            msg = f"You review the {agent.upper()} agent. {CATALOGUE[agent]}\nFor each phrase say whether the worker's entry meets the director's lines. Only report a CLEAR failure of a line that this agent can carry out (colours, sizes, places and timing are done by code; ignore what another agent does). Sets of colour: {', '.join(SETS)}.\n{rows}\n\nANSWER with only JSON: {{\"faults\":[{{\"phrase\":3,\"task\":\"{TASKS[agent][0]}\",\"what\":\"what to change\"}}]}} or {{\"faults\":[]}}."
            try: F = [f for f in parse(s.ask(f"{agent}.review", "haiku", msg, effort="low"))["faults"] if f.get("task") in TASKS[agent]]
            except Exception: F = []
            jdump(F, f"{s.dir}/{agent}.faults.json")
            for t in TASKS[agent]:
                mine = {int(f["phrase"]): f["what"] for f in F if f["task"] == t and str(f.get("phrase", "")).isdigit()}
                if not mine: continue
                _, m = s.order(f"{agent}.{t}", P, only=set(mine))
                old = s.table(f"{agent}.{t}")
                m += "\n\nYour earlier entries and what the reviewer found wrong:\n" + "\n".join(f"{n}: {json.dumps(old.get(str(n)), ensure_ascii=False)} -- {w}" for n, w in mine.items())
                try: new = parse(s.ask(f"{agent}.{t}.again", "haiku", m, effort="low")); old.update({k: v for k, v in new.items() if k.isdigit() and int(k) in mine}); jdump(old, f"{s.dir}/{agent}.{t}.json")
                except Exception: pass
        with ThreadPoolExecutor(5) as ex: list(ex.map(one, TASKS))

    # ---------- 4. code: tables -> score ----------
    def build(s):
        P = s.phrases(); W = s.W; said = []; screens = []; ground = "paper"; prev_enter = ""
        T = {t: s.table(t) for a in TASKS for t in (f"{a}.{x}" for x in TASKS[a])}
        def get(t, p): return T[t].get(str(p["n"])) if t.split(".")[0] in p.get("call", {}) else None
        for i, p in enumerate(P):
            n = p["n"]; raw = [W[j]["w"] for j in p["ids"]]; pl = [plain(w) for w in raw]
            def find(word, dflt=None):
                w = plain(str(word or "")); return pl.index(w) if w in pl else dflt
            g = get("colour.ground", p); was = ground; ground = g if g in SETS else ground
            if ground != was and i and sum((a - b) ** 2 for a, b in zip(kinetic.rgb(SETS[ground][0]), kinetic.rgb(SETS[was][0]))) < 45 ** 2:   # a turn must be SEEN
                ground = next(c for c in ("blue", "green", "orange", "black") if c != was and c not in [v for v in (get("colour.ground", q) for q in P) if v])
            key = find(get("reader.key", p))
            if key is not None and pl[key] in LITTLE: key = None
            vol = get("reader.volume", p) == "quiet"
            # lines: the worker's grouping if it holds exactly these words, else code's
            L = get("layout.lines", p); groups = None
            if isinstance(L, list):
                flat = [plain(w) for l in L for w in str(l).split() if plain(w)]
                if flat == pl:
                    groups, k = [], 0
                    for l in L:
                        c = len([w for w in str(l).split() if plain(w)]); 
                        if c: groups.append(list(range(k, k + c))); k += c
            if groups is None:
                groups, cur = [], []
                for k, w in enumerate(pl):
                    cur.append(k)
                    if w not in LITTLE or k == len(pl) - 1: groups.append(cur); cur = []
                merged = []
                for gr in groups:
                    if merged and len(merged[-1]) + len(gr) <= 2 and sum(len(raw[k]) for k in merged[-1] + gr) <= 10: merged[-1] += gr
                    else: merged.append(gr)
                groups = merged
            # code: the key word on its own line (with only little words before it), no line too long
            out = []
            for gr in groups:
                if key in gr and len(gr) > 1:
                    a = gr[:gr.index(key)]; b = gr[gr.index(key) + 1:]
                    keep = [key]
                    if a and all(pl[k] in LITTLE for k in a) and len(raw[key]) <= 5: keep, a = a + [key], []
                    out += [x for x in (a, keep, b) if x]
                elif len(gr) > 1 and len(" ".join(raw[k] for k in gr)) > 14:
                    h = len(gr) // 2 or 1; out += [gr[:h], gr[h:]]
                else: out.append(gr)
            # a lone little word joins its neighbour
            j = 0
            while j < len(out):
                if len(out) > 1 and len(out[j]) == 1 and pl[out[j][0]] in LITTLE and out[j][0] != key:
                    if j + 1 < len(out) and key not in out[j + 1]: out[j + 1] = out[j] + out[j + 1]; del out[j]; continue
                    if j and key not in out[j - 1]: out[j - 1] += out[j]; del out[j]; continue
                j += 1
            groups = out
            bg, tx, ac, _ = SETS[ground]
            fig = get("shapes.figure", p); fig = fig if isinstance(fig, dict) else {}
            act = get("motion.act", p); act = act if isinstance(act, dict) else {}
            lines, lineof = [], {}
            for li, gr in enumerate(groups):
                toks = []
                for k in gr:
                    w = raw[k]; m = re.fullmatch(r"(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)-(one|two|three|four|five|six|seven|eight|nine)(\W*)", w, re.I)
                    if m and "eighteen" not in pl: w = f"{m[1]}-{m[2]}:={('twenty thirty forty fifty sixty seventy eighty ninety'.split().index(m[1].lower()) + 2) * 10 + 'one two three four five six seven eight nine'.split().index(m[2].lower()) + 1}{m[3]}"
                    toks.append(f"*{w}*" if k == key else w); lineof[k] = li
                line = {"say": " ".join(toks), "colour": ac if key in gr else tx}
                lines.append(line)
            q = {"poster": True, "ground": bg, "text": tx, "lines": lines, "gap": 40}
            pic = get("picture.pick", p)
            if not (isinstance(pic, dict) and pic.get("piece") in PIECES): pic = None
            if pic:
                pic = dict(pic); on = []
                for w in pic.get("on", []):
                    k2 = find(w)
                    if k2 is not None: on.append(raw[k2])
                pic["on"] = on; pic["labels"] = [v for v in pic.get("labels", []) if not re.fullmatch(r"\d", str(v))]; pic["accent"] = ac; fig = {}                     # one drawn thing a screen
                while len(lines) > 3:                                              # three lines at most above or under a drawing
                    j = min(range(len(lines) - 1), key=lambda j: len(lines[j]["say"]) + len(lines[j + 1]["say"]))
                    if "*" in lines[j]["say"] or "*" in lines[j + 1]["say"]:
                        free = [i2 for i2 in range(len(lines) - 1) if "*" not in lines[i2]["say"] + lines[i2 + 1]["say"]]
                        if not free: break
                        j = min(free, key=lambda j: len(lines[j]["say"]) + len(lines[j + 1]["say"]))
                    lines[j]["say"] += " " + lines[j + 1]["say"]; del lines[j + 1]
                    lineof = {}; c2 = 0
                    for li, l in enumerate(lines):
                        for _ in l["say"].split(): lineof[c2] = li; c2 += 1
                row = {"row": "space", "h": 540, "at": raw[0], "id": "pic"}
                if pic.get("where") == "top": lines.insert(0, row); lineof = {a: b + 1 for a, b in lineof.items()}
                else: lines.append(row)
                q.update(paint="picture", note=pic)
            if vol and not pic: q["zone"] = [190, 520, 890, 1240]
            # ---- shapes: placed by code, tied to words
            kind = fig.get("kind"); at = find(fig.get("at"), 0); atw = raw[at]
            if kind in ("underline", "box", "strike", "ring"):
                t = find(fig.get("of"), key)
                if t is not None:
                    if kind == "ring" and len(groups) > 1: kind = "underline"
                    if kind == "box":
                        li = lineof[t]; lines[li]["colour"] = bg; mk = {"do": "box", "of": raw[t], "colour": ac if t == key else tx, "pad": 14}
                        if len(groups[li]) > 1: lines[li]["colour"] = tx; mk = {"do": "underline", "of": raw[t], "colour": ac, "thick": 20, "pad": 8}
                    else: mk = {"do": kind, "of": raw[t], "colour": tx if (kind == "strike" and t == key) else ac, "thick": 24 if kind == "strike" else 20, "pad": 8, "at": f"{raw[t]}+4"}
                    q["marks"] = [mk]
            elif kind == "bar": lines.append({"row": "bar", "from": float(fig.get("from", 0)), "to": float(fig.get("to", 1)), "h": 100, "at": atw, "over": 16, "colour": ac})
            elif kind == "dots":
                nn = max(4, min(120, int(fig.get("n", 24)))); u = find(fig.get("until"), len(raw) - 1)
                lines.append({"row": "dots", "n": nn, "lit": max(0, min(nn, int(fig.get("lit", nn // 3)))), "cols": 8 if nn <= 40 else 20, "h": 250, "at": atw, "until": raw[u], "colour": ac})
            elif kind == "count":
                u = find(fig.get("until"), len(raw) - 1); lines.append({"row": "count", "from": float(fig.get("from", 0)), "to": float(fig.get("to", 10)), "h": 260, "at": atw, "until": raw[u], "colour": ac, "format": "{:.0f}" if 1000 <= float(fig.get("to", 10)) <= 2100 else "{:,.0f}"})
            elif kind == "pile":
                nn = max(3, min(7, int(fig.get("n", 5)))); rest = list(range(at, len(raw)))
                for k in range(nn):
                    w = rest[min(len(rest) - 1, k * len(rest) // nn)]; lines.append({"row": "bar", "from": 0, "to": 1, "h": 36, "over": 5, "at": f"{raw[w]}+{3 * (k % 2)}", "colour": ac if k == 0 else tx, "gap": 14})
            # ---- motion
            e = str(get("motion.enter", p) or "clear").split(); how = e[0] if e and e[0] in ENTERS else "clear"; to = e[1] if len(e) > 1 and e[1] in ("up", "down", "left", "right") else "up"
            pause = W[p["ids"][0]]["s"] - W[p["ids"][0] - 1]["e"] if p["ids"][0] else 0
            if how == "zoom": how = "push"                                              # seen in stills: half way through a zoom the screen is one huge blurred letter
            if i == 0: how = "cut"
            if how in ("push", "zoom", "flood", "wipe") and pause < .18: how = "cut"
            if how == prev_enter and how not in ("cut", "clear"): how = "cut"
            if how == "clear" and was != ground: how = "cut"
            prev_enter = how
            q["enter"] = {"how": how, "to": to} if how in ("push", "wipe") else how
            if how in ("zoom", "flood") and i: q["enter"] = {"how": how}
            # how the key word comes, never the same twice in a row
            auto = lambda n: ["pop", "rise", "slam", "drop", "stretch", "left", "right"][n % 7]
            inn = act.get("in") if act.get("in") in INS else auto(n)
            before = (T["motion.act"].get(str(n - 1)) or {}); before = before.get("in") if isinstance(before, dict) else None
            if inn == (before or auto(n - 1)): inn = INS[(INS.index(inn) + 3) % len(INS)]                  # depends only on the neighbour, so a fix stays where it is
            if not vol and how != "push" and i: lines[lineof.get(key if key is not None else 0)]["in"] = inn
            do = act.get("do"); of = find(act.get("of"), key)
            if do in ACTS and of is not None:
                wi = W[p["ids"][of]]; nxt = W[p["ids"][-1] + 1]["s"] if p["ids"][-1] + 1 < len(W) else s.T["length"]
                room = int((nxt - wi["s"]) * 30) - 6
                if do == "scatter" and (of == key or room < 45): do = "repeat"                  # the word that carries the line is never taken away
                if do == "fall" and (of == key or room < 45): do = "lean"
                a = {"do": do, "of": raw[of], "at": f"{raw[of]}+{min(8, max(0, room - 14))}"}
                if do == "repeat": a.update(n=3, dy=20, over=8)
                if do in ("fall", "scatter"): a["at"] = f"{raw[of]}+{max(8, room - 24)}"
                if do == "lift": a["dy"] = -40
                if do == "lean": a["turn"] = -6
                if do == "letters": a["at"] = raw[of]
                if not (do == "strike" and any(m["do"] == "strike" for m in q.get("marks", []))): q["acts"] = [a]
            screens.append(q)
        colours = {"paper": "#F3EEE2", "ink": "#16161A", "accent": "#D9301A"}
        score = {"title": "words, layers", "times": jload(f"{s.dir}/meta.json")["times"], "code": os.path.relpath(f"{HERE}/pictures.py", s.dir).replace("\\", "/"), "look": {"font": "impact", "colours": colours, "ground": "#F3EEE2", "text": "ink"}, "screens": screens}
        jdump(score, f"{s.dir}/score.json"); return score

    # ---------- 5. checks across layers, and code's own repairs ----------
    def check(s, repair=True):
        sc = jload(f"{s.dir}/score.json")
        for k in range(5):
            F = kinetic.Film(f"{s.dir}/score.json"); bad, tell = F.check(); kit = kinetic.Kit(F.look, .1); cross = []
            for x in F.screens:
                e = x.t1 - 1
                for m in x.marks:                                              # a mark against every OTHER word
                    for t in m["T"]:
                        h = t.h; y0, y1 = (t.y + h / 2 + 2, t.y + h / 2 + 30) if m["do"] == "underline" else (t.y - h / 2 - 14, t.y + h / 2 + 14)
                        for o in x.things:
                            if o.kind == "word" and o not in m["T"] and min(y1, o.y + o.h / 2) - max(y0, o.y - o.h / 2) > 6 and min(t.x + t.w / 2, o.x + o.w / 2) - max(t.x - t.w / 2, o.x - o.w / 2) > 6: cross.append(f"screen {x.n}: the {m['do']} of '{t.text}' touches '{o.text}'")
            cross += doubles(F)
            size = [max(t.h for t in x.things if t.kind == "word") for x in F.screens]
            for x, h in zip(F.screens, size):
                if h < 170 and "zone" not in x.q: cross.append(f"screen {x.n}: its largest word is only {h:.0f} points tall")
            if not repair or not (bad or cross) or k == 4: break
            touched = set()
            for line in bad + cross:
                m = re.match(r"screen (\d+)", line)
                if not m: continue
                i = int(m[1]) - 1; q = sc["screens"][i]
                if i in touched: continue
                touched.add(i)
                if "twice" in line and "copies" in line: q["acts"] = [{**a, "do": "punch"} for a in q.get("acts", [])]; [a.pop(k, None) for a in q["acts"] for k in ("n", "dy", "over")]
                elif "twice" in line or "left over" in line: q["enter"] = "cut"
                elif "is gone" in line and i + 1 < len(sc["screens"]): sc["screens"][i + 1]["enter"] = "cut"
                elif q.get("acts") and ("edge" in line or "lie on" in line or "act" in line): q.pop("acts")
                elif "touches" in line: q["gap"] = q.get("gap", 40) + 24
                elif q.get("enter") not in (None, "cut", "clear") and "comes" in line: q["enter"] = "cut"
                elif "lie on" in line or "edge" in line: q.pop("acts", None); q.pop("marks", None); q["gap"] = 56
                elif "tall" in line:
                    nl = []
                    for l in q["lines"]:
                        if "say" in l and len(l["say"].split()) > 1: nl += [{**l, "say": w} for w in l["say"].split()]
                        else: nl.append(l)
                    q["lines"] = nl
            jdump(sc, f"{s.dir}/score.json")
        jdump({"wrong": bad, "cross": cross, "notes": tell}, f"{s.dir}/checks.json"); return bad, cross

def cost(run):
    rows = [json.loads(l) for l in open(f"{run.dir}/ledger.jsonl", encoding="utf-8")]; seat = {}
    for r in rows: d = seat.setdefault(r["role"], [0, 0, 0]); d[0] += 1; d[1] += r["dollars"]; d[2] += r["seconds"]
    total = sum(r["dollars"] for r in rows); sec = run.T["length"]
    out = [f"{k:<24}{v[0]:>2} calls ${v[1]:.4f} {v[2]:6.1f}s" for k, v in seat.items()]
    out.append(f"TOTAL ${total:.4f}  = ${total / sec * 60:.4f} per video minute ({sec:.1f} s video); clock {max(r['start'] + r['seconds'] for r in rows) - min(r['start'] for r in rows):.0f} s")
    return "\n".join(out)

def make(name, times, model="opus", sheet=None, compact=False):
    t = time.time(); r = Run(name, times); None if os.path.exists(f"{r.dir}/plan.json") else r.plan(model, open(sheet, encoding="utf-8").read() if sheet else None, compact, f"{model}_plan"); P = r.phrases(); r.work(P); r.review(P); r.build(); bad, cross = r.check()
    print("\n".join(bad + cross) or "code found none of what it looks for"); print(cost(r)); print(f"wall {time.time() - t:.0f} s")

def sheet(run, out):
    """Opus writes ONCE, from its plan of one video, the rules for planning this kind"""
    r = Run(run); plan = open(f"{r.dir}/plan.json", encoding="utf-8").read()
    msg = f"""You directed a "words on screen" short. Below are the agents and the plan you made. Write ONCE the RULES SHEET from which a much cheaper model will plan every later video of this kind (another subject, other words) as well as you did. At most 55 short lines: how to cut phrases and how long; how to pick the hero and the turns of look; when to call each agent and how often; for the PICTURE agent, which sort of sentence gets which drawing (amounts, losses, time, lists, denial, comparison, the ending) and what to do when none fits; how to write a checkable line; what never to do. Say what each rule MEANS to achieve where it is not obvious. Do not quote this video's words except as one short example.
THE AGENTS:
""" + "\n".join("- " + v for v in CATALOGUE.values()) + "\n\nTHE PLAN YOU MADE:\n" + plan + "\n\nAnswer with only the sheet."
    t = r.ask("opus_sheet", "opus", msg, name="opus_sheet"); open(out, "w", encoding="utf-8", newline="\n").write(t); print(len(t), "characters")

def fix(old, new, note):
    t = time.time(); o = Run(old); os.makedirs(f"{HERE}/runs/{new}", exist_ok=True)
    for f in os.listdir(o.dir):
        if f.endswith(".json"): shutil.copy(f"{o.dir}/{f}", f"{HERE}/runs/{new}/{f}")
    r = Run(new); P = r.phrases()
    lst = "\n".join(f"{p['n']}. \"{p['text']}\" (agents there: {', '.join(p.get('call', {})) or 'none'})" for p in P)
    msg = f"A user of a words-on-screen video wrote this note: \"{note}\"\nThe agents:\n" + "\n".join("- " + v for v in CATALOGUE.values()) + f"\nThe tables each keeps: reader.key (the giant word), reader.volume (quiet or loud), layout.lines, colour.ground, motion.enter, motion.act (entrance of the word and its act), shapes.figure.\nThe phrases:\n{lst}\nName the FEWEST tables that must change and the phrase numbers. (A calmer moment: its entrance, act and volume. Another giant word: reader.key only. Other colours for the whole video: colour.ground, all phrases.)\nANSWER with only JSON: {{\"change\":[{{\"table\":\"reader.key\",\"phrases\":[3]}}]}}"
    route = parse(r.ask("router", "haiku", msg, effort="low"))["change"]; print("routed:", json.dumps(route))
    for c in route:
        task = c["table"]; agent = task.split(".")[0]
        if agent not in TASKS or task.split(".")[1] not in TASKS[agent]: continue
        nums = [int(n) for n in c["phrases"]]
        said = re.search(r"\b(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|last)\s+(moment|screen|part|phrase)", note, re.I)     # code reads "the third moment" itself
        if said: nums = [len(P) if said[1].lower() == "last" else "first second third fourth fifth sixth seventh eighth ninth tenth".split().index(said[1].lower()) + 1]
        if task == "colour.ground": nums = [p["n"] for p in P if "colour" in p.get("call", {})]        # the turns stay where they were: only their sets change
        for p in P:
            if p["n"] in nums: p.setdefault("call", {}).setdefault(agent, []); p["call"][agent] = p["call"][agent] + [f"THE USER'S NOTE, which wins over older lines: {note}"]
        who, m = r.order(task, P, only=set(nums)); have = r.table(task)
        m += "\n\nThe entries as they stand (change only what the note asks): " + json.dumps({str(n): have.get(str(n)) for n in nums}, ensure_ascii=False)
        d = parse(r.ask(task + ".fix", "haiku", m, effort="low")); warm = [k for k, v in SETS.items() if v[3].startswith("WARM")]
        cold = [k for k, v in d.items() if task == "colour.ground" and re.search("warm", note, re.I) and v not in warm]
        if cold:                                                               # code knows which sets are warm
            d = parse(r.ask(task + ".again", "haiku", m + f"\nYour answer {json.dumps(d)} is wrong for phrases {', '.join(cold)}: the note wants WARM, and only these sets are warm: {', '.join(warm)}.", effort="low"))
        have.update({k: v for k, v in d.items() if k.isdigit() and int(k) in nums}); jdump(have, f"{r.dir}/{task}.json")
    plan = jload(f"{r.dir}/plan.json")
    for p, q in zip(P, plan["phrases"]): q["call"] = {k: v for k, v in p.get("call", {}).items()}
    jdump(plan, f"{r.dir}/plan.json"); r.build(); bad, cross = r.check()
    a, b = jload(f"{o.dir}/score.json")["screens"], jload(f"{r.dir}/score.json")["screens"]
    print("screens changed:", [i + 1 for i, (x, y) in enumerate(zip(a, b)) if x != y])
    print("\n".join(bad + cross) or "code found none of what it looks for")
    rows = [json.loads(l) for l in open(f"{r.dir}/ledger.jsonl", encoding="utf-8")]; print(f"fix ${sum(x['dollars'] for x in rows):.5f}, {time.time() - t:.0f} s, {len(rows)} calls")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = sys.argv[1:]
    if a[0] == "make": make(a[1], a[2], a[3] if len(a) > 3 else "opus", a[4] if len(a) > 4 and a[4] != "compact" else None, "compact" in a[4:])
    if a[0] == "sheet": sheet(a[1], a[2])
    if a[0] == "build": r = Run(a[1]); r.build(); bad, cross = r.check(); print("\n".join(bad + cross) or "none found"); print(cost(r))
    if a[0] == "fix": fix(a[1], a[2], a[3])
