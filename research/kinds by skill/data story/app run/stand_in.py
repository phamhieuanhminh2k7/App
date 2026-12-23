# The answers of the stand-in agents for a free rehearsal: they make on purpose the mistakes real ones make
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); rd = lambda *p: open(os.path.join(HERE, "..", *p), encoding="utf-8").read()
def answers():
    script = rd("from skill", "order norway", "script.txt").strip(); story = json.loads(rd("app run", "stand_in story.json")); wrong = json.loads(json.dumps(story)); wrong["beats"][0]["picture"]["value"] = "nor.2026"; put = lambda t: f"=== story ===\n{t}"
    first = script.replace("ninety-seven", "97"); ok = json.dumps({"issues": [], "feedback": "stand-in: works"})
    return {"real": ["data_voice", "data_draft", "data_film"], "hooks": True, "writer.0": [f"=== script ===\n{first}\n\n=== plan ===\nstand-in", f"=== script ===\n{script}\n\n=== plan ===\nstand-in"], "judge.0": ok,
            "designer.0": [put("```json\n" + json.dumps(wrong) + "\n```"), put(json.dumps(story))], "eyes.0": [json.dumps({"issues": [{"agent": "designer", "item": "first title", "at": 1, "problem": "stand-in: the title is too tame", "fix": "a bolder one"}], "feedback": ""}), ok], "last.0": ok}
