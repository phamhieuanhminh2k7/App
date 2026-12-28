# The boxes of "a piece of a reference, made with free footage" in its three forms (28 December 2026, research/inside the app/who tells whom). Loaded by the last line of engine/flow_tools_studio.py. What they do: engine/piece_work.py, read from the disk each time.
import importlib, sys
from flow_tools import tool
RUNS_CODE = True
def fresh():
    m = None
    for n in ("by_hand", "record", "bench", "bench_piece", "bench_work", "piece_work"): m = importlib.reload(sys.modules[n]) if n in sys.modules else importlib.import_module(n)
    return m
@tool("piece_alone", "One agent makes the whole piece by itself at its workbench, with the free clips it was given, and hands down what it learnt", notes=True)
def piece_alone(job, maker): return fresh().alone(job, maker)
@tool("piece_film", "Films the page, lays the reference's own sound under it, and both above each other")
def piece_film(job, maker): return fresh().film(job, maker)
def box(i, about, fn, file="piece_team"):
    import flow_tools as T
    def f(job, maker):
        fresh(); file != "piece_team" and "piece_team" in sys.modules and importlib.reload(sys.modules["piece_team"]); m = importlib.reload(sys.modules[file]) if file in sys.modules else importlib.import_module(file); return getattr(m, fn)(job, maker)
    f.__module__ = __name__; T.TOOLS[i] = {"fn": f, "about": about, "notes": False, "faults": False}
box("piece_lead", "The orchestrator plans the film and writes an order for every agent it needs", "lead")
box("piece_askback", "Every agent says what it understood, assumes and does not know; the orchestrator answers all at once", "askback")
box("piece_agent", "One agent builds its layer of the whole film from its order; code runs and measures it", "agent")
box("piece_join", "All layers on one stage: stills of every moment beside the reference, and what code found", "join")
box("piece_eye", "Looks at the stills for the first time, names faults and whose they are, and has them mended", "eye")
box("piece_crew", "A team inside one agent: a manager writes the jobs, small workers build the pieces, code runs them, a reviewer looks when it is needed", "crew", "piece_crew")
box("piece_load", "Measures how much one small worker can carry: the jobs of a finished video again, one, an agent's, all at once", "load", "piece_load")
