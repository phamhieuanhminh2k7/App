# the library: one card per drawing. Before drawing, one Haiku looks whether a drawing of an earlier video fits.
#   python library.py add bees loan | cards | look loan
import json, os, shutil, sys
from common import *
LIB = os.path.join(H, "lib"); INDEX = os.path.join(LIB, "cards.json")
def cards(): return json.load(open(INDEX, encoding="utf-8")) if os.path.exists(INDEX) else []
def add(video, way="b", plan_tag=None):
    """the drawings of a video that were NEW go in"""
    P = json.load(open(os.path.join(H, "plans", (plan_tag or video) + ".json"), encoding="utf-8")); R = json.load(open(os.path.join(H, "runs", f"{way} {video}", "result.json"), encoding="utf-8"))
    C = cards(); have = {c["name"] for c in C}
    rows = {r["name"]: r for r in R["rows"]}
    for d in P["drawings"]:
        r = rows.get(d["name"])
        if not r or r["faults"] or d["name"] in have: continue
        ext = os.path.splitext(r["path"])[1]; dst = f"lib/{d['name']}{ext}"; shutil.copy(os.path.join(H, r["path"]), os.path.join(H, dst))
        C.append({"name": d["name"], "what": d["what"], "states": d["states"], "moves": d["moves"], "label": d["label"], "path": dst, "made_for": video, "dollars": R["per"].get(d["name"])})
    json.dump(C, open(INDEX, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("library:", len(C), "drawings")
def lines(): return [f"- {c['name']}: {c['what']}. states: " + "; ".join(f"{s['name']} = {s['seen']}" for s in c["states"]) + (f". label '{c['label']}' can be changed" if c["label"] else "") for c in cards()]
def look(video, plan_tag=None):
    P = json.load(open(os.path.join(H, "plans", (plan_tag or video) + ".json"), encoding="utf-8"))
    want = "\n".join(f"NEEDED {d['name']}: {d['what']}. states: " + "; ".join(f"{s['name']} = {s['seen']}" for s in d["states"]) for d in P["drawings"])
    p = "A video needs drawings. A library holds drawings already made. For each NEEDED drawing say which library drawing can stand in for it AS IT IS (only colours and the label may change). It must show what every one of the needed state lines says. A thing that is only similar does not fit; when in doubt it does not fit.\n\nLIBRARY\n" + "\n".join(lines()) + "\n\n" + want + '\n\nAnswer with only JSON: {"needed name": "library name" or null, ...}'
    run = os.path.join(H, "runs", "library"); t = ask(run, "librarian " + video, "haiku", p, os.path.join(run, video + ".txt"), effort="low")
    got = json.JSONDecoder().raw_decode(t[t.index("{"):])[0]; print(video, got, "| library had", len(cards())); return got
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "add": add(*sys.argv[2:])
    elif c == "look": look(*sys.argv[2:])
    else: print("\n".join(lines()))
