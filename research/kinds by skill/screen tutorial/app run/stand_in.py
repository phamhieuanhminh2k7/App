# The answers of the stand-in agents for a rehearsal (run_in_app.py rehearse): no model, nothing paid. A wrong name first, too few words first, one remark of the judge.
import json
def answers():
    S = [{"say": "Open the *Demo* drawing.", "do": "click", "at": "has=Demo", "see": "text=MARKUP", "look": "all"}, {"say": "Press *MARKUP* now.", "do": "click", "at": "text=MARKUP", "see": {"js": "location.hash!=='x'&&!window.__seen&&(window.__seen=1)"}, "look": "all"}]
    path = {"title": "A lighter SVG", "ready": "has=Demo", "steps": S[:1]}; wrong = json.loads(json.dumps(path)); wrong["steps"][0]["at"] = "text=Example"
    long = "Here is a drawing that weighs far more than it should, and nobody who looks at the page will ever see why it is so slow to come."
    order = {**path, "open": {"say": long, "show": 1}, "steps": [{**S[0], "say": "Press *Demo* to bring in the drawing. " + long, "good": True}] + [{"say": long, "do": "hover", "at": n, "look": "all", "marks": [{"at": n, "on": "drawing", "spot": False}]} for n in ("text=IMAGE", "text=MARKUP", "text=Copy as text")]}
    put = lambda g, o: f"=== {g} ===\n```json\n{json.dumps(o)}\n```"
    return {"real": ["tut_map", "tut_walk", "tut_draft", "tut_film"], "hooks": True, "pathfinder.0": [put("path", wrong), put("path", path)], "writer.0": [put("order", path), put("order", order)],
            "witness.0": "=== seen ===\nstand-in: the drawing came.", "picture_judge.0": [json.dumps({"issues": [{"agent": "writer", "item": "2", "at": None, "problem": "stand-in: the box is missing", "fix": "a box"}], "feedback": ""}), json.dumps({"issues": [], "feedback": "stand-in: works"})], "final_judge.0": json.dumps({"issues": [], "feedback": "stand-in: looked at"})}
