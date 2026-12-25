# The names the teams of "Talk Short (form 3)" use (engine/kinds/talk/form3/blocks.py). What they do: engine/bench_form3_work.py, read anew from the disk when a team begins.
import importlib, os, sys
import flow_block as F
def work(new=False):
    n = "bench_form3_work"; m = sys.modules.get(n) or importlib.import_module(n); t = os.path.getmtime(m.__file__)
    if not hasattr(m, "_read"): m._read = t if new else 0                      # read at an unknown time: the next beginning reads it again
    if new and m._read != t: m = importlib.reload(m); m._read = t
    return m
for name in ("brief", "facts", "wants", "seen", "pics", "grid", "todo", "thing_pics", "eye_pics", "eye_named", "route", "after"): F.CODE["f3_" + name] = lambda ctx, name=name: getattr(work(), name)(ctx)
F.CODE["f3_before"] = lambda ctx: work(True).before(ctx)
F.CHECKS["f3"] = lambda v, ctx, c: work().check(v, ctx, c)
F.CHECKS["f3_thing"] = lambda v, ctx, c: work().thing_faults(v, ctx, c)
