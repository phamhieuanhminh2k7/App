# WHEN A NEED HAS NO OWNER: how a workflow that exists gets a new agent, and how it loses one again (25 December 2026).
#   A NEED is something wanted that no agent of the project gives. It comes from: a note (note), a reviewer's fault nobody makes (fault), an agent asked for what it
#   cannot make (request), a layer of a new reference nobody gives (reference), one agent whose notes are two different judgements (split).
#   THE RULE: the first time the nearest agent tries it and it is written down; the second time, or at once when he asks for an agent, ONE new agent (Sonnet, an empty
#   library) is added ON A BRANCH: videos that exist stay as they are; the video that asked goes over to the branch. He undoes it in one step, or it goes into main
#   by itself after two finished videos in which it worked. An added agent that had nothing to do in three videos in a row is laid aside, with all it has.
#   Who owns a note is decided by CODE from one short form a cheap reader fills: WHICH LAYER, and WHICH SORT OF CHANGE. The reader never names an agent.
#   Where the layers lie: the project's "built" (engine/build_from_reference.py writes it); a project without it gets it once from a cheap reader (layers_of).
#   take_note, take_fault, take_request, take_reference are the doors; everything is kept in the project's file (learn.unowned), signed like the rest.
import json, os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import flow_skill as FS, build_from_reference as B
import flow_tools as T
from flow import Refused
AGAIN, STAYS, IDLE = 2, 2, 3                                                   # times a need comes before an agent is added; finished videos before a branch goes into main; videos in a row with nothing to do

# ---------- the layers a video can have, and what each new agent would be ----------
#   near: whose thinking is closest, in order. film: how its work reaches the film (drawn = a drawn layer; chosen = a file of the app's shelf; words = text the others read)
LAYERS = {
    "words": {"what": "what is said or written as the story", "near": ["words"], "film": "words", "name": "Writer"},
    "cuts": {"what": "which footage is shown, order, length of a piece", "near": ["cuts", "drawn"], "film": None, "name": "Cutter"},
    "drawn": {"what": "drawn pictures, charts, cards, titles, labels", "near": ["drawn", "words"], "film": "drawn", "name": "Drawer"},
    "captions": {"what": "the spoken words written on screen: how they look, come and move", "near": ["drawn", "words", "cuts"], "film": "drawn", "name": "Caption animator"},
    "effects": {"what": "effects over the picture: flashes, shakes, particles, light, marks that hit", "near": ["drawn", "cuts"], "film": "drawn", "name": "Effects"},
    "joins": {"what": "how one picture goes over into the next", "near": ["cuts", "drawn"], "film": "drawn", "name": "Transitions"},
    "colour": {"what": "the colours and the mood of the whole picture", "near": ["drawn", "cuts"], "film": "drawn", "name": "Colour"},
    "brand": {"what": "a logo, a name, an end card that comes back in every video", "near": ["drawn", "words"], "film": "drawn", "name": "Brand"},
    "music": {"what": "music under the video", "near": ["words", "cuts", "drawn"], "film": "chosen", "name": "Music chooser"},
    "sounds": {"what": "single sounds on moments", "near": ["drawn", "cuts"], "film": None, "name": "Sounds"},
    "voice": {"what": "how the voice sounds and speaks", "near": ["words"], "film": None, "name": "Voice"},
    "text beside": {"what": "words that go with the video but are not in it: a title for the page, a description, tags", "near": ["words", "drawn", "cuts"], "film": "words", "name": "Page text"}}
CHANGES = {"value": "more or less of what is there: size, colour, place, faster, longer, shorter, on, off", "again": "the same thing, done better or differently", "new": "something that is not there at all, or a way of behaving it does not have yet"}
CODE_CAN = {"captions": ("caption_size", "caption_colour", "caption_place", "captions"), "frame": ()}      # what the film's box can set by a number, without anybody
OUTRIGHT = re.compile(r"\b(add|make|give me|i (?:want|need)|create|hire|get)\b[^.?!]{0,30}\b(an?|another|new)\b[^.?!]{0,24}\bagents?\b|\bagent (?:for|who|that)\b", re.I)
READ = """A user wrote a note about a finished video. Fill the form, one entry for each separate wish (most notes hold one). You decide nothing and name no agent.
{"wishes": [{"words": "his own words for this wish, copied", "layer": "one of: %s", "change": "one of: %s", "thing": "the thing in the video it is about, at most 5 words"}]}
The layers:
%s
The sorts of change:
%s
What is in the video now, by layer: %s
%sTHE NOTE%s: "%s"
"new" only when the video has no such thing now, or the thing would have to do what it does not do at all. Praise or a question holds no wish: {"wishes": []}. Answer with only the JSON."""

# ---------- the project's memory ----------
def built(d): return d.get("built") or {}
def needs(d): return ((d.get("learn") or {}).get("unowned")) or []
def _needs(d): return d.setdefault("learn", {}).setdefault("unowned", [])
def layers_of(name, ask=None, branch=None):
    """{layer: resource id} of this project as the branch has it. A project nobody built here is read once by a cheap reader and remembered"""
    d = FS.read(name); L = dict(built(d).get("layers") or (d.get("learn") or {}).get("layers") or {}); o = FS.on(d, branch if branch in d["branches"] else None); have = {r["id"] for r in o["resources"]}
    if not L:
        if not ask: raise Refused("nobody has said yet which thing of this project holds which layer")
        lines = "\n".join(f"{r['id']}: {r['name']} ({r['kind']}). {r['about'][:120]}" for r in o["resources"] if any(r["id"] in s["gives"] for a in o["agents"] for s in a["steps"]))
        a = B.json_of(ask("haiku", "Things made in a workshop for videos:\n" + lines + "\nWhich thing holds which layer of the finished video? Layers:\n" + "\n".join(f"{k}: {v['what']}" for k, v in LAYERS.items()) + "\nAnswer with only JSON {\"layer\": \"id\"}; leave out a layer that nothing here holds.", "layers")); L = {k: v for k, v in a.items() if k in LAYERS and v in have}
        FS.change(name, lambda x: x.setdefault("learn", {}).__setitem__("layers", L), "which thing holds which layer was read once")
    for x in needs(d):                                                         # what was added since, on this branch or in main
        if x.get("agent") and x.get("resource") in have: L[x["layer"]] = x["resource"]
    return {k: v for k, v in L.items() if v in have}
def owner(o, L, layer):
    """-> (agent, resource) that holds a layer, or (None, None)"""
    g = L.get(layer); return next(((a, g) for a in o["agents"] for s in a["steps"] if g and g in s["gives"]), (None, None))
def nearest(o, L, layer):
    """whose thinking is closest: an agent that is a model and hears words"""
    for l in [*LAYERS[layer]["near"], *L]:
        a, g = owner(o, L, l)
        if a and a["kind"] != "tool": return a, g
    a = next((a for a in o["agents"] if a["kind"] != "tool" and any(s["gives"] for s in a["steps"])), None); return (a, next(g for s in a["steps"] for g in s["gives"])) if a else (None, None)
def read_note(text, L, o, ask, at=None):
    """the note -> [{words, layer, change, thing}], only with words the form may hold; what cannot be read is asked once more, then it is "again" on nothing"""
    R = {r["id"]: r["name"] for r in o["resources"]}; now = "; ".join(f"{k}: yes ({R.get(v, v)})" for k, v in L.items()) + ". Not in it: " + ", ".join(k for k in LAYERS if k not in L)
    p = READ % (" | ".join(LAYERS), " | ".join(CHANGES), "\n".join(f"- {k}: {v['what']}" for k, v in LAYERS.items()), "\n".join(f"- {k}: {v}" for k, v in CHANGES.items()), now, "", f" (written at second {at})" if at is not None else "", str(text).replace('"', "'")[:1500])
    for _ in range(2):
        try: W = B.json_of(ask("haiku", p, "read the note")).get("wishes")
        except ValueError: continue
        if isinstance(W, list) and all(isinstance(w, dict) and w.get("layer") in LAYERS and w.get("change") in CHANGES for w in W): return [{"words": " ".join(str(w.get("words") or text).split()), "layer": w["layer"], "change": w["change"], "thing": str(w.get("thing") or "")[:60]} for w in W]
    raise Refused("the note could not be read: say it in other words")
def decide(o, L, w):
    """THE decision, by code: who takes this wish -> {"how": owned | code | unowned, agent, resource}"""
    a, g = owner(o, L, w["layer"])
    if a and a["kind"] != "tool": return {"how": "owned", "agent": a["id"], "resource": g}
    if a and w["change"] == "value" and w["layer"] in CODE_CAN: return {"how": "code", "agent": a["id"], "resource": g}
    n, r = nearest(o, L, w["layer"]); return {"how": "unowned", "agent": n and n["id"], "resource": r}

# ---------- the rule ----------
def remember(name, layer, words, source, video="", tried=None):
    """one more time that this need came up -> the need as it stands now"""
    def fn(d):
        N = _needs(d); x = next((x for x in N if x["layer"] == layer), None)
        if not x: x = {"layer": layer, "state": "open", "times": []}; N.append(x)
        same = next((y for y in x["times"] if y["video"] == video and y["words"] == words and y["source"] == source), None)      # one note sent twice is one time
        if not same: x["times"].append({"at": round(time.time(), 2), "video": video, "source": source, "words": words[:500], **({"tried": tried} if tried else {})}); FS.line(d, f"nobody here gives {layer}: \"{words[:80]}\" ({source}{', ' + video if video else ''}), time {len(x['times'])}")
        return json.loads(json.dumps(x))
    return FS.change(name, fn)
def due(x, outright=False):
    """is it time for an agent of its own? After he took one back only his own order brings it again"""
    if LAYERS[x["layer"]]["film"] is None: return False
    n = len(x["times"]) - x.get("forget", 0); return bool(outright or (x["state"] != "refused" and n >= AGAIN))
def outright(text): return bool(OUTRIGHT.search(text or ""))
def branch_name(who, d):
    b, k = f"with {who}", 2
    while b in d["branches"]: b = f"with {who} {k}"; k += 1
    return b

# ---------- the new agent ----------
HOW = {"drawn": """You give ONE drawn layer that lies over a film that is there already, as one file of JavaScript in the form you were given (THE FORM OF A DRAWING): everything stands in PIECES.always.push(function(kit){ ... }). kit.words are the words with their seconds, kit.t(i) is the second word i begins; kit.look holds the look. Give your things z from 500 up and ids that begin with "%(id)s_". Never paint the ground, never draw again what another agent drew: what is there already you get to read.%(own)s
When this video needs nothing from you, answer with the one word: nothing.""",
       "chosen": """You choose ONE file from the shelf below (YOUR OWN RESOURCE: The shelf). You never make sound. Answer with only this JSON: {"card": "id from the shelf", "db": -20, "from": 0, "why": "at most 15 words"}. db is how loud it lies under the film: -26 to -20 under a voice, -16 to -12 in a film without words. from is the second of the piece where it begins.
You cannot hear it: its mood is from its title and was measured, so say what you are unsure of in "why". When this video needs nothing from you, answer with the one word: nothing.""",
       "words": """You write a text that goes with the video. Give only that text, ready to use. When this video needs nothing from you, answer with the one word: nothing."""}
OWN_CAPTIONS = "\nThe captions are YOURS now: put window.OWN_CAPTIONS = true; as the first line of your file, and draw every spoken word yourself, in the place and strip the app used (kit.look.caption_place of the height, kit.look.caption_size), at its second, at most 4 words at a time, never two groups at once."
def shelf():
    L = B.safe.read_json(os.path.join(B.APP, "resources", "cards", "music.json")) or []; return "\n".join(f"{c['id']} | {c['what']} | {c['fits']} | not for {c['not_for']} | {c['looks'][:150]}" for c in L)
def new_agent(d, o, L, layer, times):
    """-> the ops that add it: what it gives, itself, and the film reading it. Its order is made by code: what the layer is, his words, what others hold, the form"""
    K = LAYERS[layer]; film = next((a for a in o["agents"] if a.get("tool") == "ref_film"), None); ids = {x["id"] for x in o["resources"] + o["agents"]}; i = FS.fresh_id(re.sub(r"\W+", "_", K["name"].lower()), ids | {"x"}) if re.sub(r"\W+", "_", K["name"].lower()) not in ids else FS.fresh_id(K["name"] + " two", ids); g = FS.fresh_id("layer " + layer, ids | {i}); R = {r["id"]: r for r in o["resources"]}
    if not film and K["film"] in ("drawn", "chosen"): raise Refused(f"this workflow has no box that lays a new layer into the film, so an agent for {layer} could not reach the video")
    reads = [x for x in (film["reads"] if film else [L.get("words")]) if x in R and R[x]["kind"] in ("text", "list") and x != "seen" and (K["film"] == "drawn" or R[x]["id"] != "drawing")]
    who = lambda r: next((a["name"] for a in o["agents"] for s in a["steps"] if r in s["gives"]), "the user")
    his = "\n".join(f"- \"{y['words']}\"" + (f" (about {y['video'].split('/')[-1]})" if y["video"] else "") for y in times if y["source"] in ("note", "outright")) or "- (no words of his yet: a layer of his reference that nobody gives)"
    text = (f"You are new in this workflow. You give one thing nobody gave before: {K['what']}.\n\nWHY YOU ARE HERE, in the user's own words:\n{his}\nThese were said about single videos. Take from them what he wants of this layer; the picture he spoke of is not in every video.\n\n"
            + HOW[K["film"]] % {"id": i, "own": OWN_CAPTIONS if layer == "captions" else ""} if K["film"] != "words" else f"You are new in this workflow. You give one thing nobody gave before: {K['what']}.\n\nWHY YOU ARE HERE, in the user's own words:\n{his}\n\n" + HOW["words"])
    text += "\n\nWHAT IS NOT YOURS (leave it alone):\n" + "\n".join(f"- {LAYERS[l]['what'] if l in LAYERS else l}: {who(r)}" for l, r in L.items() if l != layer)
    fixed = [{"name": "What sort of job this is", "text": B.props_text({"new_or_chosen": "chosen from a shelf" if K["film"] == "chosen" else "new", "pieces_share": "time" + (" and space" if K["film"] == "drawn" else ""), "checked_by": "code: form and place; eyes or ears: whether it is good", "reads": "short"})}, {"name": "Its library", "text": "(empty: what he approves of your work is kept here)"}]
    fixed += [{"name": "The form of a drawing", "text": B.piece_form()}] if K["film"] == "drawn" else [{"name": "The shelf", "text": shelf()}] if K["film"] == "chosen" else []
    x = max(a["x"] for a in o["agents"]); check = {"drawn": ["ref_drawing_or_nothing"], "chosen": ["ref_choice"]}.get(K["film"])
    ops = [{"op": "resource.add", "resource": {"id": g, "name": K["name"] + "'s work", "type": "made", "kind": "text", "gate": False, "about": K["what"], "x": x - 40, "y": 470}},
           {"op": "agent.add", "agent": {"id": i, "name": K["name"], "kind": "one", "model": "sonnet", "effort": "medium", "reads": reads, "tools": [], "fixed": fixed, "steps": [{"works": [f"give {K['what']}"], "gives": [g], "after": None, **({"check": check} if check else {})}], "instructions": text, "x": x - 40, "y": 560, "breaks": "retry_once"}}]
    if film and K["film"] != "words": ops.append({"op": "agent.set", "id": film["id"], "set": {"reads": [*film["reads"], g], "x": x + 200}})
    return i, g, ops
def add(name, layer, video=None, base=None):
    """the agent on a branch of its own -> {branch, agent, resource}. base: the branch the asking video is on; the new branch starts from it"""
    d = FS.read(name); x = next(x for x in needs(d) if x["layer"] == layer); base = base if base in d["branches"] else None; o = FS.on(d, base); L = layers_of(name, branch=base)
    if x.get("agent") and any(a["id"] == x["agent"] for a in o["agents"]): return {"branch": base or FS.MAIN, "agent": x["agent"], "resource": x["resource"], "there": True}
    if x["state"] == "added" and x.get("branch") in d["branches"]: return {"branch": x["branch"], "agent": x["agent"], "resource": x["resource"], "there": True}      # another video asked for it already
    if x["state"] == "aside" and x.get("kept"): i, g, ops = x["agent"], x["resource"], back_ops(o, x)     # it was laid aside: the same one comes back, with its library and rules
    else: i, g, ops = new_agent(d, o, L, layer, x["times"])
    K = LAYERS[layer]["name"]; b = branch_name(K, d); FS.branch(name, "new", b, base)
    try: FS.apply(name, b, ops, f"{K} added on the branch \"{b}\": nobody gave {layer}, asked for {len(x['times'])} time{'s' if len(x['times']) != 1 else ''}")
    except Exception: FS.branch(name, "delete", b); raise
    def fn(e): next(y for y in _needs(e) if y["layer"] == layer).update(state="added", branch=b, agent=i, resource=g, base=base or FS.MAIN, videos=[])
    FS.change(name, fn); return {"branch": b, "agent": i, "resource": g}
def back_ops(o, x):
    film = next(a for a in o["agents"] if a.get("tool") == "ref_film"); k = x["kept"]; return [{"op": "resource.add", "resource": k["resource"]}, {"op": "agent.add", "agent": k["agent"]}, {"op": "agent.set", "id": film["id"], "set": {"reads": [*film["reads"], x["resource"]]}}]

# ---------- the video that asked ----------
def move(run, branch):
    """this video goes over to another branch. What is made stays; the new agent's step comes in, and whoever reads its work works again. Refused while somebody is at work"""
    with run.lock:
        if run.at_work(): raise Refused("somebody is at work on this video: it goes over when they are done")
        ended = run.r["ended"]; run.r["ended"] = False; run.d["branch"] = branch; run.stamp = None                # a finished video would let the new agent sleep: here it was asked for
        run.refresh()
        if run.wrong: raise Refused(run.wrong)
        run.r["ended"] = ended; run.save()
def goes_on(run):
    """after the move: what is new works, and the film again after it"""
    with run.lock:
        for k in run.S:
            a, n = run.split(k)
            U = run.S[k].get("used") or {}
            if run.S[k]["state"] == "done" and any(x not in U for x in run.needs(k)): run.recheck(k)
            elif run.S[k]["state"] == "done" and any(x not in run.Q for x in U) and n == 0: run.again(a["id"])      # it was made with something that is not in this workflow any more
        run.r["ended"] = False; run.wake()
def wake_when_free(run, seconds=1800):
    t0 = time.time()
    while run.at_work() and time.time() - t0 < seconds: time.sleep(.5)
    return not run.at_work()

# ---------- the doors ----------
def take_note(run, text, ask, at=None, on=None):
    """his note on a video, whoever it is for -> [{words, layer, how, ...}] and the note is on its way. how: owned (its agent), code (a number was set), nearest (nobody's:
    the closest agent tries, it is written down), added (nobody's again: a new agent works on it), cannot"""
    name, br = run.d["skill"], run.d.get("branch") or FS.MAIN; o = FS.on(FS.read(name), br); L = layers_of(name, ask, br); out = []
    want = outright(text)
    for w in read_note(text, L, o, ask, at):
        q = decide(o, L, w)
        if want and q["how"] != "unowned" and w["change"] == "new": q = {**q, "how": "unowned"} if owner(o, L, w["layer"])[0]["kind"] == "tool" else q
        if q["how"] == "owned": run.note(q["resource"], w["words"], at); out.append({**w, **q, "say": f"Passed on to the {agent_name(o, q['agent'])}."}); continue
        if q["how"] == "code" and (v := number_of(run, w, ask)): set_look(run, v); out.append({**w, **q, "set": v, "say": "Set, no agent was needed: " + ", ".join(f"{k.replace('_', ' ')} {x}" for k, x in v.items()) + "."}); continue
        x = remember(name, w["layer"], w["words"], "outright" if want else "note", run.name, q["agent"]); K = LAYERS[w["layer"]]
        if K["film"] is None: out.append({**w, "how": "cannot", "times": len(x["times"]), "say": f"Nobody here can give {K['what']} yet, and an agent alone could not: the app lacks the tool. It is written down."}); continue
        if not due(x, want):
            if not q["agent"]: out.append({**w, "how": "cannot", "say": "There is no agent yet that could try it."}); continue
            run.note(q["resource"], w["words"] + "\n(Nobody here has this as his job. Do what you can do of it inside your own work; what you cannot, say so in one line, and change nothing else.)", at); out.append({**w, **q, "how": "nearest", "times": len(x["times"]), "say": f"No agent has this as its job. The {agent_name(o, q['agent'])} tries it. If you want it again, I add an agent for it."}); continue
        n = add(name, w["layer"], run.name, br)
        if not wake_when_free(run): raise Refused("the video is still at work")
        move(run, n["branch"]); goes_on(run); br = n["branch"]; o = FS.on(FS.read(name), br); L = layers_of(name, branch=br); out.append({**w, "how": "added", **n, "say": f"{'You asked for it' if want else 'You wanted this before'}, so there is a new agent now: {K['name']}. It works on this video; your other videos stay as they are."})
    return out
def agent_name(o, i): return next((a["name"] for a in o["agents"] if a["id"] == i), "agent")
def number_of(run, w, ask):
    """a wish about size, colour, place or on and off of what the film's box writes -> the new numbers, or None. The model says which way; code works out the number"""
    f = run.A[next(a for a in run.A if run.A[a].get("tool") == "ref_film")]; lk = json.loads(next(x["text"] for x in f["fixed"] if x["name"] == "The look"))
    try: a = B.json_of(ask("haiku", f"A wish about the captions of a video: \"{w['words']}\". Which ONE setting is it? {{\"set\": \"size | colour | place | style | none\", \"way\": \"more | less | much more | much less | higher | lower | word by word | whole lines | off | a #rrggbb colour\"}}. none when no setting does it (a movement, an effect). Answer with only the JSON.", "which number"))
    except ValueError: return None
    way = str(a.get("way") or "").lower(); k = {"more": 1.3, "much more": 1.6, "less": .77, "much less": .62}
    if a.get("set") == "size" and way in k: return {"caption_size": round(min(.12, max(.02, lk["caption_size"] * k[way])), 4)}
    if a.get("set") == "place" and way in ("higher", "lower", "more", "less"): return {"caption_place": round(min(.92, max(.1, lk["caption_place"] + (-.12 if way in ("higher", "more") else .08))), 3)}
    if a.get("set") == "colour" and re.fullmatch(r"#[0-9a-f]{6}", way): return {"caption_colour": way.upper()}
    if a.get("set") == "style" and way in ("word by word", "whole lines", "off"): return {"captions": "none" if way == "off" else way}
def set_look(run, v):
    """for this video only: it lies with the video, and the film's box lays it over the project's look"""
    f = os.path.join(run.folder, "flow", "ref", "look.json"); os.makedirs(os.path.dirname(f), exist_ok=True); B.safe.write_json(f, {**(B.safe.read_json(f) or {}), **v}); run.again(next(a for a in run.A if run.A[a].get("tool") == "ref_film"))
def take(name, layer, words, source, video="", base=None):
    """the three doors without his words: written down, and an agent when it is time"""
    if layer not in LAYERS: raise Refused(f"there is no layer '{layer}'")
    x = remember(name, layer, words, source, video); return {"times": len(x["times"]), **(add(name, layer, video, base) if due(x) else {"branch": None})}
def take_fault(run, layer, problem, by=""): return take(run.d["skill"], layer, f"{by + ': ' if by else ''}{problem}", "fault", run.name, run.d.get("branch"))
def take_request(run, layer, wanted, by=""): return take(run.d["skill"], layer, f"{by + ' asked: ' if by else ''}{wanted}", "request", run.name, run.d.get("branch"))
def take_reference(name, form, video="a new reference"):
    """a further reference for a project that exists: which of its layers has nobody here? -> [layer]"""
    L = layers_of(name); out = []
    for i, what, by in B.layers(form):
        if i in LAYERS and i not in L: out.append({"layer": i, **take(name, i, what, "reference", video)})
    return out
def two_judgements(name, least=2):
    """an agent whose notes speak of two layers, each in at least so many videos -> [(agent, {layer: videos})]: proposed to him, never done by itself, for it splits work that is one now"""
    d = FS.read(name); out = {}
    for x in ((d.get("learn") or {}).get("judged") or []): out.setdefault(x["agent"], {}).setdefault(x["layer"], set()).add(x["video"])
    return [(a, {l: len(v) for l, v in L.items() if len(v) >= least}) for a, L in out.items() if sum(len(v) >= least for v in L.values()) >= 2]
def judged(name, agent, layer, video): FS.change(name, lambda d: d.setdefault("learn", {}).setdefault("judged", []).append({"agent": agent, "layer": layer, "video": video}))

# ---------- the way back ----------
def undo(name, layer, runs=()):
    """he does not want it: the branch goes, its videos go back to where they came from, and it does not come again by itself"""
    d = FS.read(name); x = next((x for x in needs(d) if x["layer"] == layer and x["state"] in ("added", "main")), None)
    if not x: raise Refused("no agent was added for this")
    base = x["base"] if x["base"] in d["branches"] else FS.MAIN
    if x["state"] == "main": lay_aside(name, layer, "refused"); [goes_on(r) for r in runs if r.r["state"] == "finished"]; return base
    for r in runs:
        if r.d.get("branch") == x["branch"]: wake_when_free(r); move(r, base); goes_on(r)
    FS.branch(name, "delete", x["branch"])
    def fn(e): y = next(y for y in _needs(e) if y["layer"] == layer); y.update(state="refused", forget=len(y["times"])); [y.pop(k, None) for k in ("branch", "agent", "resource", "base")]
    FS.change(name, fn, f"{LAYERS[layer]['name']} taken back: he did not want it"); return base
def finished(run, moved=None):
    """after every finished video: did the added agents have something to do? -> [(layer, what happened)]. Two videos with work: into main. Three in a row without: laid aside"""
    name = run.d["skill"]; out = []
    for x in needs(FS.read(name)):
        if x["state"] not in ("added", "main") or x["agent"] not in run.A: continue
        c = run.load_content(x["resource"], run.R[x["resource"]]["v"]) if run.R.get(x["resource"], {}).get("v") else None
        if not c: continue
        busy = not is_nothing(c["text"])
        def fn(d, l=x["layer"]): y = next(y for y in _needs(d) if y["layer"] == l); y["videos"] = [v for v in y.get("videos") or [] if v["video"] != run.name] + [{"video": run.name, "work": busy}]; return y["videos"]
        V = FS.change(name, fn)
        if x["state"] == "added" and sum(v["work"] for v in V) >= STAYS:
            FS.branch(name, "up", x["branch"]); moved and moved(name, x["branch"])
            def up(d, l=x["layer"]): next(y for y in _needs(d) if y["layer"] == l)["state"] = "main"
            FS.change(name, up, f"{LAYERS[x['layer']]['name']} stays: it worked in {STAYS} finished videos"); out.append((x["layer"], "stays"))
        elif x["state"] == "main" and len(V) >= IDLE and not any(v["work"] for v in V[-IDLE:]): lay_aside(name, x["layer"], "aside"); out.append((x["layer"], "laid aside"))
    return out
def lay_aside(name, layer, state):
    """out of main, kept whole with the project: the need coming back brings the same agent back"""
    with FS._locked(name):
        d = FS.read(name); x = next(y for y in needs(d) if y["layer"] == layer); o = FS.on(d); a, r = next(a for a in o["agents"] if a["id"] == x["agent"]), next(r for r in o["resources"] if r["id"] == x["resource"]); film = next(f for f in o["agents"] if f.get("tool") == "ref_film")
        FS.apply(name, None, [{"op": "agent.set", "id": film["id"], "set": {"reads": [i for i in film["reads"] if i != r["id"]]}}, {"op": "agent.delete", "id": a["id"]}, {"op": "resource.delete", "id": r["id"]}], f"{a['name']} laid aside: " + (f"nothing to do in {IDLE} videos in a row" if state == "aside" else "he did not want it"))
        def fn(e): y = next(y for y in _needs(e) if y["layer"] == layer); y.update(state=state, kept={"agent": a, "resource": r}, forget=len(y["times"]), videos=[])
        FS.change(name, fn)
def is_nothing(t): return bool(re.fullmatch(r"\W*nothing\W*", t or "", re.I))
@T.check_hook("ref_drawing_or_nothing")
def ref_drawing_or_nothing(job, out): return [] if all(is_nothing(out.get(g)) for g in job.gives if g in out) else B.ref_drawing(job, out)
@T.check_hook("ref_choice")
def ref_choice(job, out): return [f"'{out[g][:80]}' is no choice from the shelf in the form asked for" for g in job.gives if g in out and not is_nothing(out[g]) and not B.music_of(out[g])]
