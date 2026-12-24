# one sheet of a video's drawings for one way:  python look.py a bees
import json, os, sys
import drawer as D, sheet as S
H = D.H
def rows(w, video):
    P = json.load(open(os.path.join(H, "plans", video + ".json"), encoding="utf-8")); R = json.load(open(os.path.join(H, "runs", f"{w} {video}", "result.json"), encoding="utf-8"))
    return [(f"{w} {d['name']}: " + " / ".join(s["name"] for s in d["states"]), os.path.join(H, r["path"]), len(d["states"]), d["label"], P["palette"]) for d, r in zip(P["drawings"], R["rows"])]
w, video = sys.argv[1], sys.argv[2]; S.sheet(rows(w, video), os.path.join(H, "stills", f"{w} {video}.png"), px=200)
