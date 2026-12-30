# THE STRUCTURE OF EVERY WORKFLOW (the owner's own words of 29 December 2026: kinds/structure.md). It stands once in the app, there. The chat that builds workflows gets it from there, word for word.
# NOBODY REWORDS IT, shortens it or "simplifies" it, whoever builds on this app: Claude drifted away from it in several builds. If something seems to collide with it, ask him first. tools/test_structure.py holds his words
# and this file against each other. wrong() below refuses a workflow that breaks it: when it is built or changed (engine/flow_skill.py apply, new, write of a drawing) and when a video is started (engine/flow.py start).
# So that it can be kept, code puts the video together (engine/together.py): a hidden step is added here, nobody has to think of it.
import copy, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE, "kinds", "structure.md"); BOX, FILM, VIDEO, TOOL, UPDATE = "assignments", "code_puts_it_together", "video", "film_together", "update"
def law():
    with open(FILE, encoding="utf-8") as f: return f.read().strip()
reads = lambda a: list(dict.fromkeys(x for s in a["steps"] for x in (s.get("reads") or a["reads"])))
gives = lambda a: [g for s in a["steps"] for g in s["gives"]]
code = lambda a: a["kind"] == "tool"
def holds_for(o):
    """every workflow of agents that work with their own tools, or on the seats. (What a tool of an older kind of video lays out by itself is not touched.)"""
    return any(a.get("hands") for a in o["agents"]) or any((s.get("tool") or "").startswith("seat_") for a in o["agents"] for s in a["steps"])
def makers(o):
    """the agents with assigned work, in the order in which their changes lie on each other: who reads another's log lies on top of it"""
    return [a for L in levels(o) for a in L]
def levels(o):
    """the same agents in groups, from the bottom to the top: those of one group work side by side, none of them reads another's log"""
    kind = {r["id"]: r["kind"] for r in o["resources"]}; L = [a for a in o["agents"] if not code(a) and not a.get("rests") and any(kind.get(g) in ("change", "log") for g in gives(a))]; by = {g: a["id"] for a in L for g in gives(a)}; deep = {}
    def d(a, seen=()): return deep.setdefault(a["id"], max([1 + d(b, (*seen, a["id"])) for b in L if b["id"] not in seen and b is not a and any(by.get(x) == b["id"] for x in reads(a))], default=0))
    return [[a for a in L if d(a) == n] for n in sorted({d(a) for a in L})]        # inside a group: as they stand in the workflow
def wrong(o):
    """what breaks the structure, in plain words, each with the agent it is about -> [text]"""
    if not o["agents"] or not holds_for(o): return []
    R = {r["id"]: r for r in o["resources"]}; name = lambda x: f'"{R[x]["name"]}"' if x in R else x; kind = lambda x: (R.get(x) or {}).get("kind"); A = [a for a in o["agents"] if not a.get("helps")]; maker = {g: a for a in A for g in gives(a)}; bad = []
    M = makers(o); mine = {a["id"] for a in M}; starts = [a for a in A if BOX in gives(a)]; logs = {g for a in M for g in gives(a) if kind(g) == "log"}
    if VIDEO in R and VIDEO not in maker and any(VIDEO in reads(a) and not a.get("rests") for a in A): bad.append(f'the id {VIDEO} belongs to the finished video that code puts together: give {name(VIDEO)} another id')
    if not starts: bad.append(f'nobody gives the one box "Assignments" (id {BOX}): the Allocator is missing, and it starts all the work')
    elif R[BOX]["name"] != "Assignments": bad.append(f'the box the Allocator gives is called "Assignments", not {name(BOX)}')
    for a in starts:
        if gives(a) != [BOX]: bad.append(f'{a["name"]} gives more than the one box "Assignments": ' + ", ".join(name(g) for g in gives(a) if g != BOX) + ". What it decides, and the files that belong to it, go into that box")
        if code(a) or a.get("rests"): bad.append(f"{a['name']} starts all the work, so it is an agent that works")
    if not M: bad.append("no agent has assigned work: nobody gives a change of the video and a change log")
    for a in M:
        if a in starts: continue
        G = [kind(g) for g in gives(a)]
        if sorted(G) != ["change", "log"]: bad.append(f"{a['name']} gives " + (", ".join(name(g) for g in gives(a))) + ": an agent with assigned work gives two things, its change of the video (kind change) and its change log (kind log)")
        if BOX not in reads(a): bad.append(f'{a["name"]} does not read "Assignments": every agent links to it and reads its own part')
        for x in reads(a):
            if x != BOX and x not in logs: bad.append(f"{a['name']} reads {name(x)}: agents work together only through the Assignments and the change logs. " + ("It reads that agent's change log instead" if kind(x) in ("change", "video") else "What it needs of it, the Allocator writes into its part of the Assignments"))
    for a in A:
        if code(a) or a["id"] in mine or a in starts: continue
        if any(kind(g) in ("video", "change") for g in gives(a)): bad.append(f"{a['name']} gives a video: the video is put together by code out of the changes. If it has assigned work, it gives its change and its change log"); continue
        if a.get("rests") or any(kind(x) == "video" and x in maker for x in reads(a)):      # it looks at the finished video: the final reviewer
            if any(g in reads(b) for g in gives(a) for b in A) or a.get("back") or a.get("finds"): bad.append(f"{a['name']} is outside of the workflow: nobody reads what it says, and it sends nothing back")
            if (L := [x for x in reads(a) if x in maker and not code(maker[x])]): bad.append(f"{a['name']} is outside of the workflow: it reads only the finished video, not " + ", ".join(map(name, L)))
            continue
        for x in reads(a):
            if kind(x) == "change": bad.append(f"{a['name']} reads {name(x)}: no agent reads a change, it reads the change log")
        if a.get("finds") and (L := [x for x in reads(a) if x not in logs]): bad.append(f"{a['name']} reads only the change logs, not " + ", ".join(map(name, L)))
        elif not a.get("finds") and any(x in logs or x == BOX for x in reads(a)): bad.append(f"{a['name']} reads the Assignments or a change log and gives no change of the video and no change log of its own")
    for a in A:                                                                # the voice goes to nobody: code lays it, the Allocator reads its seconds
        if not code(a) and (L := [x for x in reads(a) if kind(x) == "sound" and x in maker]): bad.append(f"{a['name']} reads the sound {', '.join(map(name, L))}: code lays the voice into the video. Its seconds stand in a text, and the Allocator reads that")
    if not bad and not any(code(a) and {g for b in M for g in gives(b) if kind(g) == "change"} <= set(reads(a)) or any((s.get("tool") or a.get("tool") or "") == "seat_film" for s in a["steps"]) for a in A): bad.append("no code puts the changes together into the video")
    return list(dict.fromkeys(bad))
def told(L): return "This workflow breaks the structure, so it is not taken:\n" + "\n".join("- " + x for x in L) + "\n\nTHE STRUCTURE\n" + law()
def whole(o):
    """the drawing with what code does by itself: the hidden step that puts the video together, always reading exactly the changes, logs and voices there are now -> the same drawing, changed"""
    if not any(a.get("hands") for a in o["agents"]) or any((s.get("tool") or a.get("tool") or "") == "seat_film" for a in o["agents"] for s in a["steps"]): return o
    M = makers(o); K = {r["id"]: r["kind"] for r in o["resources"]}; o["agents"] = [a for a in o["agents"] if not (code(a) and a.get("tool") == TOOL)]
    for a in o["agents"]:                                                      # an agent runs one time for a video (his word, 30 December 2026): a reviewer tells what it saw, nobody sends work back
        if a.get("hands") and (a.get("finds") == "send_back" or a.get("back")): a["finds"], a["back"] = "tell_me" if a.get("finds") else None, []; a["steps"] = [{**s, "works": [w for w in s["works"] if not re.search(r"\bback\b", w, re.I)] or ["what does not fit together"]} for s in a["steps"]]
    if M and BOX in K and not any(a["id"] == UPDATE for a in o["agents"]):      # the box at the end, connected to nothing (engine/own_skill.py). It gives nothing, so nothing waits for it
        import flow_skill as FS
        o["agents"].append({"id": UPDATE, **FS.agent({"name": "Update", "about": "After the end of a video each agent brings its own skill up to date.", "kind": "tool", "tool": UPDATE, "made_with": "Each agent itself", "reads": [], "steps": [{"works": ["skills up to date"], "gives": []}]}), "x": max([a["x"] for a in o["agents"]] or [0]), "y": max([a["y"] for a in o["agents"]] or [0]) + 150})
    if not M or BOX not in K: return o
    import flow_skill as FS
    made = {g for a in o["agents"] for g in gives(a)}; R = {r["id"]: r for r in o["resources"]}
    if VIDEO in made or VIDEO in R and any(VIDEO in reads(a) and not a.get("rests") for a in o["agents"]): return o                                                 # an agent gives it: wrong() says so
    if VIDEO not in R: r = {"id": VIDEO, **FS.resource({"name": "The whole video", "type": "made", "kind": "video", "about": "All changes together, with the voice, in full size."})}; o["resources"].append(r)
    if not R[BOX].get("holds"): R[BOX]["holds"] = ["who does what, and when"]
    L = [BOX, *(g for a in o["agents"] if a.get("finds") for g in gives(a)), *(g for a in M for g in gives(a)), *(g for a in o["agents"] if not a.get("rests") for g in gives(a) if K.get(g) == "sound")]
    o["agents"].append({"id": FILM, **FS.agent({"name": "The whole video", "about": "Code puts all changes into one video, once nothing goes back any more.", "kind": "tool", "tool": TOOL, "reads": L, "hidden": True, "steps": [{"works": ["every picture, voice, music and sounds"], "gives": [VIDEO]}]})}); return o
def ask(o):
    """refuses a drawing that breaks it"""
    import flow_skill as FS
    if (L := wrong(o)): FS.bad(told(L))
    return o
