# The REAL app (engine/app.py) as it is, with a notebook beside it: every start and end of a step is written down with the states of what
# it reads at that very moment. Nothing of the engine is changed: each function is called as it is, before and after it a line is written.
# Used by tools/stress_flow.py only (it sets the environment: own note, own skills, stand-in agents).   usage: stress_server.py --port N --no-open
import os, sys, json, time, threading
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, os.path.join(APP, "engine"))
import diary, flow, flow_work
T = os.environ["STRESS_HOME"]; diary.LOGS = os.path.join(T, "logs"); G = threading.Lock(); F = open(os.path.join(T, "trace.jsonl"), "a", encoding="utf-8")
def put(**o):
    with G: F.write(json.dumps({"t": round(time.time(), 3), **o}, ensure_ascii=False, default=str) + "\n"); F.flush()
def states(r, k): return {x: [r.R[x]["state"], r.R[x]["v"], (r.S["{}.{}".format(*r.maker_of[x])]["state"] if x in r.maker_of else "given")] for x in r.needs(k)}
B, FI, FA, DR = flow.FlowRun.begin, flow.FlowRun.finish, flow.FlowRun.fail, flow.FlowRun.dropped
def begin(self, k):
    s = self.S[k]; was, n, pend = s["state"], states(self, k), json.loads(json.dumps(s.get("pend") or {})); used = dict(s.get("used") or {}); at = [x for x in self.jobs]; done = B(self, k)
    put(e="skip" if done else "begin", v=self.name, k=k, was=was, mode=self.S[k]["mode"], needs=n, used=used, pend=pend, beside=at); return done
def finish(self, k, job, out):
    mine = self.mine(k, job); v0 = {g: self.R[g]["v"] for g in job.gives if g in self.R}
    if mine: put(e="end", v=self.name, k=k)
    FI(self, k, job, out)
    if mine: put(e="made", v=self.name, k=k, mode=job.mode, new=[g for g, v in v0.items() if g in self.R and self.R[g]["v"] != v], issues=len(out.get("issues") or []) if "issues" in out else None)
def fail(self, k, job, why): put(e="fail", v=self.name, k=k, why=why, attempt=job.attempt); FA(self, k, job, why)
def dropped(self, k, job): put(e="dropped", v=self.name, k=k); DR(self, k, job)
flow.FlowRun.begin, flow.FlowRun.finish, flow.FlowRun.fail, flow.FlowRun.dropped = begin, finish, fail, dropped
U = flow_work.Maker.units
def units(self, job): L = U(self, job); put(e="units", v=job.run.name, k=job.key, n=len(L), names=[u[0] for u in L][:40], letters=[len(u[1]) for u in L][:40]); return L
flow_work.Maker.units = units
if __name__ == "__main__":
    import app; app.main()
