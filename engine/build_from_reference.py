# FROM A REFERENCE TO A WORKFLOW (25 December 2026). The tables of a watched reference (engine/watch_reference.py) -> a project the engine can run.
#   read_form   a cheap reader fills ONE CLOSED FORM about the reference, three times; code takes what most of them say. No model draws a workflow.
#   say_back    what kind of video it is and its layers, in plain words, by code from the form
#   questions   the few things one reference cannot answer, each with choices and a guess that is used when he says nothing
#   shape       CODE: form + answers -> resources, agents, gates. The same form always gives the same workflow. An agent stands for one SORT OF JUDGEMENT the
#               reference needs (writing, choosing, drawing), never for a layer; what code can do is a tool; a gate stands only where a mistake is cheap now and dear later
#               A reference filmed in a game the app can film itself is split by who relies on whom, one agent for each judgement: engine/build_split.py
#   texts       the strong model writes, once, how videos of this kind do it: into the agents' instructions, never into the shape
#   build       all of it -> a project of format 2 (flow_skill.new). What the reference has and nobody gives (music ...) is kept with the project: engine/build_add_agent.py
#   It also holds the four code tools every such workflow uses: ref_eyes (footage -> a table), ref_clock (words -> seconds), ref_film (all -> the film), and the checks.
import collections, copy, glob, json, math, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, HERE)
import flow_skill as FS, programs, safe
import flow_tools as T
from flow import Broke, content
RUNS_CODE = True                                                               # ref_film draws with code an agent wrote: in a browser's closed room, without the net
FLOOR = os.path.join(APP, "research", "night of roles", "design to film", "floor")

# ---------- 1. the form ----------
SPOKEN = {"nobody": "nobody speaks", "unseen narrator": "a narrator who is not seen", "people in the footage": "the person or people in the footage speak"}
FOOTAGE = {"none": "nothing is filmed", "one person talking": "one person filmed while talking", "hands or work": "hands, work or cooking filmed", "places, animals or things": "places, animals or things filmed", "a screen": "a screen filmed or recorded", "a game": "a game recorded"}
DRAWN = {"charts and numbers": "charts and big numbers", "figures in a scene": "drawn figures in drawn places", "things and diagrams": "drawn things and diagrams", "a map": "a map", "cards and labels": "cards, titles and labels", "big words": "huge words as the picture", "marks and stickers": "arrows, circles, stickers laid on"}
YES = ("yes", "no")
FORM = {"spoken": tuple(SPOKEN), "footage": tuple(FOOTAGE), "captions": ("none", "word by word", "whole lines"), "silent_text": YES, "facts": YES}
ASK = """Below is a table made by watchers of ONE finished video. Somebody wants a workshop that makes videos LIKE it. Fill this form about the video. Use only what the table says.
{"spoken": "one of: %s",
 "footage": "what is really FILMED, for most of the time, one of: %s",
 "drawn": ["what is DRAWN and carries something the viewer must see; none, one or several of: %s"],
 "captions": "the spoken words written on screen while they are said, one of: none | word by word | whole lines",
 "silent_text": "yes or no: is the story carried by written lines that NOBODY speaks",
 "facts": "yes or no: does it state real numbers or real facts that would be wrong if they were made up",
 "kind": "what sort of video it is, at most 8 words, WITHOUT its subject",
 "subject": "what THIS one is about, at most 10 words",
 "matters": "the one thing that makes such a video good, at most 14 words, without its subject",
 "same": ["2 to 4 things that surely stay the same in every video of this kind, at most 8 words each"],
 "new": ["2 to 4 things that are new in every video, at most 8 words each"]}
A drawn frame around footage is not "drawn" unless it says something. Captions are not "big words". Answer with only the JSON.""" % (" | ".join(SPOKEN), " | ".join(FOOTAGE), " | ".join(DRAWN))
def tables(folder):
    """what the watchers left -> {"text", "info", "words", "music", "colours", "rhythm"}"""
    d, code = safe.read_json(os.path.join(folder, "tables.json")), safe.read_json(os.path.join(folder, "code.json"))
    if not d or not code: raise FS.SkillError("this reference was not watched yet")
    with open(os.path.join(folder, "tables.txt"), encoding="utf-8") as h: text = h.read()
    s, i, st = code.get("sound") or {}, code["info"], code["stretches"]; under = s.get("between_words_db")
    return {"text": text, "info": i, "spoken": len(s.get("words") or []), "under": bool(not s.get("silent") and under is not None and under > -45 or s.get("music_told")), "sound": not s.get("silent"), "colours": [c for c, _ in code["colours"][:6]],
            "long": sorted(b["to"] - b["from"] for b in st)[len(st) // 2] if st else 2, "cuts": len(code["cuts"])}
def head(t, most=14000):
    """the tables without the last details: the form needs the whole video, not each still"""
    a, _, b = t.partition("\n## Stretch by stretch"); L = [l for l in b.splitlines() if l.startswith(("### ", "picture", "writing"))]; k = max(120, (most - len(a[:6000])) // max(1, len(L))); return a[:6000] + "\n## Stretch by stretch\n" + "\n".join(l[:k] for l in L)
def json_of(t):
    i = (t or "").find("{")
    if i < 0: raise ValueError("no JSON in it")
    return json.JSONDecoder().raw_decode(t[i:])[0]
def clean(o):
    """one filled form, only with words it may hold; what is none of them is None"""
    low = lambda x: " ".join(str(x or "").lower().split()); f = {k: low(o.get(k)) if low(o.get(k)) in V else None for k, V in FORM.items()}; f["drawn"] = [x for x in DRAWN if x in [low(y) for y in o.get("drawn") or [] if isinstance(y, str)]]
    for k in ("kind", "subject", "matters"): f[k] = " ".join(str(o.get(k) or "").split())[:140]
    for k in ("same", "new"): f[k] = [" ".join(str(x).split())[:90] for x in (o.get(k) or [])[:4] if isinstance(x, (str, int))]
    return f
def most(L, t):
    """three filled forms -> one: for each closed answer what most of them say; where code has measured it, code"""
    out = {k: (collections.Counter(f[k] for f in L if f[k]).most_common(1) or [(V[0], 0)])[0][0] for k, V in FORM.items()}; out["drawn"] = [x for x in DRAWN if sum(x in f["drawn"] for f in L) * 2 > len(L)]
    best = max(L, key=lambda f: sum(f[k] == out[k] for k in FORM)); out.update({k: best[k] for k in ("kind", "subject", "matters", "same", "new")})
    out["agree"] = {**{k: sum(f[k] == out[k] for f in L) for k in FORM}, "drawn": sum(f["drawn"] == out["drawn"] for f in L), "of": len(L)}
    if t["spoken"] < 8: out["spoken"] = "nobody"                                # code heard no words, whatever the stills suggest
    if out["spoken"] == "people in the footage" and out["footage"] == "none": out["spoken"] = "unseen narrator"
    if out["spoken"] != "nobody": out["silent_text"] = "no"                     # what is spoken carries it; lines on screen are captions or cards then
    else: out["captions"] = "none"
    if out["footage"] == "none" and not out["drawn"]: out["drawn"] = ["big words"]      # a picture is made of something
    i = t["info"]; out.update(shape="upright" if i["height"] > i["width"] else "wide", seconds=round(i["seconds"]), music=bool(t["under"]), colours=t["colours"], rhythm=round(t["long"], 1)); return out
def read_form(t, ask, times=3):
    """ask(model, prompt, role) -> text; asked side by side"""
    from concurrent.futures import ThreadPoolExecutor
    p = head(t["text"]) + "\n\n" + ASK
    def one(n):
        for _ in range(2):
            try: return clean(json_of(ask("sonnet", p, f"form {n + 1}")))
            except ValueError: continue
    with ThreadPoolExecutor(times) as pool: L = [f for f in pool.map(one, range(times)) if f]
    if not L: raise FS.SkillError("the reference could not be read: nobody filled the form")
    return most(L, t)

# ---------- 2. what he is told, and asked ----------
def joined(L): return L[0] if len(L) == 1 else ", ".join(L[:-1]) + " and " + L[-1] if L else ""
def layers(f):
    """the layers of the video from the bottom up, each with who can give it -> [(id, words, by)]; by: you | writer | chooser | drawer | code | nobody"""
    L = []
    if f["footage"] != "none": L += [("footage", FOOTAGE[f["footage"]], "you"), ("cuts", "which pieces are shown, how long", "chooser")]
    L += [("drawn", DRAWN[x], "drawer") for x in f["drawn"]]
    if f["spoken"] == "unseen narrator" or f["silent_text"] == "yes": L.append(("words", "the narrator's words" if f["spoken"] != "nobody" else "written lines nobody speaks", "writer" if f["footage"] == "none" or f["spoken"] != "nobody" else "chooser"))
    if f["captions"] != "none": L.append(("captions", f"captions, {f['captions']}", "code"))
    if f["music"]: L.append(("music", "something sounds under it, music I think", "music chooser" if f["footage"] == "a game" and f["spoken"] == "unseen narrator" else "nobody"))
    return L
def say_back(f):
    says = {"nobody": "Nobody speaks in it.", "unseen narrator": "Somebody you do not see tells it.", "people in the footage": "The person in the picture tells it."}[f["spoken"]]
    a = [f"The kind, as I see it: {f['kind'] or 'a short video'}. About {f['seconds']} seconds, {f['shape']}. This one is about {f['subject'].rstrip('.')}.", f"From the bottom up it is made of: {joined([w for _, w, by in layers(f)])}.", says, f"What matters most, I think: {f['matters'].rstrip('.')}.", f"The same in every one: {joined(f['same'])}. New each time: {joined(f['new'])}."]
    if any(by == "nobody" for *_, by in layers(f)): a.append("The music I leave out for now: no agent of this first workflow gives it. Say so when you want it.")
    return "\n".join(a)
def questions(f):
    """at most four, each {id, text, choices, guess}: only what one video cannot show and what changes the workflow"""
    Q = []
    if writer(f, {}): Q.append({"id": "words", "text": "Who gives the words of each video?", "choices": ["I give a topic, the app writes", "I give the finished words"], "guess": "I give a topic, the app writes"})
    if f["facts"] == "yes" and writer(f, {}): Q.append({"id": "facts", "text": "It states facts. Where do they come from?", "choices": ["I give them each time", "The app may use what is commonly known"], "guess": "I give them each time"})
    if f["footage"] == "a game" and f["spoken"] == "unseen narrator": import build_split; Q.append({"id": "footage", "text": "Who films the game?", "choices": [build_split.FILMS, "My own clips, new for each video"], "guess": build_split.FILMS})
    elif f["footage"] != "none": import build_studio; Q.append({"id": "footage", "text": "What do you give of the filmed part?", "choices": ["My own clips, new for each video", "One long recording for each video"] + [build_studio.EMPTY] * bool(f["footage"] == "one person talking" and f["drawn"]), "guess": "My own clips, new for each video"})
    Q.append({"id": "look", "text": "Colours and letters:", "choices": ["The same in every video, like this one", "New ones for every subject"], "guess": "The same in every video, like this one"})
    if len(Q) < 4: Q.append({"id": "length", "text": "How long shall they be?", "choices": [f"Like this one, about {f['seconds']} seconds", "About 30 seconds"], "guess": f"Like this one, about {f['seconds']} seconds"})
    return Q[:4]
def answered(f, given=None):
    A = {q["id"]: q["guess"] for q in questions(f)}
    for k, v in (given or {}).items():
        q = next((q for q in questions(f) if q["id"] == k), None)
        if not q: raise FS.SkillError(f"nobody asked about '{k}'")
        if v not in q["choices"]: raise FS.SkillError(f"'{v}' is not one of the choices: {' | '.join(q['choices'])}")
        A[k] = v
    return A

# ---------- 3. the shape: code, no model ----------
PROPERTIES = {                                                                 # what decides later how an agent splits its work among cheap workers
    "writer": {"new_or_chosen": "new (words)", "pieces_share": "time: every line stands on the one before", "checked_by": "code: length, facts; eyes: whether it is good", "reads": "short"},
    "chooser": {"new_or_chosen": "chosen from the footage", "pieces_share": "time: one order, one length", "checked_by": "code: clips, seconds, length; eyes: whether the piece shows it", "reads": "long (the table of the footage)"},
    "drawer": {"new_or_chosen": "new (drawn)", "pieces_share": "space and time: one picture", "checked_by": "code: runs, inside the frame, large enough; eyes: whether it shows the thing", "reads": "short"}}
TELLS = {"new_or_chosen": "Drawn new, or chosen", "pieces_share": "What its pieces share", "checked_by": "Who can check it", "reads": "What it reads"}
def props_text(p): return "\n".join(f"{TELLS[k]}: {v}" for k, v in p.items())
def writer(f, A): return (f["spoken"] == "unseen narrator" or (f["silent_text"] == "yes" and f["footage"] == "none")) and A.get("words") != "I give the finished words"
def spoken_lines(f): return f["spoken"] == "unseen narrator" or (f["silent_text"] == "yes" and f["footage"] == "none")
def filmed_here(f, A): import build_split; return f["footage"] == "a game" and f["spoken"] == "unseen narrator" and A.get("footage") == build_split.FILMS
def studio_here(f, A): import build_studio; return f["footage"] == "one person talking" and bool(f["drawn"]) and A.get("footage") == build_studio.EMPTY
def learners(f, A, names): import build_split, build_studio; L = build_split.LEARNS if filmed_here(f, A) else build_studio.LEARNS if studio_here(f, A) else names; return [n for n in names if n in L]
def long_of(f, A): return 30 if A.get("length") == "About 30 seconds" else f["seconds"]
def frame_of(f): return [1080, 1920] if f["shape"] == "upright" else [1920, 1080]
def look_of(f, A):
    """the numbers of the look, for the code that films: one resource he can change"""
    return {"frame": frame_of(f), "ground": f["colours"][0] if f["colours"] else "#101014", "colours": f["colours"], "captions": f["captions"], "caption_size": 0.05, "caption_place": 0.8, "caption_colour": "#FFFFFF", "seconds": long_of(f, A)}
def shape(f, A, texts=None, folder=None):
    """-> (skill, layers): which resource holds which layer. Nothing here is asked of a model"""
    if filmed_here(f, A): import build_split; return build_split.shape(f, A, texts or {}, long_of(f, A))
    if studio_here(f, A): import build_studio; return build_studio.shape(f, A, texts or {}, long_of(f, A), folder)
    W, given, C, D = writer(f, A), spoken_lines(f) and not writer(f, A), f["footage"] != "none", bool(f["drawn"]); R, G, x, L = [], [], 0, {}; texts = texts or {}
    def res(i, name, type="made", kind="text", gate=False, about=""): R.append({"id": i, "name": name, "type": type, "kind": kind, "gate": gate, "about": about, "x": 60 + 200 * len(R), "y": 90})
    def agent(i, name, reads, gives, works, **k): G.append({"id": i, "name": name, "reads": reads, "steps": [{"works": [works], "gives": gives, "after": None, **({"check": k.pop("check")} if "check" in k else {})}], "x": 160 + 230 * len(G), "y": 280, "breaks": "retry_once", **k})
    def strong(i, name, reads, gives, works, check): agent(i, name, reads, gives, works, kind="one", model="opus", effort="medium", check=check, tools=[], instructions=ORDERS[i](f, A) + "\n\n## HOW VIDEOS OF THIS KIND DO IT\n" + (texts.get(i) or "(nothing written yet)"),
                                                           fixed=[{"name": "The look", "text": json.dumps(look_of(f, A), ensure_ascii=False)}, {"name": "What sort of job this is", "text": props_text(PROPERTIES[i])}] + ([{"name": "The form of a drawing", "text": piece_form()}] if i == "drawer" else []))
    if W: res("wish", "What it is about", "variable", about="the subject of this video, in a sentence or two")
    if W and f["facts"] == "yes" and A.get("facts") != "The app may use what is commonly known": res("facts", "The facts", "variable", about="numbers and facts it may use, one a line, with where they are from")
    if C: res("footage", "Your clips" if A.get("footage") != "One long recording for each video" else "Your recording", "variable", "video", about="what you filmed for this video"); L["footage"] = "footage"
    if given: res("script", "The words", "variable", about="the finished words of this video, a sentence a line"); L["words"] = "script"
    if W:
        res("script", "The words", gate=True, about="everything after it hangs on it, and changing it is cheap only now"); L["words"] = "script"
        strong("writer", "Writer", ["wish"] + ["facts"] * any(r["id"] == "facts" for r in R), ["script"], "write the words of the video", ["ref_script"])
    if C:
        res("seen", "What is in the clips", about="made by code and cheap watchers"); agent("eyes", "Watches the clips", ["footage"], ["seen"], "a table of what is in the footage, with its words", kind="tool", tool="ref_eyes")
        if spoken_lines(f): res("times", "The words with their seconds"); agent("clock", "Clock", ["script"], ["times"], "gives every word its second", kind="tool", tool="ref_clock")
        res("cut", "The cut", about="which piece, from when to when"); L["cuts"] = "cut"
        if f["silent_text"] == "yes": L["words"] = "cut"
        strong("chooser", "Chooser", (["times"] if spoken_lines(f) else []) + ["seen"], ["cut"], "choose the pieces and their order", ["ref_cut"])
    if not any(r["id"] == "times" for r in R): res("times", "The words with their seconds"); agent("clock", "Clock", ["cut", "seen"] if C else ["script"], ["times"], "gives every word its second", kind="tool", tool="ref_clock")
    if D: res("drawing", "The drawing", about="everything drawn on the screen, as one page"); L["drawn"] = "drawing"; strong("drawer", "Drawer", ["times"] + (["cut"] if C else []), ["drawing"], "draw the picture of the whole video", ["ref_drawing"])
    res("film", "The video", kind="video", about="silent for now"); L["captions"] = L["frame"] = "film"
    agent("filmer", "Film maker", (["seen", "cut"] if C else []) + ["times"] + (["drawing"] if D else []), ["film"], "lay everything into one film", kind="tool", tool="ref_film"); G[-1]["fixed"] = [{"name": "The look", "text": json.dumps(look_of(f, A), ensure_ascii=False)}]
    return {"resources": R, "agents": G, "shape": f["shape"]}, L

# ---------- 4. the agents' orders (the same for every kind; how THIS kind does it comes after) ----------
def piece_form(): return open(os.path.join(FLOOR, "PIECE FORM.md"), encoding="utf-8").read()
def o_writer(f, A): return (f"You write the words of a video of this sort: {f['kind']}. " + ("They are spoken by a narrator nobody sees." if f["spoken"] != "nobody" else "Nobody speaks: each line is written on the screen by itself, at most 9 words a line.")
    + f" Give only the words, one sentence a line, no headings, no directions.\nThe film lasts about {long_of(f, A)} seconds: about {round(long_of(f, A) * 2.6)} words, never 15 in the hundred more or less.\nUse only facts that you were given" + (" or that everybody knows and nobody disputes" if A.get("facts") != "I give them each time" else "") + "; what is missing you leave out, you never make up a number.\nBefore you answer: is the first line a reason to stay? Does each line stand on the one before? Does every sentence name something that can be SHOWN?")
def o_chooser(f, A):
    words = "The words with their seconds are already fixed: the pieces fill exactly that time, and each piece shows what is said over it." if spoken_lines(f) else "The people in the footage tell it: choose whole sentences that make sense one after the other, begin a piece 0.1 s before its first word and end it 0.15 s after its last." if f["spoken"] != "nobody" else "Nobody speaks: the order of the pieces tells it."
    return f"You choose from the footage of a video of this sort: {f['kind']}. You get a table: every clip in stretches, with its seconds, what is seen and what is said. {words}\nThe film lasts about {long_of(f, A)} seconds; in the reference a picture usually stays {f['rhythm']} s.\nAnswer with only this JSON: " + '{"pieces": [{"clip": "exact name", "from": 0.0, "to": 0.0' + (', "text": "the line written on screen over this piece, at most 9 words, or empty"' if f["silent_text"] == "yes" else "") + ', "why": "at most 8 words"}]}' + "\nSeconds are those of the clip. Never use the same seconds twice. Never a piece under 0.6 s. Show what happens, not what comes before it."
def o_drawer(f, A):
    c = " The film itself lies under your drawing: leave the ground empty, and cover faces and hands never." if f["footage"] != "none" else " You paint the ground too."
    return (f"You draw the whole picture of ONE video of this sort: {f['kind']}, as one file of JavaScript in the form you were given (THE FORM OF A DRAWING). There are no calls and no workers here: write everything into PIECES.always.push(function(kit){{ ... }}). kit.words are the words with their seconds; kit.t(i) is the second word i begins." + c
            + f"\nThe frame is {frame_of(f)[0]} x {frame_of(f)[1]}. Drawn in this kind: {joined([DRAWN[x] for x in f['drawn']])}. " + (f"The app writes the captions itself between {int(76 * frame_of(f)[1] / 100)} and {int(86 * frame_of(f)[1] / 100)} down: keep that strip free, and never write the spoken sentence yourself." if f["captions"] != "none" else "Nobody writes captions.")
            + "\nGive only the file. For every sentence ask: what does the viewer SEE that the words do not say? One thing carried on and changed is better than a new picture each time. What is no longer needed goes away before the next thing needs its room. Something changes at least every 3 seconds. Nothing leaves the frame, no letter is under 40 px high, no text lies on another text.")
ORDERS = {"writer": o_writer, "chooser": o_chooser, "drawer": o_drawer}
WRITE = """Below are the tables of ONE reference video, made by watchers. A workflow for videos LIKE it has these agents: %s. Each has its general order already (what to give, in which form). You write for each what it cannot know: HOW VIDEOS OF THIS KIND DO IT.
For each agent 8 to 14 short lines, each a rule it can follow or check, with numbers from the tables where there are any (seconds, shares of the frame, how often, colours as #hex). Say the devices that make the best moments good, in general words. Say what the reference does badly, so it is not copied.
NEVER name the reference's subject, its places, its words or its own pictures: tomorrow's video is about something else. Mark a rule that may only belong to this one video with "(maybe only this one)".
Answer in exactly this form, nothing else:
%s"""
def texts(t, f, names, ask):
    a = ask("opus", t["text"][:60000] + "\n\n" + WRITE % (", ".join(names), "\n".join(f"=== {n} ===\n- ..." for n in names)), "texts"); M = list(re.finditer(r"^=== ?(\w+) ?===\s*$", a, re.M)); out = {m[1].lower(): a[m.end():n.start() if n else len(a)].strip() for m, n in zip(M, M[1:] + [None])}
    miss = [n for n in names if not out.get(n)]
    if miss: raise FS.SkillError("nothing was written for " + ", ".join(miss))
    return out

# ---------- 5. all of it ----------
def signature(d):
    """agents, what each reads and gives, resources and gates: what must be the same when the same reference is given again"""
    return json.dumps([[(a["id"], a["kind"], a.get("tool"), a["reads"], [s["gives"] for s in a["steps"]]) for a in d["agents"]], [(r["id"], r["type"], r["kind"], r["gate"]) for r in d["resources"]], d.get("shape")])
def build(name, folder, ask, answers=None, form=None, write=True):
    """-> {name, form, say_back, questions, answers, layers, unowned}. ask(model, prompt, role) -> text"""
    t = tables(folder); f = form or read_form(t, ask); A = answered(f, answers); names = [a["id"] for a in shape(f, A)[0]["agents"] if a["kind"] != "tool"]
    names = learners(f, A, names)
    if t["spoken"] and t["info"]["seconds"]: f.setdefault("pace", round(t["spoken"] / t["info"]["seconds"] * 60))
    d, L = shape(f, A, {**texts(t, f, names, ask), "_reference": head(t["text"], 12000)} if write else None, folder); un = [{"layer": i, "what": w} for i, w, by in layers(f) if by == "nobody"]; sh = d.pop("shape")
    d["built"] = {"reference": os.path.abspath(folder).replace("\\", "/"), "form": f, "answers": A, "layers": L, "properties": {n: PROPERTIES[n] for n in names if n in PROPERTIES}, "unowned_from_the_start": un}
    n = FS.new(name, d); FS.apply(n, None, [{"op": "shape", "to": sh}]); return {"name": n, "form": f, "say_back": say_back(f), "questions": questions(f), "answers": A, "layers": L, "unowned": un, "agents": names}
def asker(folder):
    """the real models, each call a line in <folder>/ledger.jsonl"""
    sys.path.insert(0, os.path.join(APP, "tools")); import role_run
    def ask(model, prompt, role):
        r = role_run.call(folder, role, model, prompt, None, effort="medium" if model != "haiku" else "low", timeout=400)
        if not r["ok"]: raise FS.SkillError(f"nobody answered ({role}): {r['error']}")
        return r["text"]
    return ask

# ---------- 6. the tools ----------
def home(job, *more): d = os.path.join(job.run.folder, "flow", "ref", *more); os.makedirs(d, exist_ok=True); return d
def look(job):
    """the look of the workflow; a reader of the film's box may have a newer one"""
    a = next((a for a in job.run.skill["agents"] if a.get("tool") == "ref_film"), job.agent); return {**json.loads(next((x["text"] for x in a["fixed"] if x["name"] == "The look"), "{}")), **(safe.read_json(os.path.join(job.run.folder, "flow", "ref", "look.json")) or {})}      # what he changed in this video lies with the video
def of(job, key): return next((d[key] for x in job.used for d in [job.read(x).get("data")] if isinstance(d, dict) and d.get(key) is not None), None)
def give(job, text, files=(), data=None, said=""): return {**{g: content(text, files, data) for g in job.gives}, "said": said}
@T.tool("ref_eyes", "Watches the clips somebody gave: code, then one cheap look at each stretch -> a table with seconds")
def ref_eyes(job, maker):
    import watch_reference as W
    from concurrent.futures import ThreadPoolExecutor
    F = [f for x in job.used for f in job.read(x).get("files") or [] if f.lower().endswith(T.CLIPS)]
    if not F: raise Broke("no clip was given", True)
    out, clips, spent = [], [], 0.0
    for f in F:
        d = home(job, "clip " + re.sub(r"\W+", "-", os.path.splitext(os.path.basename(f))[0])[:40]); job.tell(f"Looks at {os.path.basename(f)}"); led = os.path.join(d, "ledger.jsonl"); was = os.path.getsize(led) if os.path.isfile(led) else 0; code = safe.read_json(os.path.join(d, "code.json"))
        if not code:
            with safe.heavy("watching clips"): code = W.by_code(f, d)
        R = code["stretches"]; R = R if len(R) <= 45 else [R[round(i * (len(R) - 1) / 44)] for i in range(45)]; kept = os.path.join(d, "shown.json"); S = safe.read_json(kept) or {}
        def one(r): return W.json_in(W.ask("haiku", [W.sheet(d, W.moments(r, 3))], 'Three stills of one stretch of raw footage, in order. {"shows":"what is seen, at most 12 words","does":"what happens between them, at most 10 words, or nothing","where":"where in the picture the main thing is: left | middle | right","good":"clear | dark | blurred | nothing to see"}', d, "clip")) or {}
        todo = [r for r in R if str(r["n"]) not in S]
        with ThreadPoolExecutor(6) as pool: S.update({str(r["n"]): v for r, v in zip(todo, pool.map(one, todo))})
        safe.write_json(kept, S); i = code["info"]; clips.append({"name": os.path.basename(f), "path": f, "seconds": i["seconds"], "width": i["width"], "height": i["height"], "words": [[w, a, b] for w, a, b in (code["sound"].get("words") or [])]})
        with open(led, encoding="utf-8") if os.path.isfile(led) else open(os.devnull) as h: h.seek(was) if was else None; spent += sum(json.loads(l)["dollars"] for l in h if l.strip())
        out.append(f"## {os.path.basename(f)} ({i['seconds']} s, {i['width']}x{i['height']})\n" + "\n".join(f"{r['from']}-{r['to']} s | {S.get(str(r['n']), {}).get('shows', '?')} | {S.get(str(r['n']), {}).get('does', '')} | {S.get(str(r['n']), {}).get('good', '')}" + (f" | said: \"{r['words']}\"" if r["words"] else "") for r in R))
    job.spend(spent); return give(job, "\n\n".join(out), [], {"clips": clips}, f"{len(F)} clips looked at")
def told_words(W): return "\n".join(f"[{L[0][1]['s']:.1f} s] " + " ".join(f"{i}:{w['w']}" for i, w in L) for L in lines_of(W))
def lines_of(W):
    """the words in their sentences -> [[(number, word), ...]]"""
    out, cur = [], []
    for i, w in enumerate(W):
        cur.append((i, w))
        if w.get("last") or re.search(r"[.!?:]$", w["w"]): out.append(cur); cur = []
    return out + [cur] if cur else out
def clock_words(text, seconds=None, rate=2.6):
    """a text nobody has spoken yet -> its words with the seconds a voice would take. A guess, until there is a voice"""
    toks = [(w, i == len(l.split()) - 1) for l in text.splitlines() for i, w in enumerate(l.split())]; pause = lambda w, last: .45 if last or re.search(r"[.!?]$", w) else .18 if re.search(r"[,:;]$", w) else 0
    if not toks: return []
    speak = [max(.16, len(re.sub(r"\W", "", w)) * .055 + .12) for w, _ in toks]; still = sum(pause(*x) for x in toks[:-1]); k = max(.5, (len(toks) / rate - still) / sum(speak)); t, out = .2, []
    for (w, last), s in zip(toks, speak): out.append({"w": w, "s": round(t, 2), "e": round(t + s * k, 2), **({"last": True} if last else {})}); t += s * k + pause(w, last)
    return out
def pieces_of(text): return [p for p in json_of(text).get("pieces") or [] if isinstance(p, dict)]
@T.tool("ref_clock", "Gives every word its second: from the footage as it is cut, or as long as a voice would take")
def ref_clock(job, maker):
    cut = next((job.read(x)["text"] for x in job.used if '"pieces"' in (job.read(x).get("text") or "")), None); clips = {c["name"]: c for c in of(job, "clips") or []}; W, t = [], 0.0
    if cut and clips:
        for p in pieces_of(cut):
            a, b = float(p["from"]), float(p["to"])
            if p.get("text"): L = p["text"].split(); W += [{"w": w, "s": round(t + .1, 2), "e": round(t + b - a - .1, 2), **({"last": True} if k == len(L) - 1 else {})} for k, w in enumerate(L)]
            else: L = [w for w in clips[p["clip"]]["words"] if a <= (w[1] + w[2]) / 2 < b]; W += [{"w": w, "s": round(max(0, t + x - a), 2), "e": round(t + min(y, b) - a, 2)} for w, x, y in L]
            t += b - a
        long = round(t, 2)
    else:
        text = next((job.read(x)["text"] for x in job.used if job.read(x).get("text")), ""); W = clock_words(text); long = round(W[-1]["e"] + 1.6, 2) if W else look(job)["seconds"]
    return give(job, f"The film lasts {long} s. The words, each with its number; the second is when the sentence begins.\n" + (told_words(W) or "(nobody speaks and nothing is written)"), [], {"words": W, "long": long}, f"{len(W)} words, {long} s")

CAPTIONS = """PIECES.always.push(function(kit){ if (window.OWN_CAPTIONS || !kit.look.captions || kit.look.captions === "none" && !kit.look.lines) return; const W = kit.words, L = kit.look, one = L.captions === "word by word", G = []; let cur = [];
 W.forEach((w, i) => { cur.push(i); const n = W[i + 1], stop = w.last || /[.!?,;:]$/.test(w.w) || !n || n.s - w.e > .35; if (stop || cur.length >= (one ? 3 : 7)) { G.push(cur); cur = []; } });
 const size = Math.round((L.caption_size || .05) * Math.max(kit.H, kit.W) * (kit.H > kit.W ? 1 : .8)), y = Math.round((L.caption_place || .8) * kit.H);
 G.forEach((g, k) => { const text = g.map(i => W[i].w).join(" "), a = W[g[0]].s, next = G[k + 1] ? W[G[k + 1][0]].s : kit.length, b = Math.min(next, W[g[g.length - 1]].e + .5), id = "cap" + k;
  let s = size; while (s > 30 && kit.measure(text, s) > kit.W * .9 * 2) s -= 2; kit.add(id, "text", { x: kit.W / 2, y, text, size: s, weight: "900", color: L.caption_colour || "#FFFFFF", outline: "#101014", maxw: kit.W * .9, z: 900, tag: "caption" }, a, { how: "none" }); kit.remove(id, b, 0.01); }); });"""
SHOT = r"""import { spawn } from "node:child_process"; import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import { pathToFileURL } from "node:url";
const [page, mode, out, size, base] = process.argv.slice(2), exe = ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"].find(f => fs.existsSync(f)), prof = fs.mkdtempSync(path.join(os.tmpdir(), "ref-"));
const chrome = spawn(exe, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${prof}`, "--no-first-run", "--mute-audio", "--host-resolver-rules=MAP * ~NOTFOUND", "--force-color-profile=srgb", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
let code = 0; try {
const url = await new Promise((ok, no) => { let b = ""; const z = setTimeout(() => no(Error("Chrome did not start")), 30000); chrome.stderr.on("data", d => { b += d; const m = /ws:\/\/\S+/.exec(b); if (m) { clearTimeout(z); ok(m[0]); } }); });
const sock = new WebSocket(url); await new Promise(r => sock.onopen = r); let id = 0; const wait = new Map(); sock.onmessage = m => { const d = JSON.parse(m.data); if (d.id && wait.has(d.id)) { const [ok, no] = wait.get(d.id); wait.delete(d.id); d.error ? no(Error(d.error.message)) : ok(d.result); } };
const send = (method, params = {}, sessionId) => new Promise((ok, no) => { wait.set(++id, [ok, no]); sock.send(JSON.stringify({ id, method, params, sessionId })); });
 const { targetId } = await send("Target.createTarget", { url: "about:blank" }), { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true }); await send("Page.enable", {}, sessionId); await send("Page.navigate", { url: pathToFileURL(path.resolve(page)).href }, sessionId);
 const run = async expression => { const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true }, sessionId); if (r.exceptionDetails) throw Error((r.exceptionDetails.exception?.description || r.exceptionDetails.text).slice(0, 900)); return r.result.value; };
 let ready = false; for (let i = 0; i < 150 && !ready; i++) { await new Promise(r => setTimeout(r, 100)); try { ready = await run("location.protocol === 'file:' && document.readyState === 'complete'"); } catch { } }
 const bad = await run("window.__faults ? null : (window.__error || 'the page did not start')"); if (bad) throw Error(bad);
 const m = await run("({ length: __DATA.length, fps: __DATA.fps })");
 if (mode === "trace") { const frames = []; for (let t = 0.1; t < m.length; t += 0.25) frames.push(await run(`__trace(${t})`)); fs.writeFileSync(out, JSON.stringify({ ...m, frames, faults: await run("__faults()") })); }
 else { const w = +size, png = !!base; await run("window.__c = document.querySelector('canvas'); window.__s = document.createElement('canvas'); 0");
  const ff = spawn("ffmpeg", ["-y", "-v", "error", ...(png ? ["-i", base] : []), "-f", "image2pipe", "-framerate", String(m.fps), "-i", "-", ...(png ? ["-filter_complex", "[0:v][1:v]overlay=eof_action=pass"] : []), "-t", String(m.length), "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast", "-threads", "6", out], { stdio: ["pipe", "inherit", "inherit"] });
  const n = Math.round(m.length * m.fps); for (let i = 0; i < n; i++) { const b = Buffer.from((await run(`(() => { const c = __c, s = __s, x = s.getContext("2d"); c.getContext("2d").clearRect(0, 0, c.width, c.height); __frame(${i / m.fps}); s.width = ${w}; s.height = Math.round(${w} * c.height / c.width / 2) * 2; x.imageSmoothingQuality = "high"; x.drawImage(c, 0, 0, s.width, s.height); return s.toDataURL(${png ? "'image/png'" : "'image/jpeg', 0.92"}); })()`)).split(",")[1], "base64"); if (!ff.stdin.write(b)) await new Promise(r => ff.stdin.once("drain", r)); }
  ff.stdin.end(); await new Promise((ok, no) => ff.on("close", c => c ? no(Error("ffmpeg " + c)) : ok())); }
 await Promise.race([send("Browser.close"), new Promise(r => setTimeout(r, 800))]);
} catch (e) { console.error("ERROR: " + e.message); code = 1; }
await new Promise(r => { if (chrome.exitCode !== null) r(); chrome.once("exit", r); setTimeout(() => { chrome.kill(); r(); }, 4000); }); try { fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { } process.exit(code);"""
def clean_js(t): t = re.sub(r"^\s*```\w*\s*\n|\n\s*```\s*$", "", t.strip()); return t
def is_layer(t): return "PIECES" in (t or "")
def page(d, words, long, lk, layers_, fps=24):
    """words + look + every drawn layer -> page.html in d"""
    data = {"frame": lk["frame"], "fps": fps, "look": {**lk, "ground": lk["ground"] if not lk.get("over_film") else "rgba(0,0,0,0)"}, "font": lk.get("font") or "'Segoe UI', Arial, sans-serif", "words": [{"i": i, **w} for i, w in enumerate(words)], "length": long, "facts": [], "head": {}, "assets": {}, "rows": {}, "calls": []}
    js = [open(os.path.join(FLOOR, "page.js"), encoding="utf-8").read(), *layers_, CAPTIONS]; esc = lambda s: s.replace("</script", "<\\/script")
    html = "<!doctype html><meta charset='utf-8'><canvas width='%d' height='%d'></canvas><script>window.onerror=(m,s,l)=>{window.__error=(window.__error||'')+m+' line '+l+'; '}</script>" % tuple(lk["frame"]) + "".join(f"\n<script>\n{esc(clean_js(j))}\n</script>" for j in js) + f"\n<script>window.__DATA={json.dumps(data, ensure_ascii=False).replace('</', '<' + chr(92) + '/')};FLOOR.start(__DATA,document.querySelector('canvas'));</script>"
    f = os.path.join(d, "page.html"); safe.write_text(f, html); safe.write_text(os.path.join(d, "shot.mjs"), SHOT); return f
def shot(d, *a, minutes=15): r = programs.run(["node", os.path.join(d, "shot.mjs"), os.path.join(d, "page.html"), *map(str, a)], minutes * 60, "the page of the film"); return "" if not r.returncode else (r.stderr or "it stopped").strip()[-900:]
def faults(d, lk):
    """what code can see is wrong on the page, in plain words"""
    tr = os.path.join(d, "trace.json"); bad = shot(d, "trace", tr)
    if bad: return [f"the page does not run: {bad}"]
    R = safe.read_json(tr); W, H = lk["frame"]; out = collections.OrderedDict((f, 0) for f in R["faults"][:8]); seen, empty = {}, 0
    cross = lambda a, b: max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
    def add(k, t): seen.setdefault(k, []).append(t)
    for f in R["frames"]:
        T_ = [w for w in f["words"] if w["a"] > .6]; empty += not (T_ or f["things"])
        for w in T_:
            b = w["b"]
            if b[0] < -4 or b[1] < -4 or b[2] > W + 4 or b[3] > H + 4: add(f"the text \"{w['txt'][:40]}\" leaves the frame", f["t"])
            if w["size"] < .016 * H: add(f"the text \"{w['txt'][:40]}\" is too small ({w['size']} px)", f["t"])
        for i, a in enumerate(T_):
            for b in T_[i + 1:]:
                c = cross(a["b"], b["b"]); least = min((x["b"][2] - x["b"][0]) * (x["b"][3] - x["b"][1]) for x in (a, b))
                if least > 0 and c > .18 * least: add(f"the texts \"{a['txt'][:30]}\" and \"{b['txt'][:30]}\" lie on each other" + (" (one is the app's caption: keep its strip free)" if "caption" in (a["tag"], b["tag"]) else ""), f["t"])
    if not lk.get("over_film") and empty > 6: out[f"the picture is empty for {empty * .25:.0f} seconds in all"] = 0
    return list(out) + [f"{k}, from {min(t):.1f} s on" for k, t in seen.items() if len(t) > 1][:14]
def words_and(job): return of(job, "words") or [], of(job, "long") or 10
def full_look(job): lk = look(job); cut = any('"pieces"' in (job.read(x).get("text") or "") for x in job.used); lk["over_film"] = cut; lk["lines"] = cut and any('"text": "' in (job.read(x).get("text") or "") and re.search(r'"text":\s*"[^"]', job.read(x)["text"]) for x in job.used); return lk
@T.check_hook("ref_script")
def ref_script(job, out):
    t = out.get("script")
    if t is None: return []
    n, want = len(t.split()), look(job)["seconds"] * 2.6; return [f"it has {n} words; about {round(want)} are wanted, {round(want * .85)} to {round(want * 1.15)}"] if not .85 * want <= n <= 1.15 * want else []
def cut_faults(text, clips, want, exact=False):
    try: P = pieces_of(text)
    except ValueError as e: return [f"the cut is not JSON in the form asked for ({e})"]
    if not P: return ["there are no pieces"]
    N, bad, used = {c["name"]: c for c in clips}, [], collections.defaultdict(list)
    for k, p in enumerate(P, 1):
        try: a, b = float(p["from"]), float(p["to"])
        except (KeyError, TypeError, ValueError): bad.append(f"piece {k} has no seconds"); continue
        c = N.get(p.get("clip"))
        if not c: bad.append(f"piece {k}: there is no clip '{p.get('clip')}'; there are {', '.join(N)}"); continue
        if not 0 <= a < b <= c["seconds"] + .05: bad.append(f"piece {k}: {a}-{b} s is not inside {c['name']}, which lasts {c['seconds']} s")
        if b - a < .55: bad.append(f"piece {k} is shorter than 0.6 s")
        if any(min(b, y) - max(a, x) > .3 for x, y in used[c["name"]]): bad.append(f"piece {k} shows seconds of {c['name']} that an earlier piece showed already")
        used[c["name"]].append((a, b))
    long = sum(float(p["to"]) - float(p["from"]) for p in P) if not bad else want; room = .04 if exact else .25
    return bad + ([f"together the pieces last {long:.1f} s; {want:.1f} s are wanted"] if abs(long - want) > room * want else [])
@T.check_hook("ref_cut")
def ref_cut(job, out):
    if out.get("cut") is None: return []
    clips = of(job, "clips") or []; long = of(job, "long"); have = sum(c["seconds"] for c in clips); return cut_faults(out["cut"], clips, long or min(look(job)["seconds"], have * .8), bool(long))
@T.check_hook("ref_drawing")
def ref_drawing(job, out):
    g = next((g for g in job.gives if is_layer(out.get(g)) or out.get(g)), None)
    if not g: return []
    if not is_layer(out[g]): return ["the drawing is not a file in the form asked for: it has no PIECES.always.push(...)"]
    d = home(job, "try " + g); W, long = words_and(job); lk = full_look(job); page(d, W, long, lk, [job.read(x)["text"] for x in job.used if is_layer(job.read(x).get("text"))] + [out[g]]); return faults(d, lk)
def footage(job, d, P, clips, lk, width, fps=24):
    """the pieces, one after the other, filling the frame -> one silent film"""
    W, H = width, round(width * lk["frame"][1] / lk["frame"][0] / 2) * 2; N = {c["name"]: c for c in clips}; a, fc = [], []
    for k, p in enumerate(P): a += ["-ss", str(p["from"]), "-t", str(round(float(p["to"]) - float(p["from"]), 3)), "-i", N[p["clip"]]["path"]]; fc.append(f"[{k}:v]fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,format=yuv420p[v{k}]")
    f = os.path.join(d, "footage.mp4"); r = programs.run(["ffmpeg", "-y", "-v", "error", "-nostdin", *a, "-filter_complex", ";".join(fc) + ";" + "".join(f"[v{k}]" for k in range(len(P))) + f"concat=n={len(P)}:v=1:a=0[o]", "-map", "[o]", "-an", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-threads", "6", f], 1200, "cutting the footage")
    if r.returncode: raise Broke("the footage could not be cut: " + r.stderr[-500:])
    return f
@T.tool("ref_film", "Lays the footage as it is cut, every drawn layer, the captions and a chosen music file into one film")
def ref_film(job, maker):
    d = home(job, "film"); W, long = words_and(job); lk = full_look(job); T_ = [job.read(x).get("text") or "" for x in job.used]; cut = next((t for t in T_ if '"pieces"' in t), None); wide = 720 if lk["frame"][0] < lk["frame"][1] else 1280
    page(d, W, long, lk, [t for t in T_ if is_layer(t)]); job.tell("Checks the picture"); bad = faults(d, lk)
    if bad and "does not run" in bad[0]: raise Broke(bad[0], True)
    v = len(glob.glob(os.path.join(glob.escape(d), "film v*.mp4"))) + 1; f = os.path.join(d, f"film v{v}.mp4")
    with safe.heavy("the film of a new workflow"):
        base = [] if not cut else [footage(job, d, pieces_of(cut), of(job, "clips") or [], lk, wide)]; job.tell("Films it"); why = shot(d, "film", f, wide, *base)
        if why: raise Broke("the film could not be made: " + why)
        m = next((x for t in T_ for x in [music_of(t)] if x), None)
        if m: laid(m, f, long)
    return give(job, f"A film of {long} s, {len(W)} words" + (f", with the music \"{m['what']}\" (measured, nobody has listened to it)" if m else ", silent") + "." + ("\nCode still sees:\n" + "\n".join("- " + x for x in bad) if bad else "\nCode sees no fault. Whether it is good, only eyes can say."), [f], {"faults": bad, "page": os.path.join(d, "page.html").replace("\\", "/")}, f"version {v}, {len(bad)} faults seen by code")
def music_of(t):
    """an agent's choice from the app's own shelf {"card": id, "db": -18} -> the card and its file, or None. Nothing is made that is heard"""
    try: o = json_of(t)
    except ValueError: return None
    if not isinstance(o, dict) or not str(o.get("card") or "").startswith("music-"): return None
    c = next((c for c in safe.read_json(os.path.join(APP, "resources", "cards", "music.json")) or [] if c["id"] == o["card"]), None); return c and {"what": c["what"], "file": os.path.join(APP, "resources", c["use"]["file"]), "db": max(-40, min(0, float(o.get("db") or -18))), "from": float(o.get("from") or 0)}
def laid(m, f, long):
    tmp = f + ".new.mp4"; r = programs.run(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", f, "-ss", str(m["from"]), "-i", m["file"], "-filter_complex", f"[1:a]volume={m['db']}dB,afade=t=out:st={max(0, long - 1.5):.2f}:d=1.5[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-t", str(long), tmp], 300, "laying the music")
    if r.returncode: raise Broke("the music could not be laid: " + r.stderr[-300:])
    os.replace(tmp, f)
