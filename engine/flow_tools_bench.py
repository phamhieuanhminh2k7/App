# The two boxes of a workflow in which ONE agent makes the whole picture at a workbench of its own (25 December 2026, research/inside the app/level). Loaded by the last line of engine/flow_tools_studio.py.
#   bench       the step of that agent: it looks, writes the page, films it, looks again, keeps its log, until it is done itself
#   bench_film  code: the film of its page with the reference's own sound, untouched, and the two beside each other
# What they do stands in engine/bench_work.py and is read from the disk each time, so it can be repaired while other videos are at work in the app.
import importlib
from flow_tools import tool
RUNS_CODE = True
def fresh(): import bench, bench_work; importlib.reload(bench); return importlib.reload(bench_work)
@tool("bench", "One agent makes the whole picture by itself: it sees the reference, writes the page, films it, looks, corrects, and keeps a log of its work", notes=True)
def bench_(job, maker): return fresh().work(job, maker)
@tool("bench_film", "Lays the reference's own sound under the picture an agent made at its workbench, and shows both beside each other")
def bench_film(job, maker): return fresh().film(job, maker)
