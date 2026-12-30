# How a video stands: ONE rule for its state, ONE for what waits for him, ONE for whether anything of it can still spend. Every place asks here:
# the desktop's Projects, its video page, the bar's number, Notifications, Activity, Search, the phone's door and the assistant. Nothing else counts
# or judges by itself (python tools/test_one_truth.py drives a run through every state and asks them all).
#   state      new | working | waits | stopped | failed | finished | parked      (the words he reads are in WORDS, the same in preview/ and phone/h)
#   waits      every open thing he can answer and did not say "Not yet" to: an approval, a thing to give, a question (also one that went on with its
#              guess), an agent that stopped, the ceiling, the warning above the expected credits. News waits for nothing.
#   can_stop   something of it works, or may begin by itself: there Stop is offered, whatever the state says
import copy
import flow
WORDS = {"new": "Not started", "working": "Working", "waits": "Waits for you", "stopped": "Stopped", "failed": "Stopped by a problem", "finished": "Finished", "parked": "Resting"}
LATER, REST = "Not yet", "Rest this video"                                   # one thing put off; the whole video put off
class _Kept:
    """what flow.json holds of a run that nobody has opened, in the shape the engine's own rule reads"""
    def __init__(self, run): self.r = {"hold": None, "questions": [], **run}; self.R, self.S = run.get("resources") or {}, run.get("steps") or {}
def _run(run, open_):
    """open_: False for one that is only a file yet: what stands there as at work was cut off with the app, as the engine says when it opens it (FlowRun.__init__)"""
    run = {"state": "new", **(run or {})}; cut = not open_ and any(s.get("state") == "working" for s in (run.get("steps") or {}).values())
    if cut:
        run = {**run, "steps": copy.deepcopy(run["steps"])}
        for s in run["steps"].values(): s["state"] = "todo" if s.get("state") == "working" else s.get("state")
        if run["state"] == "running": run["state"] = "stopped"
    return run
def state(run, open_=True, old=False):
    """run: the run as flow.json keeps it (FlowRun.r)"""
    return "finished" if old else flow.FlowRun.status(_Kept(_run(run, open_)))
def at_work(run, open_=True): return any(s.get("state") == "working" for s in (_run(run, open_).get("steps") or {}).values())
def can_stop(run, open_=True): r = _run(run, open_); return r["state"] == "running" or r["state"] in ("parked", "finished") and at_work(run, open_)      # what FlowRun.stop can end
def counts(x):
    """does this item of the inbox (Phone.inbox) wait for him?"""
    return bool(x["open"] and x["kind"] != "told" and not x.get("aside"))
def waiting(items): return [x for x in items if counts(x)]
def of(r, items):
    """how one opened video stands -> {state, at_work, can_stop, waits: [{id, kind, on}]}. on: the agent or the thing in the drawing, "hold" for the ceiling of the whole video"""
    old = bool(r.d.get("old")); on = lambda x: x.get("resource") or x.get("needs") or x["agent"] or "hold"
    return {"state": state(r.r, old=old), "at_work": not old and at_work(r.r), "can_stop": not old and can_stop(r.r), "waits": [{"id": x["id"], "kind": x["kind"], "on": on(x)} for x in waiting(items)]}
