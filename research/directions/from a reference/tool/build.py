"""THE BUILDER, the code half: a base workflow + the changes an agent wrote (parts, drops, rules, things given in advance) -> a workflow in the app's own data. Nothing is ever changed in a base's own texts: a style
becomes RULES of an agent (the app's own field, "What the owner taught you"), so what was changed can be read, taken back, and nothing else can have moved. What cannot be done is refused and said."""
import copy, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(HERE); sys.path.insert(0, HERE)
import agents as AG, parts as P
def catalogue(): return json.load(open(os.path.join(D, "catalogue.json"), encoding="utf-8"))
def base_flow(id): f = json.load(open(os.path.join(D, "flows", id + ".json"), encoding="utf-8")); f.pop("name", None); return f
def gives(a): return [g for s in a["steps"] for g in s["gives"]]
def reads(a): return list(dict.fromkeys([*(a.get("reads") or []), *(x for s in a["steps"] for x in s.get("reads") or [])]))
def holes(f):
    """a thing nobody makes, a thing nobody reads that is no result, a circle, a tool that is not there -> list of sentences"""
    M = {g: a["id"] for a in f["agents"] for g in gives(a)}; N = {r["id"]: r for r in f["resources"]}; bad = [f"nobody makes '{r}'" for r in N if N[r]["type"] == "made" and r not in M] + [f"{a['id']} reads '{x}', which is not there" for a in f["agents"] for x in reads(a) if x not in N]
    need = {a["id"]: {M[x] for x in reads(a) if x in M and M[x] != a["id"]} for a in f["agents"]}; done = set()
    while (now := {a for a in need if a not in done and need[a] <= done}): done |= now
    if len(done) < len(need): bad.append("a circle: " + ", ".join(a for a in need if a not in done))
    import flow_tools as T
    try: import ref_tools
    except ImportError as e: bad.append(repr(e))
    return bad + [f"there is no tool '{a.get('tool')}'" for a in f["agents"] if a["kind"] == "tool" and a.get("tool") not in T.TOOLS] + [f"there is no check '{s['check']}'" for a in f["agents"] for s in a["steps"] if isinstance(s.get("check"), str) and s["check"] not in T.CHECKS]
def drop(f, id):
    a = next((a for a in f["agents"] if a["id"] == id), None)
    if not a: return f"there is no agent '{id}'"
    G = gives(a); who = [b["id"] for b in f["agents"] if b is not a and set(reads(b)) & set(G)]; K = {r["id"]: r["kind"] for r in f["resources"]}
    if any(K.get(g) == "video" for g in G): return "it makes the video itself: it cannot simply go"
    if who: return f"{', '.join(who)} would be left without what it reads ({', '.join(G)})"
    f["agents"].remove(a); f["resources"][:] = [r for r in f["resources"] if r["id"] not in G]
    for b in f["agents"]: b["back"] = [x for x in b.get("back") or [] if x != id]
    return None
def change(f, base, d, given, log, sockets=None):
    """the changes of an answer, one by one; every one that cannot be done is told. Used for the first building and for a later sentence of the user"""
    for p in sorted(d.get("parts") or [], key=lambda p: p["id"] != "cutaways"):
        j = P.JOIN.get(p["id"]); why = j(f, base, sockets) if j and p["id"] in ("words_part", "sound_part") else j(f, base) if j else "it lives inside other workflows; nobody has made it a plug for this one yet"
        log.append({"do": "part", "what": p["id"], "ok": not why, **({"why not": why} if why else {})})
    gone = {x["agent"] for x in d.get("drop") or []}; new = {a["id"] for a in f["agents"]} - {a["id"] for a in base_flow(base)["agents"]}; out = [p for p, I in P.INSIDE.items() if gone & new & set(I)]
    d = {**d, "unplug": [*(d.get("unplug") or []), *({"id": p} for p in out if p not in [u["id"] for u in d.get("unplug") or []])], "drop": [x for x in d.get("drop") or [] if not any(x["agent"] in P.INSIDE[p] for p in out)]}      # whoever drops some agents of a part means the part
    for x in d.get("unplug") or []: why = P.unplug(f, x["id"]); log.append({"do": "part taken out", "what": x["id"], "ok": not why, **({"why not": why} if why else {})})
    for x in d.get("drop") or []: why = drop(f, x["agent"]); log.append({"do": "drop", "what": x["agent"], "ok": not why, **({"why not": why} if why else {})})
    A = {a["id"]: a for a in f["agents"]}
    n = 0
    for t in d.get("take_back") or []:
        for a in A.values():
            k = len(a.get("rules") or []); a["rules"] = [r for r in a.get("rules") or [] if r.get("note") != t]
            if len(a["rules"]) < k: n += 1; log.append({"do": "rule taken back", "what": f"{a['id']} {t}", "ok": True})
    last = max([int(r["note"][1:]) for a in A.values() for r in a.get("rules") or [] if str(r.get("note", "")).startswith("R")] or [0])
    for r in d.get("rules") or []:
        a = A.get(r["agent"]); why = f"there is no agent '{r['agent']}'" if not a else "it is code: code reads no rules" if a["kind"] == "tool" else ""
        if not why: last += 1; a.setdefault("rules", []).append({"text": r["text"], "reason": r.get("because", ""), "reach": "always", "note": f"R{last}"})
        log.append({"do": "rule", "what": r["agent"], "text": r["text"], "ok": not why, **({"why not": why} if why else {})})
    V = {r["id"] for r in f["resources"] if r["type"] == "variable"}
    for g in d.get("give") or []:
        why = "" if g["resource"] in V else f"'{g['resource']}' is nothing the user gives here"; t = g["text"] if isinstance(g["text"], str) else json.dumps(g["text"], ensure_ascii=False)
        if not why: given[g["resource"]] = t
        log.append({"do": "given in advance", "what": g["resource"], "ok": not why, **({"why not": why} if why else {})})
def accepted(name, f):
    """does the app's own builder take it? (in a place of its own, never the owner's skills)"""
    import flow_skill as FS
    p = FS.path(name); assert os.path.abspath(p).replace("\\", "/").lower().startswith(AG.WORK.lower() + "/state")
    if os.path.isfile(p): os.remove(p)
    g = copy.deepcopy(f)
    for a in g["agents"]:
        for r in a.get("rules") or []: r.pop("note", None)                     # the engine's own word for a note of a video; ours is only our number
    try: FS.new(name, g); return ""
    except Exception as e: return str(e)
def clean(f):
    g = copy.deepcopy(f)
    for a in g["agents"]:
        for r in a.get("rules") or []: r.pop("note", None)
    return g
def told(f, given=None):
    """a workflow as an agent reads it"""
    L = []
    for r in f["resources"]:
        if r["type"] == "variable": L.append(f"THE USER GIVES: {r['id']} ({r['name']}: {r['about']})" + (f"\n  GIVEN IN ADVANCE, the same for every video:\n{given[r['id']]}" if given and r["id"] in given else ""))
    for a in f["agents"]:
        L.append(f"\n[{a['id']}] {a['name']} ({'code, reads no rules' if a['kind'] == 'tool' else a['kind'] + ', ' + str(a['model'])}) reads {', '.join(reads(a))}; gives {', '.join(gives(a))}: {'; '.join(w for s in a['steps'] for w in s['works'])}")
        if a["kind"] != "tool": L.append("  ITS OWN TEXT:\n" + a["instructions"])
        for r in a.get("rules") or []: L.append(f"  RULE {r.get('note', '')}: {r['text']} (because: {r.get('reason', '')})")
    return "\n".join(L)
def picture(f, base, log, say=""):
    """the workflow in rows a person can read in ten seconds"""
    B = {a["id"] for a in base_flow(base)["agents"]}; L = [say, ""] + [f"{'+ ' if a['id'] not in B else '  '}{a['name']}" + (f"   <- {len(a['rules'])} rules of this style" if a.get("rules") else "") for a in f["agents"]] + [f"- {x}   (not in this one)" for x in B - {a["id"] for a in f["agents"]}]; return "\n".join(L)
OWN = """

THESE ARE THE USER'S OWN VIDEOS, SEVERAL OF THEM, laid beside each other (the breakdown above is what they share; the counts were made by code). A finding under ALWAYS becomes a firm rule or a fixed value, exactly. MOSTLY becomes a rule that says "usually" and when not. CHANGES never becomes a rule: the agent stays free, with the span as its bounds, or it is asked for each video. "because" names the count, like "6 of 6".
"""
def build(ref, breakdown, choice, model="sonnet", own=None):
    C = catalogue(); W = {w["id"]: w for w in C["workflows"]}; b = choice["base"]
    if b not in W: return {"base": b, "say": choice.get("say"), "log": [], "refused": "nothing here makes such a picture; nearest: " + str(choice.get("nearest"))}
    f, given, log = base_flow(b), {}, []; first = {"parts": choice.get("parts") or [], "drop": choice.get("drop") or []}; change(f, b, first, given, log, W[b].get("sockets"))
    forms = "\n\n".join(P.READS[x] for x in [b, *[l["what"] for l in log if l["do"] == "part" and l["ok"]]] if x in P.READS) or "nothing: this workflow takes no such form"
    extra = "This workflow also reads the person's earlier videos itself (numbers and stills): the app gives it the shown video for that. Do not repeat for its reader what can be seen there." if any(r["id"] == "earlier" for r in f["resources"]) else ""
    d, c, s, _ = AG.ask("fitter", model, AG.FITTER, "WHAT THE VIDEO IS MADE OF\n" + json.dumps(breakdown, ensure_ascii=False, indent=1) + (OWN + AG.fits(own) if own else "") + "\n\nTHE CHOICE\n" + json.dumps({k: choice.get(k) for k in ("base", "why", "parts", "new", "say")}, ensure_ascii=False, indent=1) + "\nDone by code already: " + json.dumps(log, ensure_ascii=False) + "\n\nWHAT CODE READS (\"give\")\n" + forms + "\n" + extra + "\n\nWHAT IT CANNOT\n" + W[b]["cannot"] + "\n\nTHE WORKFLOW\n" + told(f))
    change(f, b, {"rules": d.get("rules"), "give": d.get("give")}, given, log); why = holes(f); ok = accepted("From " + ref, f)
    return {"name": "From " + ref, "base": b, "say": choice.get("say"), "flow": f, "given": given, "log": log, "ask": d.get("ask"), "cannot": d.get("cannot"), "new": choice.get("new"), "holes": why, "the app says": ok or "taken", "credits of the fitter": c, "seconds": s}
def save(x, to):
    json.dump(x, open(to, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sys.path.insert(0, HERE); r, bd, ch, to, *m = sys.argv[1:]; q = json.load(open(bd, encoding="utf-8"))
    x = build(r, q["breakdown"], json.load(open(ch, encoding="utf-8"))["choice"], *(m[:1] or ["sonnet"]), own=q if "always" in q else None); save(x, to)
    print(x.get("say")); print("holes:", x.get("holes"), "| the app says:", x.get("the app says"), "| credits", x.get("credits of the fitter")); [print(("ok   " if l["ok"] else "NOT  ") + l["do"], l["what"], l.get("text", ""), l.get("why not", "")) for l in x["log"]]; print("given:", json.dumps(x.get("given"), ensure_ascii=False)[:2500]); print("ask:", json.dumps(x.get("ask"), ensure_ascii=False)); print("cannot:", x.get("cannot"))
