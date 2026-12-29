# The page "Files" of a project: everything that lies in it, how much room it takes, and what he can do with it there.
#   recordings (footage.py) with the videos that use them, the materials, the workflows before this one
#   what he clears or throws away goes to the trash of the workspace (engine/desk.py, put_file): the room is free when it is emptied there
import os, sys, glob, time, hashlib, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import places, safe, check, library, footage as F, flow_skill as FS
KINDS = {"picture": (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"), "video": (".mp4", ".mov", ".webm", ".mkv", ".m4v", ".avi"), "sound": (".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac"), "text": (".txt", ".md", ".json", ".csv", ".srt", ".svg"), "font": (".ttf", ".otf", ".woff", ".woff2")}
kind = lambda f: next((k for k, E in KINDS.items() if f.lower().endswith(E)), "")
def size(p):
    try: return os.path.getsize(p) if os.path.isfile(p) else library.size(p)
    except OSError: return 0
_room = {}
def room(project, fresh=False):
    """how much of the disk a project takes, by its parts"""
    had = _room.get(project)
    if had and not fresh and time.time() - had[0] < 60: return had[1]
    top = places.project(project); part = {"Footage/Raw": "recordings", "Footage/Analysis": "analysis", places.VIDEOS: "videos", places.FIXED: "materials"}; out = dict.fromkeys([*part.values(), "workflow"], 0)
    for x in os.listdir(top) if os.path.isdir(top) else []:
        if x == places.REFERENCES: continue                                    # a finished video he made the workflow from is no part of the project (his word, 29 December 2026); one that still lies there from before goes at a start
        if x == "Footage":
            for y in ("Raw", "Analysis"): out[part[f"Footage/{y}"]] += size(os.path.join(top, x, y))
        else: out[part.get(x, "workflow")] += size(os.path.join(top, x))
    out["total"] = sum(out.values()); _room[project] = (time.time(), out); return out
# ---------- how much the materials of a project may take: his own files and what the Finder brings, together. Recordings and videos do not count ----------
LIMIT = "finds.json"                                                           # {"allow_mb": a number; 0 = no limit, said for this project; "finder": it may download without asking}; no number = the default of the app (Settings: materials_mb)
def _mb(x): return x if isinstance(x, (int, float)) and not isinstance(x, bool) and x >= 0 else None
def limit_default(): return _mb((safe.read_json(os.path.join(places.STATE, "settings.json"), {}) or {}).get("materials_mb")) or None
def limit(project):
    """-> {used (bytes), mb (what holds, None = no limit), own (said for this project, 0 = none), default}"""
    own = _mb((safe.read_json(places.project(project, LIMIT), {}) or {}).get("allow_mb")); d = limit_default(); return {"used": size(places.project(project, places.FIXED)), "mb": (d if own is None else own) or None, "own": own, "default": d}
def good_limit(mb):
    if mb is not None and (_mb(mb) is None or mb and not 1 <= mb <= 1_000_000): raise ValueError("Say how much, for example 300 MB or 2 GB.")
    return mb
def _say(project, **m): safe.write_json(places.project(project, LIMIT), {**(safe.read_json(places.project(project, LIMIT), {}) or {}), **m})
def set_limit(project, mb): _say(project, allow_mb=good_limit(mb))
def finder_may(project): return (safe.read_json(places.project(project, LIMIT), {}) or {}).get("finder") is True      # may the Finder download for this project without asking? A limit alone is no permission
def let_finder(project, yes): _say(project, finder=yes is True)
def say_mb(n): return f"{n / 1000:.3g} GB" if n >= 999.5 else f"{n:.0f} MB" if n >= .95 or not n else "less than 1 MB"
def fits(project, more):
    """before more bytes come into the materials"""
    x = limit(project)
    if x["mb"] and more > 0 and x["used"] + more > x["mb"] * 1e6: raise check.Refused(f"Not taken: the materials would then take {say_mb((x['used'] + more) / 1e6)}, and the limit of this project is {say_mb(x['mb'])}.")
def title(d): return str((safe.read_json(os.path.join(d, "project.json"), {}) or {}).get("title") or os.path.basename(d))
def materials(project):
    import workspace; top = places.project(project, places.FIXED); src = safe.read_json(os.path.join(top, SOURCES), {}) or {}; out = []
    for f in workspace.materials(project):
        if f == SOURCES: continue
        p = os.path.join(top, *f.split("/")); out.append({"file": f, "name": os.path.basename(f), "kind": kind(f), "size": size(p), "at": os.path.getmtime(p), **({"from": src[f]} if f in src else {})})
    return out
SOURCES = "sources.json"                                                       # where a material came from, when the app brought it
def earlier(project):
    out = []
    for f in sorted(glob.glob(places.project(glob.escape(project), places.EARLIER, "*.flow")), key=os.path.getmtime, reverse=True):
        d = safe.read_json(f, {}) or {}; out.append({"file": os.path.basename(f), "at": os.path.getmtime(f), "agents": len(d.get("agents") or []), "from": str(d.get("made_from") or ""), "names": [str(a.get("name") or "") for a in d.get("agents") or []][:30]})
    return out
def view(flows, project):
    n = FS.read(project)["name"]; C = F.cards(n); U = F.used(n); state = {v["name"]: v["state"] for v in flows.videos()}
    vid = lambda d: {"name": f"projects/{os.path.basename(d)}", "title": title(d), "state": state.get(f"projects/{os.path.basename(d)}", "")}
    R = [{"id": c["name"], "name": os.path.basename(F.path(c)), "seconds": c.get("seconds"), "size": c.get("size") or 0, "state": F.state(c), "added": c.get("added") or "", "what": c.get("what") or "", "outside": F.path(c).replace("\\", "/") if c.get("at") else "", "analysis": [a["what"] for a in c.get("analysis") or []], "videos": [vid(d) for d in U.get(c["name"], [])]} for c in C]
    w = FS.read(n)
    return {"files": {"project": n, "room": room(n, True), "recordings": sorted(R, key=lambda x: x["added"]), "materials": materials(n), "limit": limit(n), "finder": finder_may(n), "earlier": earlier(n), "agents": len(w["agents"]), "from": str(w.get("made_from") or "")}}
def thing(project, what, i, state_dir):
    """the picture of a thing on that page -> its file, or None. Never a path from outside"""
    n = FS.read(project)["name"]
    if what == "recording":
        c = next((c for c in F.known(n) if c["name"] == i), None)
        if not c: return None
        to = os.path.join(state_dir, "thumbs", f"{c.get('print') or hashlib.sha1(i.encode()).hexdigest()[:20]}.jpg")
        if not os.path.isfile(to):
            if not F.there(c): return None
            os.makedirs(os.path.dirname(to), exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(round((c.get("seconds") or 0) * .1, 2)), *safe.SAFE_IN, "-i", F.path(c), "-frames:v", "1", "-vf", "scale=240:-2", "-threads", "2", to], timeout=60)
        return to if os.path.isfile(to) else None
    if what == "piece":
        import kit
        a, _, b = str(i).partition("/"); f = kit.shown(n, os.path.basename(a), b) if a == os.path.basename(a) and a not in ("", ".", "..") else None; return f if f and safe.inside(f, places.project(n, places.CODE)) else None
    if what == "material":
        top = places.project(n, places.FIXED); p = os.path.join(top, *str(i).split("/"))
        return p if safe.inside(p, top) and os.path.isfile(p) and kind(p) in ("picture", "video") else None
    return None
def usable(project):
    """the materials that go with a project when it is given away -> [the files]"""
    import workspace; return [places.project(project, places.FIXED, *f.split("/")) for f in workspace.materials(project) if kind(f)]
def add_materials(project, L):
    """his own files, copied into the project's Materials. Only what an agent can use: nothing that can run"""
    top = places.project(project, places.FIXED); bad = [os.path.basename(f) for f in L if not kind(f)]
    new = [f for f in L if kind(f) and not F.beside(top, f)[1]]; fits(project, sum(map(size, new)))      # all of them or none
    for f in new: to, had = F.beside(top, f); had or F.lay(f, to, link=False)
    if bad: raise check.Refused(f"Not taken: {', '.join(bad[:4])}. Pictures, clips, sounds, fonts and texts can be used.")
