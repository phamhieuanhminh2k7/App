# WHO SAW WHAT, from the finished frames (the floor's trace, ten a second), and the clue checks against the story table. No model.
import json, sys
D = "research/night of roles/whole road story"
def main(n):
    job = f"{D}/{n}"; tr = json.load(open(job + "/out/trace.json", encoding="utf-8")); s = json.load(open(job + "/video/story.json", encoding="utf-8")); W = json.load(open(job + "/video/world.json", encoding="utf-8"))
    P = {p["id"]: p["name"] for p in s["people"]}; rooms = {r["id"]: r["name"] for r in W["rooms"]}; culprit = s["secret"]["culprit"]
    inside = lambda b: b[0] >= -5 and b[1] >= -5 and b[2] <= 1085 and b[3] <= 1925
    def covered(things, th, c):
        return any(o["kind"] in ("board", "look", "eject", "ending", "alert") and o["a"] > .5 and o["b"][0] <= c[0] <= o["b"][2] and o["b"][1] <= c[1] <= o["b"][3] and o["id"] != th["id"] for o in things)
    def view(f):
        th = f["things"]; R = {o["tag"][5:]: o["b"] for o in th if o["tag"].startswith("room:")}; dark = any(o["tag"] == "dark" and o["a"] > .5 for o in th)
        lights = []; seen = {}; people = {}
        for o in th:
            tag = o["tag"]
            if tag.startswith(("person:", "body:")) and o["a"] > .6:
                b = o["b"]; c = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2); lights.append((c, (b[3] - b[1])))
                feet = (c[0], b[3] - (b[3] - b[1]) * .3)
                if inside(b) and not covered(th, o, c):
                    room = next((r for r, q in R.items() if q[0] <= feet[0] <= q[2] and q[1] <= feet[1] <= q[3]), None)
                    people[tag] = {"room": room, "h": b[3] - b[1], "c": c}
        return th, dark, people, lights
    V = [view(f) for f in tr["frames"]]; T = [f["t"] for f in tr["frames"]]
    lines = ["WHAT THE VIEWER SAW, second by second (from the finished frames):"]
    last = None
    for k, t in enumerate(T):
        th, dark, people, _ = V[k]
        over = [o["kind"] for o in th if o["kind"] in ("board", "eject", "ending", "alert") and o["a"] > .5]
        room = {}
        for tag, v in people.items():
            if v["room"]: room.setdefault(rooms[v["room"]], []).append(P[tag.split(":")[1]] + (" (lying)" if tag.startswith("body") else ""))
        cap = next((c["text"] for c in W["captions"] if c["t0"] <= t < c["t1"]), "")
        now = (f"{'DARK ' if dark else ''}{'[' + ' '.join(over) + '] ' if over else ''}" + "; ".join(f"{r}: {', '.join(sorted(v))}" for r, v in sorted(room.items())), cap)
        if now != last: lines.append(f"{t:5.1f}  {now[0] or '(nobody on screen)'}   | {cap}"); last = now
    faults = []; lines.append("\nTHE CLUES AS PICTURES:")
    for c in s["clues"]:
        tag = "clue:" + c["id"]; good = []; why = {}
        for k, t in enumerate(T):
            th, dark, people, lights = V[k]; ring = next((o for o in th if o["tag"] == tag and o["a"] > .6), None)
            if not ring: continue
            b = ring["b"]; cen = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
            if not inside(b): why["ring cut by the frame"] = 1; continue
            if covered(th, ring, cen): why["covered by the list or a card"] = 1; continue
            if dark and not any((cen[0] - q[0]) ** 2 + (cen[1] - q[1]) ** 2 < (h * 1.0) ** 2 for q, h in lights): why["in the dark"] = 1; continue
            if c.get("who") and f"person:{c['who']}" not in people and f"body:{c['who']}" not in people: why["the person is not on screen"] = 1; continue
            if c["kind"] in ("piece left", "thing left", "empty place"):
                obj = next((o for o in th if o["a"] > .6 and (o["tag"] == "clueobj:" + c["id"] or o["tag"] == "thing:" + str(c["what"]))), None)
                if not obj: why["the thing is not drawn"] = 1; continue
                if obj["b"][2] - obj["b"][0] < 90: why["the thing is under 90 px"] = 1; continue
            good.append(t)
        run = best = 0; prev = None
        for t in good:
            run = run + 1 if prev is not None and t - prev < .15 else 1; prev = t; best = max(best, run)
        secs = best / 10
        ev = next(r for r in W["clues"] if r["id"] == c["id"])
        here = set()
        for k, t in enumerate(T):
            if t in good:
                for tag2, v in V[k][2].items():
                    if tag2.startswith("person") and v["room"] == c["room"]: here.add(tag2.split(":")[1])
        who = P.get(c.get("who"), "-"); what = next((x["name"] for x in s["things"] if x["id"] == c.get("what")), c.get("what") or "-")
        lines.append(f"{c['id']} {c['kind']}: who {who}, what {what}, room {rooms[c['room']]} | on screen {secs:.1f} s from {good[0] if good else '-'} | people in that room then: {', '.join(sorted(P[x] for x in here)) or '-'} | the story says seen by: {', '.join(P[x] for x in c['seen_by']) or 'no one (only the viewer)'}")
        if secs < 1.5: faults.append(f"F2 {c['id']} visible only {secs:.1f} s ({', '.join(why) or 'short'})")
    # the secret: the culprit must not be seen while doing a hidden deed
    for e in s["events"]:
        if not e["hidden"] or e["kind"] not in ("take", "put", "switch", "attack"): continue
        a, b = W["times"][e["id"]]; hit = [t for k, t in enumerate(T) if a + .2 <= t <= b - .2 and f"person:{e['who'][0]}" in V[k][2]]
        if hit: faults.append(f"F6 {e['id']} ({e['kind']}, hidden) but {P[e['who'][0]]} is on screen at {hit[0]}")
    lines.append("\nFRAME FAULTS: " + ("; ".join(faults) or "none"))
    open(job + "/out/who saw what.txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    json.dump(faults, open(job + "/out/frame faults.json", "w", encoding="utf-8"), indent=1)
    print("\n".join(lines[-len(s['clues']) - 2:]))
if __name__ == "__main__": main(sys.argv[1])
