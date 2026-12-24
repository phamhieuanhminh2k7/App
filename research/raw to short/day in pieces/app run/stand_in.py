# The stand-in answers of a free rehearsal: the hand-made version B, with the mistakes real agents make first (a rule without a video, words that are not said, a step without a place)
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(HERE)
def j(*p):
    with open(os.path.join(D, *p), encoding="utf-8") as f: return json.load(f)
def answers():
    put = lambda r, x: f"=== {r} ===\n" + (x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)); ok = json.dumps({"issues": [], "feedback": "stand-in"}); plan, e = j("edits", "plan B.json"), j("edits", "edit B.json"); L = j("looks", "jason.json"); L.pop("name"); L.pop("for")
    rules = "\n".join(f"{n} he does this; cfc32bf3 @ 1-6" for n in ("A1", "A2", "A3", "N1", "N2", "P1", "P2")); person = lambda t: put("person", t + "\n```json\n" + json.dumps({"base": "calm", "change": L}) + "\n```"); bad = json.loads(json.dumps(plan)); bad["keep"][0]["from"] = "words nobody says"; low = json.loads(json.dumps(e["lasting"])); low["steps"][1].pop("place")
    return {"hooks": True, "real": ["raw_see", "raw_said", "raw_cut", "raw_look", "raw_film", "raw_check", "day_edit", "day_compare"], "eyes.0": put("stills_said", "\n".join(f"{i} | a man outdoors | the middle" for i in range(1, 25))), "signs_eyes.0": put("signs", "- 1 s: a stamp, bottom left"),
            "reader.0": [person("A1 he is honest"), person(rules)], "planner.0": put("thread", "QUESTION: Where do I sleep tonight?\nBEATS: ...\nSTEPS: ...\nLOWER PART: route"), "cutter.0": [put("plan", bad), put("plan", plan)], "lower_maker.0": [put("lower", {"lasting": low}), put("lower", {"lasting": e["lasting"]})],
            "layer.0": put("laid", {"moves": [], "things": []}), "captioner.0": put("caps", {"captions": {"place": .355, "fix": {}}}), "judge.0": ok, "last.0": ok}
