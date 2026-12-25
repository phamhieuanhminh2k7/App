# The boxes of the workflow "Talk Short": what one or two strong agents did alone (flow_tools_talkshort.py), parted into five agents with one work each (25 December 2026, research/inside the app/breakdown).
# What they do stands in engine/bench_split_work.py, read from the disk each time. Loaded by the last lines of engine/flow_tools_talkshort.py. Listening, the fine edge and the film are the boxes tk_listen, tk_edge, tk_film.
import importlib, sys
import flow_tools as T, flow_tools_talkshort as TS
RUNS_CODE = True
def fresh():
    TS.fresh(); n = "bench_split_work"; return importlib.reload(sys.modules[n]) if n in sys.modules else importlib.import_module(n)
def box(i, about, fn, hears=False):
    f = lambda job, maker: getattr(fresh(), fn)(job, maker); f.__module__ = __name__; T.TOOLS[i] = {"fn": f, "about": about, "notes": hears, "faults": hears and i != "ts_edit"}
box("ts_edit", "One agent chooses the passages of a short and plans it row by row in a form that code can read", "edit", True)
box("ts_lay", "Cuts the chosen passages, cuts the speaker out, and measures for every row where he stands and what is free", "lay")
box("ts_things", "Draws the things the plan needs and the project's store does not have; when all are there, nobody is asked", "things", True)
box("ts_scenes", "One agent puts the things and the big words of every row in their places, in a table; code draws it, measures it, shows it once", "scenes", True)
box("ts_words", "One agent sets the running words where nothing else stands; code gives them their seconds and measures", "words", True)
box("ts_stills", "Three stills of every row on sheets, and what code found on them", "stills")
import flow_work                                                              # an app that was opened before engine/flow_work.py knew "faults": the same line laid over it, harmless in a newer one
if True:
    _was = getattr(flow_work.Maker, "_hears_was", None) or flow_work.Maker.hears; flow_work.Maker._hears_was = _was
    def hears(self, a, n, Q, faults=False): s = a["steps"][n]; t = T.TOOLS.get(s.get("tool") or (a["tool"] if a["kind"] != "one" else None)) or {}; return True if faults and t.get("faults") else _was(self, a, n, Q, faults)
    flow_work.Maker.hears = hears
import os                                                                      # 25 December, on the owner's word to go faster: eight models at once in place of four, as long as this app is open (300 MB each); a new start of the app has the usual four again
if __name__ in sys.modules and not hasattr(flow_work, "_wider") and os.environ.get("FLOW_STAND_IN") is None and "flow_app" in sys.modules: flow_work._wider = True; [flow_work.ROOM.release() for _ in range(4)]
