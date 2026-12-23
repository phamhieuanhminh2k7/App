# The part "Words" (with the part "Sound" behind it) plugged into three workflows, as data in the app's own form. The other agents are read from the flow.json of each kind and stay as they are.
#   python "<this file>"   -> data story.flow.json, explainer.flow.json, talk cut.flow.json, each taken through the builder's own check (in a folder of its own, never the owner's skills)
import copy, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ME = os.path.dirname(HERE); K = os.path.dirname(ME); APP = os.path.abspath(os.path.join(K, "..", "..")); sys.stdout.reconfigure(encoding="utf-8")
os.environ.update(SKILLS_HOME=os.path.join(APP, "cache", "kinds by skill", "words as a part", "paper skills"), PROJECTS_HOME=os.path.join(APP, "cache", "kinds by skill", "words as a part", "paper projects"), APP_NOTE=os.path.join(APP, "cache", "kinds by skill", "words as a part", "paper state", "app.json"))
for k in ("SKILLS_HOME", "PROJECTS_HOME"): os.makedirs(os.environ[k], exist_ok=True)
os.makedirs(os.path.dirname(os.environ["APP_NOTE"]), exist_ok=True); sys.path[:0] = [os.path.join(APP, "engine"), os.path.join(ME, "app run")]
import make_flow as M
PARTS = ("measure", "alloc", "ground", "wordsmith", "lay", "wordeyes", "joiner", "sound", "mixer", "last"); THINGS = ("waits", "places", "place_notes", "words", "word_sheets", "word_check", "joined", "taken", "hits", "compare", "sound_ask", "sounds", "final", "last_words")
def plug(host, film, seconds, script, look, alloc, words, x0, out=()):
    """the same ten boxes behind another workflow. Only four wires change (the film, the word seconds, the script, whatever tells what the main picture shows) and two texts: where words belong in THIS kind, and how they look in it"""
    d = M.flow(); h = copy.deepcopy(host); h.pop("name", None); h["agents"] = [a for a in h["agents"] if a["id"] not in out]; h["resources"] = [r for r in h["resources"] if r["id"] in {i for a in h["agents"] for s in a["steps"] for i in s["gives"]} | {r["id"] for r in h["resources"] if r["type"] == "variable"}]
    ids = {x["id"] for x in h["agents"] + h["resources"]}; new = lambda i: "w_" + i if i in ids else i; A, R = [copy.deepcopy(a) for a in d["agents"] if a["id"] in PARTS], [copy.deepcopy(r) for r in d["resources"] if r["id"] in THINGS]; wire = {"video": film, "seconds": seconds, "script": script, "story": look, **{i: new(i) for i in THINGS}}; dx = x0 - min(a["x"] for a in A)
    for r in R: r["id"] = new(r["id"]); r["x"] += dx; r.get("asked_by") and r.update(asked_by=new(r["asked_by"]))
    for a in A:
        a["id"] = new(a["id"]); a["x"] += dx; a["reads"] = list(dict.fromkeys(wire.get(i, i) for i in a["reads"])); a.get("back") and a.update(back=[new(i) for i in a["back"]])
        for s in a["steps"]: s["gives"] = [new(i) for i in s["gives"]]
        if a["name"] == "Allocator": a["instructions"] = alloc + a["instructions"][a["instructions"].index("\n\nAnswer with one JSON"):]
        if a["name"] == "Words": a["instructions"] = a["instructions"].replace(a["instructions"][a["instructions"].index("- \"look\""):a["instructions"].index("- An insert takes")], words)
    return {"resources": h["resources"] + R, "agents": h["agents"] + A}
load = lambda *p: json.loads(M.read(*p))
EXPLAINER_ALLOC = """You give out places in a finished short 2D explainer: drawn figures and cut-open views act every sentence. In such a film the picture hardly ever waits (code measured it), so a place always costs a drawing: give the words only 2 places, 3 at most, and only sentences a drawing cannot show or shows worse:
- the question that turns the story ("so who pulls the strings?", "but why bother?"): nothing happens in it, somebody asks;
- a "not" ("you never ask it to"): one cannot draw what is not there;
- a number or a name that has to be kept in mind;
- the last sentence, when the joke lies in the words.
Never the first sentence (the drawing is the hook), never a sentence in which a mechanism works for the first time: the drawing is the explanation. Read the picture plan: what a shot shows for the first time stays.
A place is 0.9 to 3 seconds, a whole sentence or the piece up to a comma, at least 1.5 seconds of drawing between two. "how": "insert"; "over" only in a calm box of at least 400 x 240, for one word that a figure shouts or for the name of a thing."""
EXPLAINER_WORDS = """- "look": "font": "impact" or "narrow". The ground is a colour of the drawn world, given to you (its sky, its paper), never black: the words are another room in the same house. The text is the outline colour of the drawings.
"""
TALK_ALLOC = """You give out places in a cut from one long talk. The main picture is a talking person, or, when there is only sound, plain captions on a dark ground. The voice was not made for us: people stumble, laugh, talk over each other. Here the words are the captions themselves: everywhere a quiet line, and in your places the stressed words act.
Give the words 4 to 6 places a minute... of these at most one a minute as "insert" (the words take the whole picture), the rest "over" (they lie on the picture, in its calm box, never over a face, and the quiet caption line is left out there):
- the sentence for which the piece was cut out, once, as an insert;
- the word on which somebody turns ("but", "actually", "no"), a number, a name heard for the first time;
- the answer after a silence. Never a joke's last word before it is heard: words on the screen are read faster than they are said.
Take only sentences that are said clearly by one person. Never a word that the speaker takes back."""
TALK_WORDS = """- "look": "font": "narrow", one colour for each speaker as it is given, white for the rest. No ground of your own in an "over"; an insert has the dark ground of the captions.
- Only the stressed word acts, once; the words around it come quietly. The speaker is the star: at most one act a place, no camera.
"""
def talk():
    d = load(APP, "research", "three kinds", "long talk cut", "flow talk.json") if os.path.isfile(os.path.join(APP, "research", "three kinds", "long talk cut", "flow talk.json")) else None
    if d: return d
    t = M.read(APP, "research", "three kinds", "long talk cut", "work", "run_in_app.py"); i, j = t.index("step = lambda works"), t.index('if __name__ == "__main__"'); import types; m = types.ModuleType("talk"); src = t[i:j]
    return json.loads(json.dumps(__import__("builtins").eval(compile("(lambda EDITOR, STRANGER: " + src[src.index("SKILL = ") + 8:].strip().replace("step(", "_s(") + ")", "talk", "eval"), {"_s": lambda works, gives, reads=None, **k: {"works": works, "gives": gives, "after": None, **({"reads": reads} if reads else {}), **k}})("(the text of the talk editor)", "(the text of the stranger)")))
def all_three():
    a = M.flow(); e = plug(load(K, "animation 2d", "app run", "flow.json"), "film", "seconds", "script", "plan", EXPLAINER_ALLOC, EXPLAINER_WORDS, 5200)
    h = talk(); t = plug(h, "video", "words", "piece", "joins", TALK_ALLOC, TALK_WORDS, 2300); return {"data story": a, "explainer": e, "talk cut": t}
if __name__ == "__main__":
    import flow_skill as FS
    for n, d in all_three().items():
        name = "Paper " + n; f = FS.path(name); assert os.path.abspath(f).startswith(os.path.abspath(os.environ["SKILLS_HOME"])); os.path.isfile(f) and os.remove(f)
        try: FS.new(name, d); ok = "the builder takes it, no circle"
        except Exception as e: ok = f"THE BUILDER REFUSES IT: {type(e).__name__} {e}"
        made = {g for a in d["agents"] for s in a["steps"] for g in s["gives"]}; R = {r["id"] for r in d["resources"]}; lost = {x for a in d["agents"] for x in [*a["reads"], *[y for s in a["steps"] for y in s.get("reads") or []]]} - R; nobody = [r["id"] for r in d["resources"] if r["type"] == "made" and r["id"] not in made]
        read = {x for a in d["agents"] for x in [*a["reads"], *[y for s in a["steps"] for y in s.get("reads") or []]]}; print(f"{n}: {len(d['agents'])} agents, {len(d['resources'])} resources; {ok}; read but not there: {sorted(lost) or 'none'}; without a maker: {nobody or 'none'}; read by nobody: {[r['id'] for r in d['resources'] if r['id'] not in read]}")
        with open(os.path.join(HERE, n + ".flow.json"), "w", encoding="utf-8", newline="\n") as h: json.dump({"name": name, **d}, h, ensure_ascii=False, indent=1)
