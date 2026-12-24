# The stand-in answers of a free rehearsal: the hand-made version B, with the mistakes real agents make first (a rule without a video, speech in a fast stretch, a word that is not said, a clock over a picture at its own speed)
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(HERE)
def j(*p):
    with open(os.path.join(D, *p), encoding="utf-8") as f: return json.load(f)
def answers():
    put = lambda r, x: f"=== {r} ===\n" + (x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)); ok = json.dumps({"issues": [], "feedback": "stand-in"}); plan, e = j("edits", "funk plan B.json"), j("edits", "funk edit B.json"); L = j("looks", "funk.change.json")
    rules = "\n".join(f"{n} he does this; 12c4f8cd @ 1-6" for n in ("A1", "A2", "A3", "N1", "N2", "P1", "P2")); person = lambda t: put("person", t + "\nFORM: list\nWINDOW: 810\n```json\n" + json.dumps(L) + "\n```"); bad = json.loads(json.dumps(plan)); bad["speed"][0]["at"] = [229.2, 241.4]; bad["keep"][0]["from"] = "words nobody says"
    add = {k: e[k] for k in ("lasting", "things", "moves", "captions")}; low = json.loads(json.dumps(add)); low["lasting"]["steps"][1]["wait"]["way"] = "clock"; thread = "WHAT: English muffins\nSTEPS: ..."
    marks = "\n".join(f"{i} | talk | | |" for i in range(1, 400))
    return {"hooks": True, "real": ["pack_see", "pack_script", "pack_reading", "steps_find", "raw_cut", "raw_look", "raw_film", "raw_check", "day_edit", "day_compare"], "eyes.0": put("stills_said", "\n".join(f"{i} | hands over a board | the middle" for i in range(1, 100))), "signs_eyes.0": put("signs", "- 5 s: fat leaning letters"),
            "marker.0": put("marks", marks), "reader.0": [person("A1 he is honest"), person(rules)], "planner.0": [put("thread", thread) + "\n" + put("plan", bad), put("thread", thread) + "\n" + put("plan", plan)], "editor.0": [put("added", low), put("added", add)], "judge.0": ok, "last.0": ok}
