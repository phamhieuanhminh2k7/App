# The two ready projects of the pack, as data for the builder of the app (engine/flow_skill.py): "Cut and subtitles", and the same with very little animation.
import os
HERE = os.path.dirname(os.path.abspath(__file__)); PACK = os.path.dirname(HERE)
def read(f):
    with open(os.path.join(PACK, f), encoding="utf-8") as h: return h.read()
NAMES = {"none": "Cut and subtitles", "little": "Cut, subtitles, a little animation"}
AWAY = "\n\nNobody answers questions here: decide it yourself."
def flow(animation="none", models=None):
    M = {"eyes": "haiku", "reader": "haiku", "cutter": "haiku", **(models or {})}; R, A = [], []; X = lambda n: n * 520; h = 260
    def res(id, name, kind, about, x, y=60, type="made"): R.append({"id": id, "name": name, "type": type, "kind": kind, "gate": False, "about": about, "x": x, "y": y})
    def one(id, name, reads, works, gives, text, x, check=None, rule=None, effort="medium"): A.append({"id": id, "name": name, "kind": "crew" if rule else "one", "model": M[id], "effort": effort, "reads": reads, "steps": [{"works": works, "gives": gives, "after": None, **({"check": check} if check else {})}], "instructions": text + AWAY, "x": x, "y": 60, "breaks": "retry_once", **({"crew": {"rule": rule, "size": "", "jobs": []}} if rule else {})})
    def code(id, name, tool, reads, works, gives, x, **k): A.append({"id": id, "name": name, "kind": "tool", "tool": tool, "model": None, "reads": reads, "steps": [{"works": works, "gives": gives, "after": None}], "x": x, "y": 60, "breaks": "retry_once", **k})
    res("raw", "Your footage", "video", "what you filmed: one film, or several clips", X(0), type="variable"); res("settings", "Your settings", "text", "may be left out. pace: tight, natural or breaths; subtitles: font (clean, hand, serif, heavy, typewriter), size (small, medium, big, huge), colour, where (bottom, middle, top), box; animation: none or little; length: seconds", X(0), 420, "variable")
    res("seen", "What is in the footage", "list", "words, silences, faces, and stills", X(1)); res("stills_said", "What the stills show", "list", "a line for each still", X(2)); res("script", "The script in pieces", "text", "what is said, with what is seen", X(3)); res("marks", "The marks", "text", "a line for each piece", X(4))
    res("reading", "What each sentence wants", "list", "the script, coloured", X(5)); res("keep", "What stays", "text", "the stretches that are kept", X(6)); res("cut", "The cut film", "list", "upright; its words with new seconds", X(7)); res("video", "The short", "video", "finished", X(8)); res("checked", "The check", "list", "faults found by numbers", X(8), 200)
    code("see", "Seeing", "pack_see", ["raw"], ["hears every word, finds faces, takes stills"], ["seen"], X(0) + h)
    one("eyes", "Eyes", ["seen"], ["say what each still shows"], ["stills_said"], read("eyes.md"), X(1) + h, rule="one subagent per given picture", effort="low")
    code("pieces", "Script", "pack_script", ["seen", "stills_said"], ["puts the talk into pieces"], ["script"], X(2) + h)
    one("reader", "Reading", ["script"], ["mark what each piece wants"], ["marks"], read("reader.md"), X(3) + h, check="pack_reading")
    code("colours", "Coloured script", "pack_reading", ["marks", "seen"], ["shows the marks"], ["reading"], X(4) + h)
    one("cutter", "What stays", ["reading", "settings"], ["choose the stretches that stay"], ["keep"], read("cutter.md"), X(5) + h, check="pack_plan")
    code("cuts", "Cutter", "pack_cut", ["reading", "keep", "settings"], ["cuts"], ["cut"], X(6) + h)
    code("subtitles", "Subtitles and check", "pack_film", ["cut", "settings"], ["writes the subtitles, makes the short, checks it"], ["video", "checked"], X(7) + h, **({"fixed": [{"name": "Settings", "text": f"animation: {animation}"}]} if animation != "none" else {}))
    return {"resources": R, "agents": A}
