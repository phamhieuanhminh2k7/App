# Starts the app (engine/app.py) with ONE more file of code tools (NK_TOOLS), without touching the shared engine files.
# NK_PLAIN=1: the tools made for other kinds of video (engine/flow_tools_*.py) are taken out first.
import os, sys, runpy
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, *[".."] * 4)); sys.path.insert(0, os.path.join(APP, "engine"))
def load():
    import flow_tools as T, importlib.util as U
    if os.environ.get("NK_PLAIN"):
        for D in (T.TOOLS, T.CHECKS, T.BEFORE):
            for k in [k for k, f in D.items() if (getattr(f["fn"] if isinstance(f, dict) else f, "__module__", "") or "").startswith("flow_tools_")]: del D[k]
    f = os.environ.get("NK_TOOLS")
    if f and os.path.isfile(f): s = U.spec_from_file_location("nk_tools", f); m = U.module_from_spec(s); sys.modules["nk_tools"] = m; s.loader.exec_module(m)
    return T
if __name__ == "__main__":
    load(); a = os.path.join(APP, "engine", "app.py"); sys.argv[0] = a; runpy.run_path(a, run_name="__main__")
