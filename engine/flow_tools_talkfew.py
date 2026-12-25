# The boxes of the workflow "Talk Short (few)": the same short out of a raw talk by the fewest agents, an Editor, a Maker and an Eye (25 December 2026, research/inside the app/breakdown few).
# What they do stands in engine/bench_few_work.py, read from the disk each time. Listening, the Editor's bench, the footage, the fine edge and the film are the boxes tk_... of engine/flow_tools_talkshort.py.
import importlib, sys
import flow_tools as T, flow_tools_talkshort as TS
RUNS_CODE = True
def fresh():
    TS.fresh(); n = "bench_few_work"; return importlib.reload(sys.modules[n]) if n in sys.modules else importlib.import_module(n)
def box(i, about, fn, hears=False):
    f = lambda job, maker: getattr(fresh(), fn)(job, maker); f.__module__ = __name__; T.TOOLS[i] = {"fn": f, "about": about, "notes": hears, "faults": hears}
box("tf_things", "Draws the things the plan calls new, with a small ray tracer; when there are none, nobody is asked", "things", True)
box("tf_make", "One agent writes the picture of the short on a stage that is there already; code lays the footage and the running words first, and says what stands wrong", "make", True)
box("tf_stills", "Stills of every row on sheets, and what code found on them", "stills")
