# way 5: beats -> story, moves, camera, words. Code keeps every second.
BASE = {"intro": 5.0, "task": 1.3, "lights": 2.2, "kill": 3.6, "find": 3.4, "meeting": 4.4, "votes": 7.6, "eject": 4.2, "calm": 7.0, "end": 5.0}
def expand(sc):
    m, c, beats = sc["map"], sc["cast"], sc["beats"]
    B = {}
    tasks = [b for b in beats if b["do"] == "task"]; kills = [b for b in beats if b["do"] == "kill"]
    one = lambda d: next(b for b in beats if b["do"] == d)
    ex = lambda b: float(b.get("extra", 0) or 0)
    intro, lights, find, meet, votes, eject, end = one("intro"), one("lights"), one("find"), one("meeting"), one("votes"), one("eject"), one("end")
    calm = next((b for b in beats if b["do"] == "calm"), {"say": ""})
    T = []; t = 6.0
    for i, b in enumerate(tasks): T.append({"who": b["who"], "room": b["room"], "t0": round(6.0 + i * 1.2, 1), "t1": round(9.4 + i * 1.0, 1)})
    lo = round(max(11.0, max(x["t1"] for x in T) + 0.3) + ex(intro), 1)
    for x in T: x["t1"] = round(min(x["t1"], lo - 0.3), 1)
    k1 = round(lo + BASE["lights"] + ex(lights), 1); on = round(k1 + 2.0, 1)
    fo = round(on + 2.6 + ex(kills[0]), 1); me = round(fo + 1.9 + ex(find), 1)
    pairs = votes["votes"]; step = 0.8
    # fill the minute: the calm after the meeting takes up to 11.5 s, the talk before the vote the rest
    natural = me + BASE["meeting"] + ex(meet) + len(pairs) * step + 1.4 + ex(votes) + 4.2 + 3.6 + ex(eject) + ex(calm) + 3.0 + ex(kills[1])
    slack = max(0.0, 56.0 - natural); more_calm = min(slack, 3.7); more_talk = min(slack - more_calm, 5.0)
    first = round(me + BASE["meeting"] + more_talk + ex(meet), 1)
    V = [{"t": round(first + i * step, 1), "who": a, "for": b} for i, (a, b) in enumerate(pairs)]
    ej = round(first + len(pairs) * step + 1.4 + ex(votes), 1)
    k2 = round(ej + 4.2 + 3.6 + more_calm + ex(eject) + ex(calm), 1); en = round(k2 + 3.0 + ex(kills[1]), 1)
    over = en - 56
    if over > 0:                                                    # too long: the calm time after the meeting gives way first
        cut = min(over, max(0, k2 - ej - 6.2)); k2 = round(k2 - cut, 1); en = round(en - cut, 1)
    story = {"tasks": T, "lights": {"off": lo, "on": on}, "kill1": {"t": k1, "victim": kills[0]["victim"], "room": kills[0]["room"]}, "found": {"t": fo, "by": find["by"]},
             "meeting": {"t": me}, "votes": V, "eject": {"t": ej, "who": eject["who"]}, "kill2": {"t": k2, "victim": kills[1]["victim"], "room": kills[1]["room"]}, "end": {"t": en}}
    names = [p["name"] for p in c["crew"]]; imp = c["impostor"]; rooms = [r["name"] for r in m["rooms"]]
    others = [r for r in rooms if r not in (m["meeting"], kills[0]["room"], kills[1]["room"])]
    moves = []
    busy = {x["who"] for x in T}
    for i, n in enumerate(n for n in names if n not in busy and n != imp and n != kills[0]["victim"]):
        moves.append({"who": n, "t": 2.0 + i * 0.3, "room": others[(i * 3 + 1) % len(others)]})
        moves.append({"who": n, "t": ej + 4.3 + i * 0.3, "room": others[(i * 3 + 2) % len(others)]})
    for i, x in enumerate(T):
        moves.append({"who": x["who"], "t": ej + 4.2 + i * 0.3, "room": others[(i * 2) % len(others)]})
    moves.append({"who": imp, "t": 2.5, "room": others[0] if others else rooms[0]})
    cam = [{"t": 0, "look": m["meeting"], "zoom": "mid"}, {"t": 2.6, "look": "map", "zoom": "wide"}]
    shown = T[:3]
    for i, x in enumerate(shown):
        cam.append({"t": round(max(x["t0"] + 0.1, 6.2 + i * 1.9), 1), "look": x["who"], "zoom": "close"})
    cam += [{"t": lo - 0.2, "look": [imp, kills[0]["victim"]], "zoom": "mid"}, {"t": k1 - 1.0, "look": [imp, kills[0]["victim"]], "zoom": "close"},
            {"t": on + 0.4, "look": "map", "zoom": "wide"}, {"t": fo - 1.3, "look": find["by"], "zoom": "close"},
            {"t": ej + 4.2, "look": "map", "zoom": "wide"}, {"t": k2 - 3.0, "look": [imp, kills[1]["victim"]], "zoom": "mid"}, {"t": k2 - 1.0, "look": [imp, kills[1]["victim"]], "zoom": "close"},
            {"t": k2 + 1.8, "look": imp, "zoom": "close"}]
    starts = [(0.4, intro), (6.0, tasks[0]), (lo + 0.1, lights), (k1 + 0.3, kills[0]), (fo + 0.2, find), (me + 1.4, meet), (first + 0.2, votes), (ej + 0.6, eject), (ej + 4.6, calm), (k2 + 0.3, kills[1]), (en + 0.3, end)]
    for i, b in enumerate(tasks[1:], 1):
        if b.get("say") and 6.0 + i * 2.2 < lo - 1.5: starts.append((6.0 + i * 2.2, b))
    starts = sorted([(a, b.get("say", "")) for a, b in starts if b.get("say")], key=lambda x: x[0])
    words = []
    for i, (a, s) in enumerate(starts):
        nxt = starts[i + 1][0] if i + 1 < len(starts) else 60
        if nxt - a < 1.5: continue
        words.append({"t0": round(a, 1), "t1": round(min(nxt - 0.1, a + 5.5), 1), "text": s})
    return {"_coded": True, "map": m, "cast": c, "story": story, "moves": {"moves": moves}, "camera": {"shots": sorted(cam, key=lambda x: x["t"])}, "words": {"words": words}}
