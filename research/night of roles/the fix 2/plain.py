# THE LINE TO BEAT: the video's old file plus the note to one Haiku, the whole file back. Code lays its differences on the video. No check.
import json, re, copy, time, os
from common import *
import path as P
def file_of(v, rows):
    g = v.job.design.get("colours", {}).get("ground")
    return {"words_spoken": " ".join(w["w"] for w in v.words["words"]), "things": [{"id": r["id"], "kind": r["kind"], "name": r["name"], "from": r["born"], "to": r["gone"], "colour": r["colour"], "x": round((r["box"][0] + r["box"][2]) / 2), "y": round((r["box"][1] + r["box"][3]) / 2),
            "size": 1.0, "speed": "normal", "bounce": "normal", "enters_from": "as made", "hidden": False, **({"texts": r["texts"]} if r["texts"] else {})} for r in rows]}
def run_note(v, rows, note, at, run, name):
    F = file_of(v, rows)
    p = f"""Here is the file of an upright video ({P.ABOUT[v.name]}). The canvas is {v.W}x{v.H}; times are seconds.
{json.dumps(F, ensure_ascii=False, separators=(",", ":"))}
The user was looking at second {at}. The user's note: "{note}"
Change the file so the note is carried out. You may change: from, to, colour (one of {', '.join(P.NAMES)}), x, y, size (a factor), speed (slow|normal|fast), bounce (less|normal|more), enters_from (left|right|top|bottom), hidden, texts. For a new picture add a thing with "kind":"new" and "name" saying what it is. Answer with only the whole file as JSON."""
    out = f"{run}/{name} plain.txt"
    if os.path.exists(out): t, sec = open(out, encoding="utf-8").read(), 0.0
    else:
        r = role_run.call(run, f"plain|{name}", "haiku", p, out, effort="low", timeout=600); t, sec = r["text"], r["seconds"]
    try: G = P.parse(t); things = {x["id"]: x for x in G["things"] if "id" in x}
    except Exception: return {"refused": True, "why": "unreadable file", "sec_model": sec}
    fixes, drawings = [], {}; allthings = J(v.job.o("things.json"))
    try:
        for r, a in zip(rows, F["things"]):
            b = things.get(r["id"])
            if b is None or b.get("hidden"): fixes.append({"op": "hide", "ids": r["things"]}); continue
            cx, cy = a["x"], a["y"]; k = float(b.get("size", 1) or 1)
            if abs(k - 1) > .01: fixes.append({"op": "scale", "ids": r["things"], "k": k, "cx": cx, "cy": cy})
            dx, dy = float(b.get("x", cx)) - cx, float(b.get("y", cy)) - cy
            if abs(dx) > 2 or abs(dy) > 2: fixes.append({"op": "shift", "ids": r["things"], "dx": dx, "dy": dy})
            if b.get("colour") != a["colour"] and b.get("colour") in P.NAMES:
                cols = sorted({x for t_ in allthings if t_["id"] in r["things"] for x in t_["colours"]} | set(r["colours"])); to = P.NAMES[b["colour"]]
                if r["kind"] == "background": fixes.append({"op": "ground", "colour": to, "ids": []})
                if cols: fixes.append({"op": "recolor", "ids": r["things"], "map": {x: to for x in cols} if r["kind"] in ("words", "background") else P.recolour(cols, r["colours"][0], to)})
            if abs(float(b.get("from", a["from"])) - a["from"]) > .05: fixes.append({"op": "time", "ids": r["things"], "dt": float(b["from"]) - a["from"]})
            if abs(float(b.get("to", a["to"])) - a["to"]) > .2: fixes.append({"op": "until", "ids": r["things"], "t": float(b["to"])})
            if b.get("speed") in ("slow", "fast"): fixes.append({"op": "stretch", "ids": r["things"], "f": 1.7 if b["speed"] == "slow" else .6})
            if b.get("bounce") in ("less", "more"): fixes.append({"op": "ease", "ids": r["things"], "from": ["spring", "back"] if b["bounce"] == "less" else ["out", "inout"], "to": "out" if b["bounce"] == "less" else "back"})
            s = b.get("enters_from")
            if s in ("left", "right", "top", "bottom"):
                w = r["box"]; dx = -(w[2] + 20) if s == "left" else (v.W - w[0] + 20) if s == "right" else 0; dy = -(w[3] + 20) if s == "top" else (v.H - w[1] + 20) if s == "bottom" else 0
                fixes.append({"op": "enter", "ids": r["things"], "at": max(0, r["born"]), "dur": .7, "dx": dx, "dy": dy})
            if r["texts"] and b.get("texts") and b["texts"] != r["texts"]:
                for old, new in zip(r["texts"], b["texts"]):
                    if old != new: fixes.append({"op": "text", "ids": r["things"], "old": old, "text": str(new)})
        for i, x in enumerate(G["things"]):
            if x.get("kind") == "new" or x.get("id") not in {r["id"] for r in rows}:
                d = P.draw(v, rows, {"text": str(x.get("name", note))}, note, at, run, f"{name} plain{i}", None); fixes.append(d[0]); drawings.update(d[1]); break
    except Exception as e: return {"refused": True, "why": f"unreadable change: {type(e).__name__}", "sec_model": sec}
    if not fixes: return {"refused": True, "why": "the file came back unchanged (but it says done)", "sec_model": sec, "unchanged": True}
    # pictures for the judge only
    a = min([r["born"] for r in rows for f in fixes if set(f["ids"]) & set(r["things"])] or [at]); b = max([r["gone"] for r in rows for f in fixes if set(f["ids"]) & set(r["things"])] or [at])
    st = P.still_times(v, a, min(b, v.length), at); base = v.job.o("page.html")
    after = v.page(f"after plain {re.sub(r'[^\w]+', '_', name)}.html", fixes, None, drawings)
    (rb, ra), s, w = see.look([{"page": base, "stills": st}, {"page": after, "stills": st}], "judge stills"); os.remove(after)
    import numpy as np
    d = [float((np.abs(np.asarray(see.image(x), np.int16) - np.asarray(see.image(y), np.int16)).sum(2) > 40).mean()) for x, y in zip(rb["stills"], ra["stills"])]
    pick = sorted(sorted(range(len(st)), key=lambda i: -d[i])[:2])
    return {"refused": False, "fixes": fixes, "sec_model": sec, "stills": [[st[i] for i in pick], [rb["stills"][i] for i in pick], [ra["stills"][i] for i in pick]], "changed": max(d)}
