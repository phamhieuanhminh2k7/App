# FROM THE DAYS BEFORE 29 DECEMBER 2026: footage and materials lay beside the projects, the finished videos a workflow was made from in the app's memory.
# At a start each thing goes into the project it belongs to: moved by a rename or, when several projects use it, laid into each. What belongs to no project, or
# cannot be told, stays where it lies and is written down (left()): nothing is guessed. Once all is in its project this does nothing.
import os, re, sys, glob, time, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import places, safe, footage as F
def _empty(d):
    """a folder with nothing but empty folders in it goes; one with a file stays"""
    if not os.path.isdir(d): return
    for x, _, _ in os.walk(d, topdown=False):
        try: os.rmdir(x)
        except OSError: pass
def bring():
    import workspace
    did = []; s = places.space(); names = {p.lower(): p for p in places.projects()}
    for d in sorted(glob.glob(os.path.join(glob.escape(places.STATE), "taken apart", "*"))):      # the videos that were taken apart
        a = safe.read_json(os.path.join(d, "apart.json"), {}) or {}; p = names.get(str(a.get("project")).lower())
        if not p: continue
        import take_apart; to = take_apart.folder_for(p, (a.get("video") or {}).get("title") or ""); os.makedirs(os.path.dirname(to), exist_ok=True); workspace.shift(d, to); did.append(f"the finished video \"{os.path.basename(to)}\" lies in {p} now")
    import flow_skill as FS
    for d in glob.glob(os.path.join(glob.escape(places.STATE), "workflows before", "*")):
        P = [p for p in places.projects() if FS.slug(p) == os.path.basename(d)]
        if len(P) != 1: continue
        for f in glob.glob(os.path.join(glob.escape(d), "*.flow")):
            to = places.project(P[0], places.EARLIER, os.path.basename(f)); os.makedirs(os.path.dirname(to), exist_ok=True)
            if not os.path.exists(to): workspace.shift(f, to); did.append(f"an earlier workflow lies in {P[0]} now")
    top = os.path.join(s, "Footage"); text = {d: _text(d) for p in places.projects() for d in places.videos(p)} if os.path.isdir(top) else {}
    for n in places._dirs(top):
        d = os.path.join(top, n); c = safe.read_json(os.path.join(d, "card.json"), {}) or {}; f = os.path.join(d, str(c.get("file") or "?")); way = workspace._way(d)
        P = [p for p in places.projects() if any(way.search(text[v]) for v in places.videos(p))]
        if not P or not os.path.isfile(f): continue
        for k, p in enumerate(P):
            last = k == len(P) - 1; name = F.free(p, n); to, _ = F.beside(F.raw(p), f); os.makedirs(F.home(p, name)); os.path.exists(to) or F.lay(f, to, last)
            for x in places._dirs(os.path.join(d, "Analysis")): (shutil.move if last else shutil.copytree)(os.path.join(d, "Analysis", x), F.home(p, name, x))
            F.write({**c, "project": p, "name": name, "file": F.rel(p, to), "size": os.path.getsize(to)}); here = places.project(p)
            workspace.follow(here, os.path.join(d, "Analysis"), F.home(p, name)); workspace.follow(here, f, to); did.append(f"the recording \"{n}\" lies in {p} now")
        os.remove(os.path.join(d, "card.json")); _empty(d)
    for d in (top, os.path.join(s, "Materials"), os.path.join(places.STATE, "taken apart"), os.path.join(places.STATE, "workflows before")): _empty(d)
    if os.path.isfile(f := os.path.join(s, workspace.LIST)): os.remove(f)      # the list lies in each project now
    return did
def _text(d):
    out = []
    for f in ("flow.json", "project.json"):
        try:
            with open(os.path.join(d, f), encoding="utf-8") as h: out.append(h.read())
        except OSError: pass
    return "\n".join(out)
def left():
    """what lies there still and belongs to no project -> [its path]"""
    return [f.replace("\\", "/") for d in (os.path.join(places.space(), "Footage"), os.path.join(places.space(), "Materials"), os.path.join(places.STATE, "taken apart"), os.path.join(places.STATE, "workflows before")) for f in sorted(glob.glob(os.path.join(glob.escape(d), "*")))]
