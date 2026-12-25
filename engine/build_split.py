# A WORKFLOW WHOSE AGENTS ARE SPLIT BY WHAT RELIES ON WHAT (25 December 2026; the owner refused "Writer, Drawer": "It has to be splited in order to achieve the
# flexbility when just started out. The split depends on what rely on what"). engine/build_from_reference.py calls it for a reference filmed inside a game that the
# app can film itself.
#   PARTS  every sort of judgement such a video can need, each with what it cannot start without. A part is there when the reference has its layer.
#   shape  CODE: the parts the reference needs -> resources, agents, their order. Nobody writes an order down: it follows from who reads whom.
#          Who puts something on the picture gives a CHANGE LOG beside its work, and whoever comes after on the same picture reads it (engine/flow_tools_short.py).
#   The orders of the agents lie in engine/kinds/<kind>/*.md: the same for every reference; how THIS reference does it is written behind them by the strong model.
import json, os
import safe
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); KIND = os.path.join(HERE, "kinds", "minecraft")
FILMS = "The app films it in the game, nobody plays"
def order(i):
    with open(os.path.join(KIND, i + ".md"), encoding="utf-8") as h: return h.read().strip()
def shelf(kind):
    """the app's own cards, one line each"""
    return "\n".join(f"- {c['id']}: {c['what']}; {round(c.get('seconds') or 0, 1)} s; for {c.get('fits', '')}" + (f"; begins: {c['looks'].split('Genres')[0][-150:].strip()}" if kind == "music" else "") for c in safe.read_json(os.path.join(APP, "resources", "cards", kind + ".json"), []) or [])
RES = {  # id: (name, kind, what it is)
    "wish": ("What it is about", "text", "the subject of this video, in a sentence or two"), "facts": ("The facts", "text", "numbers and facts it may use, one a line"),
    "script": ("Script", "text", "only the spoken words, one sentence on each line"), "voice_order": ("Voice order", "text", "how the voice service shall speak it"), "voice": ("Voice", "sound", "the narrator"), "seconds": ("Seconds of the words", "text", "on which picture every word begins"),
    "plan": ("Shot plan", "list", "the sums, the places, and shot by shot what is seen, with wishes for Effects"), "places": ("Places", "text", "the code of each place, and what stands where"), "place_pics": ("Pictures of the places", "list", "three pictures of each place"),
    "shots": ("Shots", "text", "for every shot the function that films it"), "anim_log": ("Animator's change log", "text", "what is where on the picture, from which picture to which; what others must not cover"), "stills": ("Stills of the shots", "list", "four pictures of every shot"), "overview": ("All shots on one page", "list", "two small pictures of every shot"), "still_check": ("Remarks on the stills", "list", "faults in the stills"),
    "film": ("Filmed pictures", "list", "every picture as the game gave it"), "effects": ("Effects", "text", "the line \"Received: ...\", then one JSON object for each effect and sound"), "fx_log": ("Effects' change log", "text", "what was laid over the picture, where and when"),
    "subs": ("Subtitles", "text", "the line \"Received: ...\", then the words | row | stressed word"), "subs_log": ("Subtitles' change log", "text", "where every subtitle stands"), "music": ("Music", "text", "the chosen piece, as JSON"),
    "video": ("The video", "video", "with voice, music, sounds and subtitles"), "sheet": ("Sheet of the video", "list", "two pictures a second"), "measures": ("Measures", "text", "what code measured, also against the earlier videos"),
    "look_orders": ("Moments to look at", "list", "the moments the reviewer wants watched, each with a question"), "moments": ("Strips of the moments", "list", "twelve pictures of each moment"), "seen": ("What the watchers saw", "text", "their answers"), "verdict": ("Verdict of the reviewer", "text", "does it match the reference, and the faults")}
one = lambda i, name, model, reads, gives, works, **k: {"id": i, "name": name, "kind": "one", "model": model, "steps": [{"works": [works], "gives": gives, "reads": reads, **({"check": k.pop("check")} if "check" in k else {})}], **k}
code = lambda i, name, tool, reads, gives, works: {"id": i, "name": name, "kind": "tool", "tool": tool, "steps": [{"works": [works], "gives": gives, "reads": reads}]}
yes = lambda f, A: True
def PARTS(A):
    """(when it is needed, the part). reads: everything it would use if it is there; what is not there is left out"""
    voice = {"id": "speaker", "name": "Voice", "kind": "one", "model": "haiku", "effort": "low", "steps": [{"works": ["order the voice for this script"], "gives": ["voice_order"], "reads": ["script"]}, {"works": ["speak it and time every word"], "gives": ["voice", "seconds"], "reads": ["script", "voice_order"], "tool": "ms_voice"}]}
    rev = ["script", "fx_log", "measures", "sheet", "video"]      # not the plan and the long logs: they were 60% of what it read, and it judges what is seen
    reviewer = {"id": "reviewer", "name": "Final reviewer", "kind": "one", "model": "opus", "effort": "medium", "finds": "send_back", "sees": ["sheet"], "steps": [{"works": ["JOB 1: name the moments your watchers shall look at"], "gives": ["look_orders"], "reads": rev, "check": "ms_orders"}, {"works": ["JOB 2: hold the video against the reference and say what is whose fault"], "gives": ["verdict"], "reads": [*rev, "seen"]}]}
    return [
        (lambda f, A: f["spoken"] != "nobody" and A.get("words") != "I give the finished words", one("writer", "Writer", "opus", ["wish", "facts"], ["script"], "write the words", check="ms_script", effort="medium")),
        (lambda f, A: f["spoken"] != "nobody", voice),
        (yes, one("planner", "Planner", "sonnet", ["script", "seconds"], ["plan"], "plan every shot on its words", check="ms_plan", effort="medium")),
        (yes, one("set_builder", "Set builder", "sonnet", ["plan"], ["places"], "write the code of every place", check="mc_sets", effort="medium")),
        (yes, code("build", "Builds the places", "mc_places", ["plan", "places"], ["place_pics"], "builds the places in the game and pictures them")),
        (yes, one("animator", "Animator", "sonnet", ["plan", "seconds", "places", "place_pics"], ["shots", "anim_log"], "film every shot: camera and action", check="ms_anim", mender="haiku", sees=["place_pics"], effort="medium")),
        (yes, code("still", "Films the stills", "ms_stills", ["plan", "seconds", "place_pics", "shots", "anim_log"], ["stills", "overview"], "films four stills of every shot that changed")),
        (yes, one("checker", "Stills checker", "sonnet", ["stills", "plan"], ["still_check"], "look at every strip before the others build on it", sees=["stills"], finds="send_back", back=["animator", "set_builder", "planner"], effort="medium")),
        (yes, code("filmer", "Films the shots", "mc_shoot", ["plan", "seconds", "place_pics", "shots", "still_check"], ["film"], "films every picture of the shots that changed")),
        (yes, one("fx_maker", "Effects", "sonnet", ["plan", "seconds", "anim_log", "overview", "still_check"], ["effects", "fx_log"], "lay jokes, counts, signs and sounds where they land and cover nothing", check="ms_fx", sees=["overview"], effort="medium")),
        (lambda f, A: f["captions"] != "none", one("subtitles", "Subtitles", "haiku", ["seconds", "anim_log", "fx_log"], ["subs", "subs_log"], "lay the spoken words so that they cover nothing the others made", check="ms_subs", effort="low")),
        (lambda f, A: f["music"], one("music_chooser", "Music chooser", "haiku", ["script"], ["music"], "choose the piece under the voice from the app's shelf", check="ms_music", effort="low")),
        (yes, code("cutter", "Cut", "ms_cut", ["plan", "seconds", "voice", "place_pics", "shots", "film", "anim_log", "effects", "subs", "music"], ["video", "sheet", "measures"], "lays everything into one video and measures it")),
        (yes, reviewer),
        (yes, code("strips", "Strips of the moments", "ms_moments", ["look_orders", "video"], ["moments"], "lays each moment the reviewer named on a strip")),
        (yes, {"id": "watchers", "name": "Watchers", "kind": "crew", "model": "haiku", "effort": "low", "crew": {"rule": "one subagent per given picture", "size": "", "jobs": []}, "steps": [{"works": ["answer the reviewer's question about your moment"], "gives": ["seen"], "reads": ["moments"]}]})]
LEARNS = ("writer", "speaker", "planner", "set_builder", "animator", "fx_maker", "subtitles", "music_chooser", "reviewer")      # who is told how THIS reference does it
def numbers(f, A, long, t=None):
    """what stays the same in every video, from the reference where code measured it"""
    n = {"seconds": min(45, max(24, long)), "pace": 160, "sub_y": 62, "sub_px": 56, "sub_colour": "#FFFFFF", "stress_colour": "#FFE14D", "camera": [0.02, 0.9], "music_under": 17, "voice": "Puck"}
    if f.get("pace"): n["pace"] = max(140, min(190, f["pace"]))
    return n
def shape(f, A, texts, long):
    P = [p for when, p in PARTS(A) if when(f, A)]; made = {g for p in P for s in p["steps"] for g in s["gives"]}; given = []
    if "script" in made: given = ["wish"] + ["facts"] * (f["facts"] == "yes" and A.get("facts") != "The app may use what is commonly known")
    elif f["spoken"] != "nobody": given = ["script"]
    have = made | set(given); N = numbers(f, A, long); R, G = [], []; rank = {x: 0 for x in given}; at = {}
    fixed = {"speaker": [("THE NARRATOR", f"Voice: {N['voice']}\nCharacter: a dry, quick narrator who takes every absurd thing completely seriously; clear, close to the microphone, small pauses only before a turn\nPace: {N['pace']}")], "planner": [("Measures of the game and the rule of sizes", order("sizes"))], "set_builder": [("The card for places", order("card_places"))], "animator": [("The card for shots", order("card_shots"))],
             "fx_maker": [("THE SOUNDS OF THE APP", shelf("sounds"))], "music_chooser": [("THE MUSIC OF THE APP", shelf("music"))], "cutter": [("The numbers of this kind", json.dumps(N))], "reviewer": [("THE REFERENCE, as watchers saw it", texts.get("_reference") or "(not given)")]}
    names = {"speaker": "voice", "fx_maker": "effects", "music_chooser": "music", "checker": "stills_checker", "watchers": "watcher"}
    for p in P:
        for s in p["steps"]: s["reads"] = [x for x in s["reads"] if x in have]
        p["reads"] = list(dict.fromkeys(x for s in p["steps"] for x in s["reads"] if x not in {g for q in p["steps"] for g in q["gives"]})); p["breaks"] = "retry_once"
        if "sees" in p: p["sees"] = [x for x in p["sees"] if x in have]
        if p["kind"] != "tool": p["instructions"] = order(names.get(p["id"], p["id"])) + (f"\n\n## HOW VIDEOS OF THIS KIND DO IT (from the reference)\n{texts[p['id']]}" if texts.get(p["id"]) else ""); p["tools"] = []
        p["fixed"] = [{"name": n, "text": t} for n, t in fixed.get(p["id"], [])]
    ids = [p["id"] for p in P]
    for p in P:
        if p["id"] == "reviewer": p["back"] = [i for i in ids if i in LEARNS and i != "reviewer"]
    while len(at) < sum(len(p["steps"]) for p in P):                           # the order follows from who reads whom
        for p in P:
            for n, s in enumerate(p["steps"]):
                if (p["id"], n) in at or (n and (p["id"], n - 1) not in at) or not all(x in rank for x in s["reads"]): continue
                at[(p["id"], n)] = k = max([rank[x] for x in s["reads"]] + [0]) + 1; rank.update({g: k for g in s["gives"]})
    rows = {}
    for i in sorted(rank, key=lambda x: rank[x]): k = rank[i]; y = rows[k] = rows.get(k, -1) + 1; name, kind, about = RES[i]; R.append({"id": i, "name": name, "type": "variable" if i in given else "made", "kind": kind, "gate": i == "script" and i in made, "about": about, "x": 520 * k, "y": 60 + 170 * y})
    rows = {}
    for p in P: k = at[(p["id"], 0)]; y = rows[k] = rows.get(k, -1) + 1; G.append({**p, "x": 520 * k - 260, "y": 60 + 170 * y})
    L = {"words": "script", "drawn": "shots", "captions": "subs" if "subs" in have else "video", "music": "music" if "music" in have else None, "frame": "video", "effects": "effects"}
    return {"resources": R, "agents": G, "shape": f["shape"]}, {k: v for k, v in L.items() if v}
