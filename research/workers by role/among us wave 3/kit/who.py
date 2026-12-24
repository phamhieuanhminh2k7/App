# "who saw what": code only, from the walking. facts(data, links) -> list of {id,type,about,seen_by,text}
import sys
W2 = "research/workers by role/among us wave 2/kit"
if W2 not in sys.path: sys.path.insert(0, W2)

def roomat(data, n, t):
    k = data["paths"][n]
    import world
    p = world.pos(k, t)
    return world.roomat(data["map"]["byname"], p)

def seconds(data):
    """for every second: {second: {room: [living names]}} and who sees whom (same room, lights on)"""
    s = data["story"]; out = {}
    for t in range(0, int(s["meeting"]["t"]) + 1):
        rooms = {}
        for c in data["cast"]:
            n = c["name"]
            if n == s["kill1"]["victim"] and t >= s["kill1"]["t"]: continue
            rooms.setdefault(roomat(data, n, t) or "corridor", []).append(n)
        dark = s["lights"]["off"] <= t < s["lights"]["on"]
        out[t] = {"rooms": rooms, "dark": dark}
    return out

def reach(data, n):
    """could he walk from where he stood when the lights went out to the kill room in time"""
    import world
    s = data["story"]; R = data["map"]["byname"]; lo = s["lights"]["off"]; k = s["kill1"]
    m = {"rooms": [{"name": r, "col": round(v["x"] / world.PX), "row": round(v["y"] / world.PY), "props": []} for r, v in R.items()], "links": data["_links"]}
    _, _, doors = world.geo(m)
    return world.walktime(R, doors, data["paths"][n], lo, k["room"], world.killspot(R, k["room"])[1]) <= k["t"] - lo + 0.3

def facts(data, links):
    data["_links"] = links
    s = data["story"]; k = s["kill1"]; v = k["victim"]; names = [c["name"] for c in data["cast"]]
    living = [n for n in names if n != v]; lo, on = s["lights"]["off"], s["lights"]["on"]
    nbr = {b if a == k["room"] else a for a, b in links if k["room"] in (a, b)}
    sec = seconds(data); F = []
    def add(type_, about, seen_by, text):
        F.append({"id": f"F{len(F)+1}", "type": type_, "about": about, "seen_by": seen_by, "text": text})
    together = lambda a, b, ts: [t for t in ts if not sec[t]["dark"] and any(a in l and b in l and r != "corridor" for r, l in sec[t]["rooms"].items())]
    ts = sorted(sec)
    by = s["found"]["by"]
    add("found", [by], living, f"{by} found the body of {v} in {k['room']}.")
    for x in living:
        # near: seen in a room next to the kill room around the dark
        for t in ts:
            if not (lo - 3 <= t <= on + 3) or sec[t]["dark"]: continue
            r = next((r for r, l in sec[t]["rooms"].items() if x in l), None)
            if r in nbr or (r == k["room"] and x != by):
                wit = [w for w in living if w != x and w in sec[t]["rooms"][r]]
                if wit:
                    add("near", [x], wit, f"{', '.join(wit)} saw {x} in {r}, next to the body's room, {'before' if t < lo else 'just after'} the dark."); break
        wv = [w for w in living if w != x and together(x, v, [t for t in ts if lo - 8 <= t < lo])]
        seen_v = together(x, v, [t for t in ts if lo - 8 <= t < lo])
        if seen_v:
            third = [w for w in living if w != x and together(w, v, seen_v)]
            add("with_victim", [x, v], third + [x], f"{x} was in one room with {v} shortly before the dark.")
        mates = [w for w in living if w != x and together(x, w, [t for t in ts if lo - 1.5 <= t < lo] or [int(lo) - 1])]
        if not mates: add("alone", [x], living, f"Nobody was with {x} when the lights went out.")
        for w in living:
            if w == x: continue
            tt = together(x, w, [t for t in ts if lo - 1.5 <= t <= on + 3])
            if tt and not reach(data, x):
                add("clears", [x], [w], f"{w} saw {x} far from the body around the kill: {x} could not have done it.")
    return F, {x: reach(data, x) for x in living}

SUSPECT = ("found", "near", "with_victim", "alone")

def sheet_text(data, F, can):
    sec = seconds(data); s = data["story"]
    lines = [f"KILL: {s['kill1']['victim']} in {s['kill1']['room']} at {s['kill1']['t']} s; lights off {s['lights']['off']} to {s['lights']['on']}; body found {s['found']['t']}.",
             "COULD REACH the kill room in time: " + ", ".join(n for n, y in can.items() if y), "FACTS:"]
    lines += [f"{f['id']} [{f['type']}] {f['text']}" for f in F]
    lines.append("SECOND BY SECOND (room: who):")
    lines += [f"{t:3d}{' dark' if v['dark'] else ''}  " + "; ".join(f"{r}: {','.join(l)}" for r, l in v["rooms"].items()) for t, v in sec.items()]
    return "\n".join(lines)
