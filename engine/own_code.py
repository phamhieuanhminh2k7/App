# The code that belongs to one project alone: <workspace>/Projects/<Project>/Code/*.py. It is the project's, not the app's: it goes with it to
# another PC and into its file (engine/desk.py), and what it adds can be named only by the agents of this project.
import os, sys, glob, threading, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import places, flow_skill as FS, flow_tools as T
OWN, LOADS = {}, threading.RLock()
def of(project):
    """the tools, checks and preparations of a project's own code. Read when the project is trusted, and again when a file of it changed.
    A file there says `from flow_tools import tool, check_hook, before_hook, content, made` and stands alone (it imports no other file of Code/). Its names count in this project only"""
    d = places.project(project, places.CODE) if project else ""; F = sorted(glob.glob(os.path.join(glob.escape(d), "*.py"))) if d else []; empty = {"TOOLS": {}, "CHECKS": {}, "BEFORE": {}, "THEN": {}}
    if not F: return empty
    stamp = [d, *((f, os.stat(f).st_mtime_ns) for f in F)]
    with LOADS:
        if (had := OWN.get(project)) and had[0] == stamp: return had[1]
        try: ok = FS.read(project)["trusted"]
        except (FS.SkillError, OSError): ok = False
        if not ok: return empty                                                # somebody else's code: not a line of it is read as code before his yes
        T.INTO.tables = empty
        try:
            for f in F:
                s = importlib.util.spec_from_file_location(f"own_{FS.slug(project)}_{FS.slug(os.path.splitext(os.path.basename(f))[0])}", f); m = importlib.util.module_from_spec(s); sys.modules[s.name] = m; s.loader.exec_module(m)
        except Exception as e: raise T.Broke(f"the project's own code cannot be read: {os.path.basename(f)}: {type(e).__name__}: {e}", True)
        finally: T.INTO.tables = None
        OWN[project] = (stamp, empty); return empty
