# The app's tools for an agent (MCP, over its own input and output): edit, look, videos, export, crew (the analysis), find, fetch, voice; and those of a skill's chats: workflow, my_skill, run_my_step. Any agent that speaks MCP can
# use them. The work is done by the running app, so every change is seen in the preview at once.
# Started by the app itself (engine/chat.py), which passes its address and key.
import os, re, sys, json, threading, urllib.request, urllib.error
FORMAT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "format"); CARDS = os.path.join(FORMAT, "FUNCTIONS.md")

TOOLS = [
    {"name": "edit", "description": "Look at or change the open video: a list of function calls. All of them happen, or none does. Each call is an object: {\"do\": \"show\", \"what\": \"line_04\"}. "
     "To look: show(what | when), find(words, in, when). To change: add(to, kind, id, ...), remove(items, then), cut(item, at), trim(item, from, to | speed | hold), pause(at, length), move(item, to | by | after | above | below), set(items, property: value...), replace(items, with), style(name, ...), mark(name, at), end(at). Media: take_over(from, names), bring_in(id, file, type, text | analysis). Back: undo(steps), redo(steps), sent alone. "
     "{EXPLAINED} The answer says what changed, what moved with it, and what to watch out for.",
     "inputSchema": {"type": "object", "required": ["calls"], "properties": {"calls": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["do"], "properties": {"do": {"type": "string"}}}}}}},
    {"name": "look", "description": "See the open video at these seconds, side by side in one picture (at most 12). Use it after a change of the picture, with several moments at once. in: a recording's id, to see the recording itself at its own seconds (for exact cut points and crop areas; one second alone = larger).",
     "inputSchema": {"type": "object", "required": ["at"], "properties": {"at": {"type": "array", "minItems": 1, "maxItems": 12, "items": {"type": "number"}}, "in": {"type": "string"}}}},
    {"name": "videos", "description": "The videos in the app. Nothing given: the list. open: shows that one in the app. new: starts an empty video with this title and shows it. shape: upright = the picture fills 1080x1920, wide = 1920x1080, short (usual) = (upright 1080x1920, the game in the zone 'band' in the middle, a blurred copy around it).",
     "inputSchema": {"type": "object", "properties": {"open": {"type": "string"}, "new": {"type": "string"}, "shape": {"enum": ["short", "upright", "wide"]}}}},
    {"name": "export", "description": "Make the finished video file (takes minutes; only when the owner asks for it). Called again while it runs, it says how far it is. It goes into the folder the owner chose in the app, under the video's title; folder and name only if the owner asks for another place or name.", "inputSchema": {"type": "object", "properties": {"folder": {"type": "string"}, "name": {"type": "string"}}}},
    {"name": "crew", "description": "The crew's flow \"analyze\": turns a raw Among Us recording into its state file (the game second by second) with cheap agents, checked: recording (the .mp4), work (a work folder for its pictures and notes); it saves '<recording name> - state.md' in the work folder and moves nothing. It answers at once and works on by itself: then end your turn, the owner is told when it is done. A whole video is made by a skill's workflow (page Skills), not here.",
     "inputSchema": {"type": "object", "properties": {"flow": {"enum": ["analyze"]}, "recording": {"type": "string"}, "work": {"type": "string"}, "title": {"type": "string"}}}},
    {"name": "find", "description": "Find things ON SCREEN in a recording (or any video or picture file), by code on this PC: every text on a frame as numbered blocks (chat lines, cards, captions) with their words and boxes in the recording's own pixels, "
     "and over a stretch when each text first appears and how long it stays. words + from/to: the second when these words are first readable, a good second to hold, and their box (box = the strip or card they sit in, tight = text and avatar, words_box = only those words): "
     "use that box as a cut-out's crop and that second as its hold instead of guessing pixels. at alone: the numbered blocks of that frame and a picture with the numbers drawn on it, to choose one by number. "
     "in: a recording's id in the open video (or file: a path). About 0.3 s a frame read; a stretch is read every 0.5 s.",
     "inputSchema": {"type": "object", "properties": {"in": {"type": "string"}, "file": {"type": "string"}, "words": {"type": "string"}, "at": {"type": "number"}, "from": {"type": "number"}, "to": {"type": "number"}, "every": {"type": "number"}, "picture": {"type": "boolean"}}}},
]
TOOLS += [
    {"name": "fetch", "description": "Fetch real media files (sound effects, music, meme or reaction pictures, short clips, a watermark) for one line of a skill's material list: "
     "searches free libraries (and, when the skill's source option is 'free to download', YouTube), picks, downloads ONLY media within the skill's allowance (storage, "
     "source option, credits), cuts it to the useful part, measures it and files it in the skill's resources (scope skill) or the video's (scope video). Over the allowance "
     "nothing is fetched and a plain question goes to the skill's waiting list. Never make a sound or a voice yourself: fetch it, or ask the owner.",
     "inputSchema": {"type": "object", "required": ["line", "kind"], "properties": {"line": {"type": "string", "description": "what is needed and what for, e.g. 'a boom on each new card'"},
                     "kind": {"enum": ["sound", "music", "picture", "clip", "watermark"]}, "n": {"type": "integer", "minimum": 1, "maximum": 5}, "skill": {"type": "string"},
                     "scope": {"enum": ["skill", "video"]}, "video": {"type": "string", "description": "the video's folder, for scope video"}, "tags": {"type": "array", "items": {"type": "string"}}}}},
    {"name": "voice", "description": "Make a voice take with the voice service (Google's stock voices only; never imitate a real person): text, voice (a stock voice name), style (the acting in "
     "plain words), speed. The same text and settings are never paid twice. Answers the file, its length, the words speech-to-text did not hear back, and the credits. "
     "With add_at (seconds) the take is also brought into the open video and laid on the voice track there. If the service's daily limit is reached it says so: "
     "'waiting for the voice service's daily limit' - then stop; never make a voice any other way. list: true gives the stock voices.",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}, "voice": {"type": "string"}, "style": {"type": "string"}, "speed": {"type": "number", "minimum": 0.5, "maximum": 2},
                     "skill": {"type": "string"}, "add_at": {"type": "number"}, "id": {"type": "string"}, "list": {"type": "boolean"}}}},
]
TOOLS += [
    {"name": "workflow", "description": "The skill's workflow: in a skill's chat, that skill's; in a video's chat, the workflow the open video is made with (its project's skill, branch and recording: run needs nothing more). do: status (where the run stands, per box) | run (in a skill's chat: recording: the raw recording file, folder: the video's work folder; what is in the folder is reused, nothing is paid twice) | answer (answer: the owner's answer at a stop of the run: Approved, Done, Go without, Make the voice, Stop, or his own words for the script writer) | stop.",
     "inputSchema": {"type": "object", "required": ["do"], "properties": {"do": {"enum": ["status", "run", "answer", "stop"]}, "recording": {"type": "string"}, "folder": {"type": "string"}, "answer": {"type": "string"}}}},
    {"name": "my_skill", "description": "Your OWN skill text (your instructions when the workflow runs you), on the branch the owner is on. do: read | rule (text: one short rule the owner taught you, where the skill keeps learnt rules; reach: option = you may do it where it fits, the usual one | when = only in the case you name in when | always = in every video, only when he said so; reason: why he wanted it) | replace (old: a piece of the text that is there exactly once, new: what it becomes) | write (text: the whole new skill text). Change only what the owner asked; keep the answer forms the app reads.",
     "inputSchema": {"type": "object", "required": ["do"], "properties": {"do": {"enum": ["read", "rule", "replace", "write"]}, "old": {"type": "string"}, "new": {"type": "string"}, "text": {"type": "string"}, "reach": {"enum": ["option", "when", "always"]}, "when": {"type": "string"}, "reason": {"type": "string"}}}},
    {"name": "run_my_step", "description": "Runs YOUR step alone, on a video's work folder, with what the earlier steps left there (the script, the voice, the video). It waits until your step is done and answers what you did. folder: the work folder; recording: the raw recording (needed by the steps before the video exists).",
     "inputSchema": {"type": "object", "properties": {"folder": {"type": "string"}, "recording": {"type": "string"}}}},
]
TOOLS += [
    {"name": "skill_ops", "description": "The skill the owner builds beside this chat, as data. do: read (the whole skill: resources, agents, what each reads and gives) | change (ops: a list, all of them or none: {op: agent.add, agent} {op: agent.set, id, set} {op: agent.delete, id} {op: resource.add, resource} {op: resource.set, id, set} {op: resource.delete, id} {op: move, id, x, y} {op: rule.add, id, text, reach: option|when|always, when: the case, reason} {op: rule.delete, id, index} {op: shape, to: short|upright|wide}: the shape of the project's new videos {op: anew}: as the first of the list, the whole workflow is built again from scratch and the one of now is put among the earlier ones). An agent: id, name, kind one|crew|tool, model sonnet (opus only with his_words beside op: the person's own sentence that asks for it), fresh true (a reviewer that reads everything as if for the first time, every time), reads [resource ids], steps [{works [text], gives [resource ids], after: a gated resource id or null}], instructions. A resource: id, name, type variable|made, kind text|list|video|sound|change|log, gate true|false.",
     "inputSchema": {"type": "object", "required": ["do"], "properties": {"do": {"enum": ["read", "change"]}, "ops": {"type": "array", "items": {"type": "object"}}}}},
    {"name": "propose", "description": "Puts small changes of the project before the owner; he says yes or no on the page, nothing is changed by this. proposals: [{about: id of the agent or resource, kind: a few words, text: what and why in one or two plain sentences, videos: [titles it comes from], ops: [op, ...] or empty when the app cannot do it itself}].",
     "inputSchema": {"type": "object", "required": ["proposals"], "properties": {"proposals": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["text"]}}}}},
]
_n = {"type": "array", "minItems": 1, "maxItems": 16, "items": {"type": "number"}, "description": "seconds of the finished video"}
TOOLS += [                                                                     # of the one who makes a workflow out of a finished video (engine/flow_maker.py)
    {"name": "found", "description": "What was found in the finished video. layer: picture | text | movement | joins | telling | sound: everything about it, over the whole video. from, to: only these seconds. Nothing given: what the whole video is, and its words. Long ones come in parts.", "inputSchema": {"type": "object", "properties": {"layer": {"enum": ["picture", "text", "movement", "joins", "telling", "sound"]}, "from": {"type": "number"}, "to": {"type": "number"}, "part": {"type": "integer"}}}},
    {"name": "stills", "description": "See the finished video at these seconds, side by side in one picture (at most 16; four or fewer are shown large; seconds close together show how something moves).", "inputSchema": {"type": "object", "required": ["at"], "properties": {"at": _n}}},
    {"name": "closer", "description": "A watcher looks at these seconds and answers one exact question about them.", "inputSchema": {"type": "object", "required": ["at", "question"], "properties": {"at": _n, "question": {"type": "string"}}}},
    {"name": "make_workflow", "description": "Your answers to the five questions: fills the seats this kind of video needs, and orders the kit of finished pieces; they are drawn at once by others, side by side. Code checks it and says what is wrong; then nothing is made. It takes the place of what stood there.", "inputSchema": {"type": "object", "required": ["kind", "shape", "told_by", "recording", "windows", "captions", "pieces"], "properties": {"kind": {"type": "string"}, "shape": {"enum": ["wide", "upright"]}, "told_by": {"enum": ["voice", "speech"]}, "recording": {"type": "boolean"}, "person": {"type": "boolean"}, "side_footage": {"type": "boolean"}, "seats": {"type": "object"}, "over": {"type": "array", "items": {"type": "array"}}, "windows": {"type": "array", "items": {"type": "object"}}, "captions": {"type": "object"}, "music": {"type": "object"}, "world": {"type": "object"}, "pieces": {"type": "array", "items": {"type": "object"}}}}},
    {"name": "kit", "description": "Waits until the pieces are drawn and shows them to you. More than six come in parts.", "inputSchema": {"type": "object", "properties": {"part": {"type": "integer"}}}},
    {"name": "mend_piece", "description": "Pieces of the kit are drawn again after your words, side by side, and shown to you. Name all that need it in one call. Each at most twice.", "inputSchema": {"type": "object", "required": ["pieces"], "properties": {"pieces": {"type": "array", "items": {"type": "object", "required": ["piece", "what"], "properties": {"piece": {"type": "string"}, "what": {"type": "string", "description": "exactly what is to be different"}}}}}}},
    {"name": "write_skill", "description": "Writes the skill of one agent: the whole text.", "inputSchema": {"type": "object", "required": ["agent", "text"], "properties": {"agent": {"type": "string"}, "text": {"type": "string"}}}},
]
HIS = {"type": "string", "description": "his own words that ask for this, copied exactly from his latest message (a whole sentence is best)"}
if os.environ.get("EDITOR_WHO") == "Lead":                                     # the assistant of the whole app (engine/lead.py): its own tools and no others
    s_, obj = {"type": "string"}, lambda must, **p: {"type": "object", "required": must, "properties": p}; files = {"type": "array", "items": s_, "description": "names of files he sent in this talk"}
    TOOLS = [
        {"name": "overview", "description": "The engine's state now. Nothing given: every video and what waits for him. video: that one with its agents, what each has made, and what waits. read (with video): the text of one thing in it, like the script.", "inputSchema": obj([], video=s_, read=s_)},
        {"name": "new_video", "description": "Makes a new video in a project. title: his name for it, cut out of his message (left out: it gets a number). words: his own words for what the video is about, if he gave any. run: true only if he wants the work to begin now.", "inputSchema": obj(["project", "his_words"], project=s_, title=s_, words=s_, files=files, run={"type": "boolean"}, his_words=HIS)},
        {"name": "attach", "description": "Gives a video files he sent, or his words for something it needs from him. to: the name of the thing it is for, only if he said it.", "inputSchema": obj(["video"], video=s_, files=files, words=s_, to=s_)},
        {"name": "run_video", "description": "Starts a video, or lets a stopped one go on.", "inputSchema": obj(["video", "his_words"], video=s_, his_words=HIS)},
        {"name": "stop_video", "description": "Stops the work on a video. Everything made is kept.", "inputSchema": obj(["video", "his_words"], video=s_, his_words=HIS)},
        {"name": "open_video", "description": "Shows a video in the app's window on the PC.", "inputSchema": obj(["video"], video=s_)},
        {"name": "note", "description": "Passes his words as a note to the agent that made the thing. text: his words, copied exactly out of his message, without the part that only says whom to tell. thing: the name of what it is about, only when the agent makes several. pieces: when his words name pieces of a crew's work (Shot 3, part 2), those names; left out otherwise. reach: video (the usual one) | kind | always; the last two only with reach_words: his own words that say so. when: for kind, his words for which videos. reason: his words for why, if he gave a reason.", "inputSchema": obj(["video", "agent", "text"], video=s_, agent=s_, text=s_, thing=s_, pieces={"type": "array", "items": s_}, reach={"enum": ["video", "kind", "always"]}, reach_words=s_, when=s_, reason=s_)},
        {"name": "settle", "description": "One thing that waits for him, by its item id, when his latest message settles it and names it. do: approve (his yes to something that waits for his approval) | answer (choice: one of its choices, or text: his own words) | not_now (he wants to leave it for later).", "inputSchema": obj(["item", "do", "his_words"], item=s_, do={"enum": ["approve", "answer", "not_now"]}, choice=s_, text=s_, his_words=HIS)},
        {"name": "ask", "description": "One short question to him when you cannot go on, with two to four choices he can tap; each is sent as his message, so it must be a full sentence that names the thing. Then end your turn.", "inputSchema": obj(["question"], question=s_, choices={"type": "array", "maxItems": 4, "items": s_})}]
BENCH = {"reference": "bench", "talk": "bench_talk", "footage": "bench_talk"}.get(os.environ.get("EDITOR_TOOLS", "").split(",")[0])      # an agent that makes a whole picture by itself: its workbench (engine/bench.py), done here, beside the agent
if "material" in os.environ.get("EDITOR_TOOLS", "").split(","): BENCH = "bench_piece"      # the same bench with free clips to look at (engine/bench_piece.py)
if BENCH: import importlib; bench = importlib.import_module(BENCH); TOOLS = list(bench.TOOLS)
if os.environ.get("HANDS"): import hand_tools; TOOLS = [t for t in TOOLS if t["name"] not in hand_tools.NAMES] + hand_tools.TOOLS + [hand_tools.VIDEO]      # an agent with all its tools, and the chat of a project (engine/hands.py)
ONLY = [x for x in os.environ.get("EDITOR_TOOLS", "").split(",") if x]          # an agent of the crew gets only what its job needs
if ONLY: TOOLS = [t for t in TOOLS if t["name"] in ONLY]
HOW = 'How they are written: send {"do": "how"} alone for the rules of every call and the list, {"do": "how", "what": "add"} for one call, or "what": a kind of thing or a property (text, image, cutout, style, place, enter, changes, effect, reveal...) for all it can have. Read that before your first change.'
for t in TOOLS: t["description"] = t["description"].replace("{EXPLAINED}", HOW if ONLY else f"The skill video-editor and {CARDS} explain them; {{\"do\": \"how\", \"what\": \"add\"}} reads one card of it.".replace("\\", "/"))      # an agent of a run can open no file: the tool reads it for it

def app(name, args):
    r = urllib.request.Request(os.environ["EDITOR_APP"] + "/tool", json.dumps({"name": name, "args": args, "who": os.environ.get("EDITOR_WHO", "")}).encode(), {"Content-Type": "application/json", "X-Key": os.environ["EDITOR_KEY"]})
    try:
        with urllib.request.urlopen(r) as a: return json.load(a)
    except urllib.error.HTTPError as e: return {"content": [{"type": "text", "text": f"Refused: {e.read().decode('utf-8', 'replace')}"}], "isError": True}
    except OSError as e: return {"content": [{"type": "text", "text": f"The video app does not answer ({e}). Is its window still open?"}], "isError": True}

def how(calls):
    """the rule cards of the calls (format/FUNCTIONS.md) and what a thing can have (the project's schema), read here for who can open no file"""
    plain = lambda t: re.sub(r"[^a-z0-9]", "", str(t).lower()); out = []
    with open(CARDS, encoding="utf-8") as h: text = h.read()
    with open(os.path.join(FORMAT, "project.schema.json"), encoding="utf-8") as h: D = json.load(h)["$defs"]
    P = re.split(r"\n(?=##+ )", text); C = [(p.splitlines()[0].lstrip("# "), p.split("\n---")[0].strip()) for p in P if p.startswith("### ")]; rules = next((p.split("\n---")[0].strip() for p in P if p.startswith("## Rules for every call")), "")
    names = "The calls and their cards:\n" + "\n".join(f"- {n}" for n, _ in C) + "\nThings and properties: " + ", ".join(D)
    for c in calls:
        w = plain(c.get("what") or "")
        if not w: out.append(rules + "\n\n" + names); continue
        hit = [t for n, t in C if plain(re.split(r"[(:]", n)[0]) == w] or [t for n, t in C if w in {plain(x) for x in re.split(r"[^A-Za-z_]+", n)}]
        hit += [f"{n}, all it can have (JSON schema): {json.dumps(d, ensure_ascii=False)}" for n, d in D.items() if w in (plain(n), plain(n) + "s")]
        out.append("\n\n".join(hit) or f"there is no '{c['what']}' here. {names}")
    return {"content": [{"type": "text", "text": "\n\n".join(out)}]}
def edited(a):
    """the tool edit: the app does it; only how the calls are written is answered here"""
    C = a.get("calls")
    try: C = json.loads(C) if isinstance(C, str) else C
    except ValueError: pass
    C = [C] if isinstance(C, dict) else C; H = [c for c in C if isinstance(c, dict) and c.get("do") == "how"] if isinstance(C, list) else []
    if H and len(H) == len(C): return how(H)
    return {"content": [{"type": "text", "text": "Refused: send how alone, without other calls. Nothing was changed."}], "isError": True} if H else app("edit", a)
def found(a):
    """the tool find, done here (code on this PC; the app is only asked where a recording's file is)"""
    import re, base64; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import find as F
    f = a.get("file")
    if not f and a.get("in"):
        o = app("edit", {"calls": [{"do": "show", "what": a["in"]}]}); t = "\n".join(c.get("text", "") for c in o.get("content", [])); m = re.search(r'"file": "([^"]+)"', t)
        if not m: return {"content": [{"type": "text", "text": f"Refused: no recording '{a['in']}' in the open video. {t[:300]}"}], "isError": True}
        f = m[1]
    if not f or not os.path.exists(f): return {"content": [{"type": "text", "text": f"Refused: no such file: {f}"}], "isError": True}
    try:
        if a.get("words"):
            r = F.find(f, a["words"], a.get("from"), a.get("to"), a.get("at") if a.get("from") is None else None, float(a.get("every") or 0.5))
            if not r["found"]: return {"content": [{"type": "text", "text": f"Not found: '{a['words']}' (best likeness {r['best_score']} at {r['best_at']} s). Look at the numbered blocks of a frame (at) and choose one."}]}
            out = [{"type": "text", "text": f"'{a['words']}' is on screen as \"{r['text']}\": readable from {r['first']} s to {r['last']} s; hold at {r['at']} s. box {r['box']} ({r['kind']}), tight {r['tight']}, words_box {r['words_box']}; block {r['n']} at {r['at']} s. Likeness {r['score']}."}]
            t = r["at"]
        elif a.get("from") is not None:
            T = F.texts(f, float(a["from"]), float(a.get("to") or a["from"] + 10), float(a.get("every") or 0.5))
            return {"content": [{"type": "text", "text": "\n".join(f"{x['first']}-{x['last']} s: {x['text'][:100]}  box {x['box']}{' (moves)' if x['moves'] else ''}" for x in T) or "no text"}]}
        else:
            t = float(a.get("at") or 0); d = F.at(f, t); out = [{"type": "text", "text": f"Frame {t} s ({d['size'][0]} x {d['size'][1]}):\n" + F.listing(d["cands"])}]
        if a.get("picture", not a.get("words")): out.append({"type": "image", "data": base64.b64encode(F.marked(f, t)).decode(), "mimeType": "image/jpeg"})
        return {"content": out}
    except Exception as e: return {"content": [{"type": "text", "text": f"find failed: {e}"}], "isError": True}

def _say(text, err=False): return {"content": [{"type": "text", "text": text}], **({"isError": True} if err else {})}
def fetched(a):
    """the tool fetch, done here (code on this PC, a cheap model picks)"""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import finder, credits as C
    v = a.get("video")
    if v and not os.path.isfile(os.path.join(str(v), "project.json")): return _say("video must be the folder of a video (the folder that holds its project.json)", True)
    try:
        r = finder.fetch(a["line"], a["kind"], int(a.get("n") or 1), skill=a.get("skill"), video=a.get("video"), scope=a.get("scope") or ("video" if a.get("video") and not a.get("skill") else "skill"), tags=a.get("tags") or ())
    except Exception as e: return _say(f"fetch failed: {type(e).__name__}: {str(e)[:300]}", True)
    L = [f"- {x['id']} ({x['kind']}): {x['description']} [{x.get('licence') or 'licence unknown'}; {x['size_mb']} MB] {x['path']}" for x in r["got"]]
    t = (f"Fetched {len(r['got'])} file(s), {r['mb']} MB, {C.show(r.get('credits', 0))}:\n" + "\n".join(L)) if r["got"] else "Nothing fetched."
    if r["refused"]: t += "\nOver the allowance (a question went to the skill's waiting list): " + "; ".join(r["refused"])
    if r["problems"]: t += "\nProblems: " + "; ".join(r["problems"][:5])
    return _say(t)
def voiced(a):
    """the tool voice, done here: the voice service by code; laid into the open video by the app's own edit calls"""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import voice as V, credits as C, time
    if a.get("list"): return _say("Stock voices: " + ", ".join(f"{v['name']} ({v['about']})" for v in V.service("google").voices()))
    if not a.get("text") or not a.get("voice"): return _say("voice needs text and voice (a stock voice name; list: true lists them)", True)
    try: r = V.make(a["text"], a["voice"], a.get("style", ""), float(a.get("speed") or 1.0), skill=a.get("skill"), video=a.get("video") or ("chat " + time.strftime("%Y-%m-%d")))   # the credits of the day's chat voices count as one video
    except V.VoiceStopped as e: return _say(f"No voice: {e}. Nothing was made; do not make a voice any other way.", True)
    t = f"Voice take {r['file']}: {r['length']} s, {r['chars']} characters, {C.show(r['credits'])}{'' if r['paid'] else ' (made before: not paid again)'}." + (f" Not heard back by speech-to-text: {' '.join(r['not_heard'])}" if r.get("not_heard") else "")
    if a.get("add_at") is not None:
        rid = a.get("id") or "vo_" + os.path.splitext(os.path.basename(r["file"]))[0][:12]
        o = app("edit", {"calls": [{"do": "bring_in", "id": rid, "file": r["file"], "type": "voice", "text": V.spoken_words(r["text"])}, {"do": "add", "to": "voice", "kind": "voice", "id": "line_" + rid[3:], "resource": rid, "start": float(a["add_at"])}]})
        t += "\n" + "\n".join(c.get("text", "") for c in o.get("content", []))
    return _say(t)

ONE = threading.Lock()
def _out(o):
    with ONE: print(json.dumps(o, ensure_ascii=False), flush=True)
def main():
    sys.stdin.reconfigure(encoding="utf-8"); sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    for l in sys.stdin:
        try: q = json.loads(l)
        except ValueError: continue
        if "id" not in q: continue
        m, p = q.get("method"), q.get("params") or {}; out = {"jsonrpc": "2.0", "id": q["id"]}
        if m == "initialize": out["result"] = {"protocolVersion": p.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "editor", "version": "1"}}
        elif m == "tools/list": out["result"] = {"tools": TOOLS}
        elif m == "tools/call" and BENCH: out["result"] = bench.do(p.get("name"), p.get("arguments") or {}, os.environ.get("EDITOR_WHO", "")) if p.get("name") in bench.NAMES else _say("there is no such tool", True)
        elif m == "tools/call" and os.environ.get("HANDS"):                    # side by side: a slow search never holds up a voice
            threading.Thread(target=lambda o=out, n=p.get("name"), a=p.get("arguments") or {}: _out({**o, "result": hand_tools.apart(n, a) if n in hand_tools.NAMES else app(n, a)}), daemon=True).start(); continue
        elif m == "tools/call": out["result"] = {"edit": edited, "find": found, "fetch": fetched, "voice": voiced}.get(p.get("name"), lambda x, n=p.get("name"): app(n, x))(p.get("arguments") or {})
        elif m == "ping": out["result"] = {}
        else: out["error"] = {"code": -32601, "message": f"unknown: {m}"}
        _out(out)

if __name__ == "__main__": main()
