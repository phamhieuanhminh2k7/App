# The one box of its own of the workflow "Talk Short (form 3)": the Editor as the orchestrator (engine/bench_form3_work.py). All other boxes are form 2's; the teams inside them: engine/kinds/talk/form3/blocks.py. Loaded by the last line of engine/flow_tools_studio.py.
import importlib, sys
import flow_tools as T, flow_tools_talksplit as TS
import flow_block                                                              # an app that was opened before engine/flow_block.py knew "before" and "sees" reads it again, with the names other kinds had put into it
if not hasattr(flow_block, "KEEPS_PARTS") or "before" not in flow_block.BLOCK or "role" not in flow_block.STEP or "after" not in flow_block.BLOCK:
    _c, _k = dict(flow_block.CODE), dict(flow_block.CHECKS); importlib.reload(flow_block); [flow_block.CODE.setdefault(k, v) for k, v in _c.items()]; [flow_block.CHECKS.setdefault(k, v) for k, v in _k.items()]
import flow_block_form3; importlib.reload(flow_block_form3)
RUNS_CODE = True
def fresh(): TS.fresh(); n = "bench_form3_work"; return importlib.reload(sys.modules[n]) if n in sys.modules else importlib.import_module(n)
def lead(job, maker): return fresh().lead(job, maker)
lead.__module__ = __name__; T.TOOLS["f3_lead"] = {"fn": lead, "about": "The orchestrator: chooses the passages of a short, plans it moment by moment, and names which agents work at which moment", "notes": True, "faults": False}
if "bench_form3_work" in sys.modules: fresh()                                 # the route tools/fresh renews what stands behind the teams too
