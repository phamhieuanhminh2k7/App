# The stand-in answers of a free rehearsal, with the mistakes real agents make first: a piece outside the film, a line over a join
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(HERE)
def answers():
    put = lambda r, x: f"=== {r} ===\n" + (x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)); ok = json.dumps({"issues": [], "feedback": "stand-in"})
    with open(os.path.join(D, "edits", "moxxi B.json"), encoding="utf-8") as f: e = json.load(f)
    e = {k: v for k, v in e.items() if k not in ("raw", "seen", "skin")}; plan = {"cuts": [{"at": c["at"], "why": c["why"]} for c in e["cuts"]]}; bad = {"cuts": plan["cuts"][:3] + [{"at": [900, 908], "why": "nowhere"}]}; e2 = json.loads(json.dumps(e)); e2["lines"][0].update(at=81, to=84)
    return {"hooks": True, "real": ["watch_see", "watch_said", "watch_close", "watch_look", "watch_film"], "eyes.0": put("lines_seen", "\n".join(f"{i} | 5 4 2 | going | a corgi walks on" for i in range(1, 69))), "chooser.0": [put("chosen", bad), put("chosen", plan)],
            "edge_eyes.0": put("edges", "IN: as planned\nOUT: as planned\nMOMENTS: 147.4 | she runs to the camera | yes\nWORDS: none\nPLACE: middle"), "editor.0": [put("edit", e2), put("edit", e)], "judge.0": ok, "last.0": ok}
