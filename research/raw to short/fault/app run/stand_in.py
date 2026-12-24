# The stand-in answers of a free rehearsal: the best version made by hand, with the mistakes real agents make first (a rule without a video, words that are not said, a wait that is cut into, a lens outside the picture)
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(HERE)
def j(*p):
    with open(os.path.join(D, *p), encoding="utf-8") as f: return json.load(f)
def answers():
    put = lambda r, x: f"=== {r} ===\n" + (x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)); ok = json.dumps({"issues": [], "feedback": "stand-in"}); plan, e = j("edits", "plan keri best.json"), j("edits", "edit keri best.json"); L = j("looks", "keri.json")
    rules = "\n".join(f"{n} they do this; d9d6a1c1 @ 53" for n in ("A1", "A2", "A3", "N1", "N2", "P1", "P2")); person = lambda t: put("person", t + "\n```json\n" + json.dumps(L) + "\n```"); bad = json.loads(json.dumps(plan)); bad["keep"][0] = {"from": "words nobody says", "to": "at all"}; things = {"moves": e.get("moves", []), "things": e["things"]}; wrong = json.loads(json.dumps(things)); next(t for t in wrong["things"] if t["thing"] == "lens")["at"] = [.2, .5, .5, .8]
    return {"hooks": True, "real": ["raw_see", "raw_said", "fault_quiet", "fault_rows", "fault_cut", "fault_grid", "fault_edit", "fault_look", "fault_film", "raw_check", "day_compare"], "eyes.0": put("stills_said", "\n".join(f"{i} | a hand holds a small radio | the middle" for i in range(1, 25))), "signs_eyes.0": put("signs", "- 53 s: green tape labels"),
            "reader.0": [person("A1 they are honest"), person(rules)], "cutter.0": [put("plan", bad), put("plan", plan)], "framer.0": put("middles", "1 | 0.52 | the radio"), "finder.0": put("spots", "1 | nothing small"), "layer.0": [put("laid", wrong), put("laid", things)], "captioner.0": put("caps", {"captions": e["captions"]}), "judge.0": ok, "last.0": ok}
