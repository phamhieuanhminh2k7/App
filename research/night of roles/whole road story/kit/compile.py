# THE CLOCK AND THE REPLAY: the story table -> captions with seconds, every walk, the camera, the board, and the plan in the floor's form. No model.
#   python ".../kit/compile.py" sN
import sys, json, math, os, shutil
sys.path.insert(0, "research/workers by role/among us wave 2/kit"); import world as W2
D = "research/night of roles/whole road story"; T = D + "/design trial"
SEAT = [(-185, -5), (-60, -35), (70, -5), (190, -35), (-120, 95), (50, 100), (175, 80)]          # the meeting table stands between them
SPOT = [(-150, 40), (0, 75), (150, 40), (-70, 110), (90, 115), (-190, 110), (195, 115)]
PROP = {"breakfast table": "table", "round table with button": "table", "plant": "plant", "chart screen": "screen", "console": "console", "crates": "crate",
        "bed with monitor": "bed", "glowing core": "reactor", "wire panel": "wires", "engine with fan": "engine", "water tank": "tank"}
ABIL = {"stand": "Cast reveal", "walk": "Walk", "work": "Task", "switch": "Task", "take": "Hand over", "put": "Hand over", "attack": "Attack", "find": "Find",
        "alarm": "Alarm", "claim": "Testimony", "vote": "Vote", "thrown out": "Thrown out", "nobody goes": "Nobody goes", "unmask": "Unmask", "end": "End card",
        "light out": "Power cut", "light back": "Power back"}
SET = {"stand": "stays on all", "walk": "by oneself", "work": "finished", "switch": "finished", "take": "taken", "put": "hidden", "attack": "lands", "find": "a trace",
       "alarm": "something found", "claim": "against somebody", "vote": "against another", "thrown out": "was not guilty", "nobody goes": "a tie", "unmask": "turns bad",
       "end": "culprit wins", "light out": "at once", "light back": "at once"}
def main(n):
    job = f"{D}/{n}"; s = json.load(open(job + "/video/story.json", encoding="utf-8")); m = json.load(open(T + "/map.json", encoding="utf-8"))
    os.makedirs(job + "/design", exist_ok=True); os.makedirs(job + "/out", exist_ok=True)
    rooms = [{"name": r["id"], "col": r["col"], "row": r["row"], "props": [PROP.get(o, "crate") for o in r["objects"]]} for r in m["rooms"]]
    R, corridors, doors = W2.geo({"rooms": rooms, "links": m["doors"]})
    for r in m["rooms"]: R[r["id"]]["name"] = r["name"]
    P = {p["id"]: p for p in s["people"]}; TH = {t["id"]: t for t in s["things"]}; E = s["events"]; ev = {e["id"]: e for e in E}; idx = {p: i for i, p in enumerate(P)}
    meet = m["meeting"]; name = lambda p: P[p]["name"]
    place = lambda p, room: (R[room]["cx"] + (SEAT if room == meet else SPOT)[idx[p]][0], R[room]["cy"] + (SEAT if room == meet else SPOT)[idx[p]][1])
    # 1 the order of things on screen: beats, and each vote after the event it names
    steps = []
    for b in sorted({e["beat"] for e in E}):
        now = [e for e in E if e["beat"] == b]; steps.append({"events": now})
        for v in s["votes"]:
            if v["after"] in [e["id"] for e in now]: steps.append({"vote": v})
    # 2 the clock
    words = lambda t: len(t.split())
    read = lambda t: max(2.3, .34 * words(t) + 1.0) if t else 0
    for st in steps:
        if "vote" in st: st["d"] = 2.0; cl_ = [c for c in s["clues"] if isinstance(st["vote"]["because"], list) and c["id"] in st["vote"]["because"]]; cl_ = sorted(cl_, key=lambda c: c.get("who") != st["vote"]["for"])
        why = {"piece left": "The {w}.", "thing left": "The {w}.", "thing carried": "The {w}.", "seen near": "Seen at the {w}.", "seen elsewhere": "Who else?", "empty place": "The {w} is gone."}.get(cl_[0]["kind"], "") if cl_ else ""
        w_ = next((t_["name"] for t_ in s["things"] if cl_ and t_["id"] == cl_[0].get("what")), cl_[0].get("what") if cl_ else "")
        st["caption"] = f"{name(st['vote']['voter'])}: {name(st['vote']['for']) if st['vote']['for'] else 'nobody'}. {why.format(w=w_)}".strip(); continue
        ds = []
        for e in st["events"]:
            d = read(e["caption"])
            if e["kind"] == "walk" and not e["hidden"]: d = max(d, 1.0 * (len(e["path"]) - 1) + .4 if e["caption"] else 1.5)
            d = max(d, {"attack": 2.6, "alarm": 2.6, "thrown out": 4.6, "end": 5.5, "light out": 2.4, "find": 2.8, "claim": 3.0, "take": 1.6 if not e["hidden"] else 0, "put": 1.6 if not e["hidden"] else 0, "switch": 1.8 if not e["hidden"] else 0}.get(e["kind"], 0))
            if any(c["event"] == e["id"] for c in s["clues"]): d = max(d, 2.8)
            ds.append(d)
        st["d"] = max(ds) or (.3 if all(e["hidden"] for e in st["events"]) else 1.0)
        if not any(e["caption"] for e in st["events"]) and not any(c["event"] == e["id"] for c in s["clues"] for e in st["events"]): st["d"] = min(st["d"], 1.4)
        st["caption"] = " ".join(e["caption"] for e in st["events"] if e["caption"])
    total = sum(st["d"] for st in steps); k = min(1.15, max(.8, 59.5 / total)); t = 0.2
    for st in steps: st["t0"] = round(t, 2); t += st["d"] * k; st["t1"] = round(t, 2)
    length = round(t + .3, 2)
    # 3 captions as numbered words, and the plan
    W, plan, lines, capt = [], [], [], []
    cul = s["secret"]["culprit"]; deedk = ev[s["secret"]["deed"]]["kind"]; thing = next(iter(TH.values()))["name"] if TH else "thing"
    did, didnt = {"take": (f"took the {thing}", f"did not take the {thing}"), "attack": ("is the attacker", "attacked nobody"), "put": (f"hid the {thing}", f"did not hide the {thing}"), "switch": ("cut the light", "did not cut the light")}.get(deedk, ("did it", "did not do it"))
    facts = [f"{p} | person | {v['name']} | {v['colour']}, wears a {v['wears']} | - | {meet} | {v['name'] + ' ' + (did if p == cul else didnt)}" for p, v in P.items()]
    verdict = {"culprit out": "the group wins", "thing back": f"the group wins: the {thing} is back", "culprit equals others": f"{P[cul]['name']} wins", "culprit gets away": f"{P[cul]['name']} gets away", "nobody knows": "nobody knows"}[s["ending"]["kind"]]
    facts += [f"{t_} | thing | - | {v['name']} | - | {v['room']} | -" for t_, v in TH.items()]
    last_line = None
    def fact(e): facts.append(f"{e['id']} | {e['kind']} | {' '.join(e['who']) or '-'} | {e['caption'] or '-'} | {e.get('to') or e.get('thing') or '-'} | {e['room'] or '-'} | {'the story ends: ' + verdict if e['kind'] == 'end' else 'hidden from the viewer' if e['hidden'] else 'seen'}")
    for st in steps:
        cap = st["caption"]; first = len(W); ws = cap.split()
        for i, w in enumerate(ws):
            a = st["t0"] + .05 + i * min(.3, (st["t1"] - st["t0"]) * .55 / len(ws))
            W.append({"i": len(W), "w": w, "s": round(a, 2), "e": round(a + .25, 2)})
        if cap: capt.append({"t0": st["t0"], "t1": round(st["t1"] - .05, 2), "text": cap, "first": first})
        if "vote" in st:
            v = st["vote"]; facts.append(f"{v['id']} | vote | {v['voter']} | {cap} | {v['for'] or '-'} | {meet} | seen")
            lines.append({"top": False, "name": "Vote", "first": first, "last": len(W) - 1, "target": f"{v['id']} {v['voter']} {v['for'] or ''}", "set": "against another" if v["for"] else "for nobody", "event": v["id"]}); continue
        owner = next((e for e in st["events"] if e["caption"]), None)
        for e in st["events"]:
            fact(e)
            row = {"name": ABIL[e["kind"]], "target": " ".join([e["id"], *e["who"], e.get("to") or e.get("thing") or "", e["room"] or ""]).replace("  ", " ").strip(), "set": ("was guilty" if e.get("to") == cul else "was not guilty") if e["kind"] == "thrown out" else ("culprit wins" if "wins" in verdict and "group" not in verdict or "gets away" in verdict else "group wins" if "group" in verdict else "nobody knows") if e["kind"] == "end" else SET[e["kind"]], "event": e["id"]}
            if e is owner: lines.append({**row, "top": False, "first": first, "last": len(W) - 1})
            elif not e["hidden"]:
                base = next((l for l in reversed(lines) if not l["top"]), None)
                if owner: base = {"first": first, "last": len(W) - 1}
                if base: lines.append({**row, "top": True, "first": base["first"], "last": base["last"]})
    end = [e for e in E if e["kind"] == "thrown out"]
    head = [f"secret: told at the {s['secret']['told']}", f"one thing: {next(iter(TH), s['secret']['culprit'])}", f"last picture: {s['secret']['culprit']}"]
    out = head + [f"{'+ ' if l['top'] else ''}{l['name']} {l['first']} {l['last']} | {l['target']} | {l['set']} |" for l in lines] + ["missing: nothing"]
    open(job + "/out/plan.txt", "w", encoding="utf-8").write("\n".join(out) + "\n")
    json.dump({"words": W, "length": length}, open(job + "/out/words.json", "w", encoding="utf-8"))
    open(job + "/video/facts.txt", "w", encoding="utf-8").write("\n".join(facts) + "\n")
    open(job + "/video/script.txt", "w", encoding="utf-8").write(" ".join(w["w"] for w in W) + "\n")
    # 4 the replay: where everybody is at every moment
    where = {p: meet for p in P}; track = {p: [[0, *place(p, meet)]] for p in P}; state = {p: [[0, "stand", 1]] for p in P}; gone = {}; bodies = []; lights = []; dark = None
    holds = []; lies = {t_: [[0, TH[t_]["room"]]] for t_ in TH}; times = {}; cam = []; boards = []; board = None; overlays = []; rings = []; claims = []; votes_at = []
    def go(p, pts, a, b):
        x, y = track[p][-1][1:]; dist = [math.dist((x, y), pts[0])] + [math.dist(pts[i - 1], pts[i]) for i in range(1, len(pts))]; tot = sum(dist) or 1
        track[p].append([a, x, y]); state[p].append([a, "walk", 1 if pts[-1][0] >= x else -1]); at = a
        for q, d in zip(pts, dist): at += (b - a) * d / tot; track[p].append([round(at, 3), *q])
        state[p].append([b, "stand", 1 if pts[-1][0] >= x else -1])
    def jump(p, room, at):
        later = [q for q in track[p] if q[0] >= at - .02]; x, y = (later[0] if later else track[p][-1])[1:]
        track[p] = [q for q in track[p] if q[0] < at - .02] + [[at - .01, x, y], [at, *place(p, room)]]; state[p] = [q for q in state[p] if q[0] < at] + [[at, "stand", 1]]; where[p] = room
    center = lambda room, z: (R[room]["cx"], R[room]["cy"] + 40, z)
    for st in steps:
        a, b = st["t0"], st["t1"]; d = b - a
        if "vote" in st:
            v = st["vote"]; times[v["id"]] = [a, b]; votes_at.append({"t": round(a + .45, 2), "voter": v["voter"], "for": v["for"], "because": v["because"] if isinstance(v["because"], list) else []})
            if board is None: board = {"t0": a, "n": len(boards)}; boards.append(board)
            continue
        now = st["events"]; shown = [e for e in now if not e["hidden"] and e["room"]]
        if board and any(e["caption"] and not e["hidden"] and e["kind"] not in ("claim", "thrown out", "nobody goes") for e in now): board["t1"] = a + .05; board = None      # something happens on the map: the list leaves
        focus = next((e for e in now if e["caption"] and e["room"] and not e["hidden"]), None) or next(iter(shown), None)
        if focus:
            if focus["kind"] == "walk": cam += [[a, *center(focus["path"][0], 1.45)], [b - .2, *center(focus["room"], 1.45)]]
            elif focus["kind"] in ("stand", "end"): cam += [[a, *center(focus["room"], 1.6)]]
            else:
                x, y = place(focus["who"][0], focus["room"]) if focus["who"] else center(focus["room"], 1)[:2]
                cam += [[a, (R[focus["room"]]["cx"] + x) / 2, (R[focus["room"]]["cy"] + y) / 2 + 30, 1.75]]
        for e in now:
            times[e["id"]] = [a, b]; kind = e["kind"]; who = e["who"]
            if kind == "walk":
                for k_, p in enumerate(who):
                    pts = []
                    for u, v_ in zip(e["path"], e["path"][1:]): pts += doors[(u, v_)]
                    pts.append(place(p, e["room"])); go(p, pts, a + .15 + .2 * k_, b - .3 if d > .8 else b - .05); where[p] = e["room"]
            elif kind in ("work", "switch"):
                for p in who: state[p] += [[a + .2, "task", 1], [b - .15, "stand", 1]]
            elif kind == "light out": dark = [a + min(.8, d * .35), None]; lights.append(dark)
            elif kind == "light back":
                if dark: dark[1] = a + .5
            elif kind == "take":
                holds.append({"thing": e["thing"], "who": who[0], "t0": a + d * .45, "t1": length}); lies[e["thing"]].append([a + d * .45, None])
            elif kind == "put":
                for h in holds:
                    if h["thing"] == e["thing"] and h["who"] == who[0] and h["t1"] == length: h["t1"] = a + d * .45
                lies[e["thing"]].append([a + d * .45, e["room"]])
            elif kind == "attack":
                at = a + d * .35; v_ = e["to"]; x, y = place(v_, e["room"])
                p = who[0]; go(p, [(x + 85, y)], a + .05, at - .05); state[p] += [[at - .1, "kill", -1], [at + .7, "stand", -1]]
                gone[v_] = at; bodies.append({"p": v_, "x": x, "y": y, "t0": at, "t1": length})
            elif kind == "alarm":
                overlays.append({"kind": "alert", "t0": a + .15, "t1": a + min(1.9, d * .75), "event": e["id"]})
                for p in P:
                    if p not in gone: jump(p, meet, a + .8)
                for bd in bodies: bd["t1"] = min(bd["t1"], a + .8)
                cam += [[a + .8, *center(meet, 1.55)]]
            elif kind == "claim":
                if board is None: board = {"t0": a, "n": len(boards)}; boards.append(board)
                claims.append({"t0": a, "t1": b, "who": who[0], "clue": e.get("clue"), "lie": e.get("lie", False), "event": e["id"]})
            elif kind in ("thrown out", "nobody goes"):
                if board: board["t1"] = a + .1; board = None
                if kind == "thrown out":
                    gone[e["to"]] = a; overlays.append({"kind": "eject", "t0": a + .1, "t1": b, "p": e["to"], "event": e["id"]}); cam += [[b - .1, *center(meet, 1.55)]]
            elif kind == "end": overlays.append({"kind": "ending", "t0": a + .2, "t1": length, "p": s["secret"]["culprit"], "event": e["id"]})
        if not dark and lights and lights[-1][1] is None: dark = lights[-1]
        if lights and lights[-1][1] is not None: dark = None
    for bd in boards: bd.setdefault("t1", length)
    for l in lights:
        if l[1] is None: l[1] = length
    # 5 the clues as pictures: when each is ringed, and where
    for c in s["clues"]:
        e = ev[c["event"]]; a, b = times[e["id"]]; deed = times[s["secret"]["deed"]]
        r = {"id": c["id"], "kind": c["kind"], "who": c.get("who"), "what": c.get("what"), "room": c["room"], "t0": round(a + min(.6, (b - a) * .25), 2), "t1": round(b - .05, 2), "event": e["id"]}
        if c["kind"] in ("piece left", "thing left"): r["x"] = R[c["room"]]["cx"] + 60; r["y"] = R[c["room"]]["cy"] + 150; r["from"] = deed[0] + (deed[1] - deed[0]) * .5
        rings.append(r)
        if c.get("who") and c["kind"] in ("seen near", "seen elsewhere", "thing carried"):
            x, y = place(c["who"], c["room"]); cam += [[r["t0"] - .05, (R[c["room"]]["cx"] + x) / 2, (R[c["room"]]["cy"] + y) / 2 + 30, 1.6]]
        elif "x" in r: cam += [[r["t0"] - .05, r["x"] - 30, r["y"] - 70, 1.7]]
    cam.sort(key=lambda k_: k_[0])
    bx = {t_: [R[TH[t_]["room"]]["cx"] - 40, R[TH[t_]["room"]]["cy"] - 30] for t_ in TH}
    world = {"rooms": [{**{k_: R[r][k_] for k_ in ("x", "y", "w", "h", "cx", "cy", "name", "props")}, "id": r, "meeting": r == meet} for r in R], "corridors": corridors,
             "people": [{"id": p, "name": v["name"], "colour": W2.COLOURS.get(v["colour"], "#e8ecf2"), "wears": v["wears"]} for p, v in P.items()],
             "things": [{"id": t_, "name": v["name"], "home": bx[t_], "lies": [[a_, ([R[r_]["cx"] - 40, R[r_]["cy"] + (-30 if r_ == v["room"] else 55)] if r_ else None)] for a_, r_ in lies[t_]]} for t_, v in TH.items()],
             "track": track, "state": state, "gone": gone, "bodies": bodies, "lights": lights, "holds": holds, "cam": cam, "boards": boards, "votes": votes_at, "claims": claims,
             "overlays": overlays, "deed": ev[s["secret"]["deed"]]["kind"], "clues": rings, "captions": capt, "times": times, "length": length, "culprit": s["secret"]["culprit"], "ending": s["ending"]["kind"]}
    json.dump(world, open(job + "/video/world.json", "w", encoding="utf-8"))
    d = json.load(open(T + "/design.json", encoding="utf-8")); d["assets"] = {"world": "video/world.json"}; d["assets_note"] = "world: the replay of the story table (made by code)"; d["captions"] = "whole line"
    for c_ in d["crew"]:
        if c_["name"] == "letterer": c_["lines"] = ["Testimony", "Alarm", "Thrown out", "End card"]
    json.dump(d, open(job + "/design/design.json", "w", encoding="utf-8"), indent=1)
    for f in ("CATALOGUE.txt", "SHEET.txt", "LOOK.md", "PIECES.md"): shutil.copy(f"{T}/{f}", f"{job}/design/{f}")
    shutil.copy(D + "/kit/pieces.js", job + "/pieces.js") if os.path.exists(D + "/kit/pieces.js") else None
    print(f"{n}: {len(W)} words, {len(capt)} captions, {length} s (stretch {k:.2f}), {len(lines)} plan lines")
if __name__ == "__main__": main(sys.argv[1])
