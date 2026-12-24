# python shoot.py main | fixes | kits   (from the app's folder)
import sys, json, os
sys.path[:0] = ["research/workers by role/among us wave 2/kit"]
import stills
B = "research/workers by role/among us wave 2"; R = B + "/runs"
SECS = [2, 8, 14, 17, 22, 27, 34, 41, 49, 57]
ALL = [f"{w}.{n}" for n in (1, 2) for w in (1, 2, 3, 4, 5)]
def look(n): return f"{R}/{n}/look.js"
def fixsecs(n, k):
    s = json.load(open(f"{R}/{n}/fix_{k}/story.json", encoding="utf-8")) if os.path.exists(f"{R}/{n}/fix_{k}/story.json") else None
    if k == "a": return [s["kill1"]["t"] + 0.3, s["found"]["t"] + 0.3, s["meeting"]["t"] + 3]
    if k == "b": return [2, s["kill1"]["t"] + 0.3, s["eject"]["t"] - 0.5]
    return [s["meeting"]["t"] + 2.5, min(v["t"] for v in s["votes"]) - 0.3, s["eject"]["t"] + 1.5]
if __name__ == "__main__":
    mode = sys.argv[1]; names = sys.argv[2:] or ALL
    if mode == "main":
        for n in names: stills.stills([(f"{R}/{n}/data.json", look(n), SECS, f"{R}/{n}/stills")])
    if mode == "fixes":
        for n in names:
            stills.stills([(f"{R}/{n}/fix_{k}/data.json", look(n), [round(x, 2) for x in fixsecs(n, k)], f"{R}/{n}/fix_{k}/stills") for k in "abc"], "stills of fixes")
