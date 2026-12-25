# The boxes of a workflow in which one or two strong agents make a short of 45 to 60 seconds out of a raw talk (25 December 2026, research/inside the app/talk). Loaded by the last line of engine/flow_tools_bench.py.
# What they do stands in engine/bench_talk_work.py (the tools of the agents: engine/bench_talk.py) and is read from the disk each time, so it can be repaired while other videos are at work in the app.
import importlib, sys
from flow_tools import tool
RUNS_CODE = True
def fresh():
    """in the order in which they stand on each other: the app may still hold an older bench"""
    m = None
    for n in ("bench", "bench_talk", "bench_work", "bench_talk_work"): m = importlib.reload(sys.modules[n]) if n in sys.modules else importlib.import_module(n)
    return m
@tool("tk_listen", "Hears a raw talk: every word with its second, and where the talk changes its camera")
def tk_listen(job, maker): return fresh().listen(job, maker)
@tool("tk_edit", "One agent reads and watches a raw talk, chooses the passages of a short with a tool that counts them, and plans the short row by row; code checks the plan", notes=True)
def tk_edit(job, maker): return fresh().edit(job, maker)
@tool("tk_lay", "Cuts the chosen passages: the footage picture by picture, the talk's own sound, the faces, and the speaker without his background where the plan wants him so")
def tk_lay(job, maker): return fresh().lay(job, maker)
@tool("tk_edge", "The speaker without his background once more with a fine edge, on the processor, while the Maker works")
def tk_edge(job, maker): return fresh().edge(job, maker)
@tool("tk_make", "One agent makes the whole picture of the short at its workbench, over, under and beside the speakers' own footage", notes=True)
def tk_make(job, maker): return fresh().make(job, maker)
@tool("tk_film", "Films the page, lays the talk's own sound under it, and shows the short on sheets")
def tk_film(job, maker): return fresh().film(job, maker)
if "bench_talk" in sys.modules: fresh()                                       # the route tools/fresh renews what stands behind the boxes too, also under steps that are at work
import flow_tools_talksplit                                                   # the same short by five agents, one work each (research/inside the app/breakdown)
importlib.reload(sys.modules["flow_tools_talksplit"])
