# The page "Files" of a project: everything that lies in it, how much room it takes, and what he can do with it there.
#   recordings (footage.py) with the videos that use them, the materials, the finished videos the workflow was made from, the workflows before this one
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
    top = places.project(project); part = {"Footage/Raw": "recordings", "Footage/Analysis": "analysis", places.VIDEOS: "videos", places.REFERENCES: "references", places.FIXED: "materials"}; out = dict.fromkeys([*part.values(), "workflow"], 0)
    for x in os.listdir(top) if os.path.isdir(top) else []:
        if x == "Footage":
            for y in ("Raw", "Analysis"): out[part[f"Footage/{y}"]] += size(os.path.join(top, x, y))
        else: out[part.get(x, "workflow")] += size(os.path.join(top, x))
    out["total"] = sum(out.values()); _room[project] = (time.time(), out); return out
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
        d = safe.read_json(f, {}) or {}; out.append({"file": os.path.basename(f), "at": os.path.getmtime(f), "agents": len(d.get("agents") or []), "names": [str(a.get("name") or "") for a in d.get("agents") or []][:30]})
    return out
def view(flows, project):
    n = FS.read(project)["name"]; C = F.cards(n); U = F.used(n); state = {v["name"]: v["state"] for v in flows.videos()}
    vid = lambda d: {"name": f"projects/{os.path.basename(d)}", "title": title(d), "state": state.get(f"projects/{os.path.basename(d)}", "")}
    R = [{"id": c["name"], "name": os.path.basename(F.path(c)), "seconds": c.get("seconds"), "size": c.get("size") or 0, "state": F.state(c), "added": c.get("added") or "", "what": c.get("what") or "", "outside": F.path(c).replace("\\", "/") if c.get("at") else "", "analysis": [a["what"] for a in c.get("analysis") or []], "videos": [vid(d) for d in U.get(c["name"], [])]} for c in C]
    import take_apart, finds
    return {"files": {"project": n, "room": room(n, True), "recordings": sorted(R, key=lambda x: x["added"]), "materials": materials(n), "finds": {"used": round(finds.used(n) * 1e6), "allow": finds.allowed(n)}, "references": flows.aparts.all(n), "earlier": earlier(n), "agents": len(FS.read(n)["agents"])}}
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
    for f in L:
        if kind(f): to, had = F.beside(top, f); had or F.lay(f, to, link=False)
    if bad: raise check.Refused(f"Not taken: {', '.join(bad[:4])}. Pictures, clips, sounds, fonts and texts can be used.")
