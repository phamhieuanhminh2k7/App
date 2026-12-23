# The eight cases of the campaign study (research/marketing campaign/REPORT.md, 6.4) tried on its workflow in a test copy of the app, through the
# routes, with stand-ins. Free. Then the size: a run as large as the largest, timed.    python tools/stress_cases.py
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import stress_flow as F
sys.stdout.reconfigure(encoding="utf-8"); OUT = {}
def say(n, **k): OUT[n] = k; print(n, json.dumps(k, ensure_ascii=False)[:1800], flush=True)
def work(L): return {"steps that worked": [x["k"] for x in L if x["e"] == "begin"], "looked, nothing to do": [x["k"] for x in L if x["e"] == "skip"], "subagents": {x["k"]: x["n"] for x in L if x["e"] == "units"}}
def main():
    app = F.App()
    try:
        app.start(); w = F.workflow("marketing campaign"); d, _ = F.load(app, "m", w); S = w["name"]; app.answers(F.answers(d)); new = lambda t: F.Video(app, S, d, "campaign " + t)
        v = new("one"); v.start(); print("whole:", v.drive())
        n = F.noted(v, "market_scripts", "script 3: one word"); say("1 one word in one script", **{k: n[k] for k in ("on", "adjusted", "looked, nothing to do", "end")}, subagents=work(v.trace())["subagents"], files=[v.res("files")["v"], "one version of the whole list"])
        f = app.file("logo.png"); m = v.do("add", paths=[f])["materials"]["variable"][-1]["id"]; t = time.time(); a = v.do("give", resource="brand_kit", material=[m]); b = v.do("give", resource="brand_kit", material={"text": "the new logo, in words"}); e = v.drive(); say("2 another logo when all is made", as_a_file=a, as_words=b, end=e, **work(v.trace(t)))
        x = new("ill"); x.start(); e = x.drive(hold=["market_scripts"]); r = x.run(); say("3 one language's reader is ill (the gate on the scripts of all languages waits)", end=e, waits=[i for i, q in r["resources"].items() if q["state"] == "approval"], done=[k for k, s in r["steps"].items() if s["state"] == "done"], not_started=[k for k, s in r["steps"].items() if s["state"] == "todo"])
        ans = F.answers(d); good = ans["voice_maker.0"]; ans["voice_maker.0"] = [{"fail": "the voice service's daily limit was reached at line 15 of 22"}] * 2 + [good] * 9; app.answers(ans); x = new("voices"); x.start(); e = x.drive(); r = x.run(); t = time.time(); x.do("go_on", agent="voice_maker"); e2 = x.drive(); say("4 the voice stops at 15 of 22", end=e, voices=r["resources"]["voices"], done=sum(s["state"] == "done" for s in r["steps"].values()), waiting=[k for k, s in r["steps"].items() if s["state"] == "todo"], after_go_on=e2); app.answers(F.answers(d))
        x = new("concept"); x.start(); x.drive(lambda r: r["resources"]["learnings"]["state"] == "approval"); n = F.noted(x, "concepts", "concept 2 is refused: take it out"); say("5 the client refuses one concept", **{k: n[k] for k in ("adjusted", "looked, nothing to do", "end")})
        x = new("row"); x.start(); x.drive(); t = time.time(); x.do("note", on="rows", text="row 17: the logo is too small; this holds for the whole master"); x.drive(lambda r: r["resources"]["rows"]["state"] == "approval", hold=["rows"]); got = [(y["k"], y["pend"]["notes"][0]["text"]) for y in x.trace(t) if y["e"] == "begin" and y["pend"].get("notes")]; t = time.time(); x.do("approve", resource="rows"); e = x.drive(); say("6 a note on row 17 with the reach master", went_to=got, end=e, **work(x.trace(t)))
        x = new("numbers"); x.start(); e = x.drive(hold=[]); G = []
        for k in (1, 2, 3): t = time.time(); o = x.do("give", resource="results", material={"text": f"numbers of day {k}"}); e = x.drive(); G.append({"answer": o, "end": e, "holds": x.res("results")["text"], **{q: work(x.trace(t))[q] for q in ("steps that worked",)}})
        say("7 numbers come three times", as_words=G); f = [app.file(f"numbers {k}.csv", f"a,b\n{k},1") for k in (1, 2)]; M = [q["id"] for q in x.do("add", paths=f)["materials"]["variable"][-2:]]; G = []
        for m in M: o = x.do("give", resource="results", material=[m]); x.drive(); G.append((o, x.res("results")["text"]))
        say("7b as files", files=G)
        a = new("first"); a.start(); T0 = time.time()
        while time.time() - T0 < 60:                                        # everything but the last numbers
            r = a.run(); go = [i for i, q in r["resources"].items() if q["state"] == "approval"]; gi = [i for i, q in r["resources"].items() if q["state"] == "give" and i not in ("posted", "results")]
            for i in go: a.do("approve", resource=i)
            for i in gi: a.give(i)
            if not go and not gi and not any(s["state"] == "working" for s in r["steps"].values()) and r["resources"]["results"]["state"] == "give": break
            time.sleep(0.1)
        b = new("second"); b.start(); eb = b.drive(); st = [(q["title"], q["state"]) for q in next(q for q in app.call("/flow/skills")["skills"] if q["name"] == S)["videos"]][:2]; ea = a.drive(); say("8 the second run starts while the first waits for its numbers", list_said=st, second=eb, first_afterwards=ea, passes_between=("nothing: 'next_message' of the first is not a thing the second can take", b.R["last_round"]["type"]))
        # size: 28 agents, 42 resources, 42 rows in every list, 20 notes on it
        n = 28; res = [{"id": "r0", "name": "Start", "type": "variable", "kind": "text"}] + [{"id": f"r{i}", "name": f"Thing {i}", "type": "made", "kind": "list"} for i in range(1, 42)]; ags = []; k = 1
        for i in range(n):
            g = [f"r{k}"] + ([f"r{k + 1}"] if i < 41 - n else []); ags.append({"id": f"a{i}", "name": f"Agent {i}", "x": i * 100, "y": 0, "reads": ["r0"] if i == 0 else [f"r{max(1, k - 1)}", f"r{max(1, k - 4)}"] if k > 1 else ["r0"], "instructions": "word " * 1500, "steps": [{"works": ["work"], "gives": g}]}); k += len(g)
        for a in ags: a["reads"] = list(dict.fromkeys(a["reads"]))
        big = {"name": "The large one", "resources": res, "agents": ags}; d2, rep = F.load(app, "big", big); print("load", rep["refused"], rep["kb"], "KB")
        for rows in (6, 42):
            app.answers(F.answers(d2, n=rows)); v = F.Video(app, "The large one", d2, f"large {rows}"); n0 = len(app.ev); v.start(); e = v.drive(limit=300); L = v.trace(); s1 = (F.size(app, v), round(max(q[1] for q in app.ev[n0:]) / 1024, 1), round(1000 * sorted(v.gets)[len(v.gets) // 2]))
            for i in range(15): F.noted(v, f"r{1 + i * 2}", "a small wish. " * 20)
            g = []
            for _ in range(20): t = time.time(); v.get(); g.append(time.time() - t)
            gap = []
            for a_, b_ in zip([y for y in v.trace() if y["e"] == "end"], [y for y in v.trace() if y["e"] == "end"][1:]): gap.append(b_["t"] - a_["t"])
            o = v.get(); import glob; fl = os.path.join(app.T, "state", v.name, "flow"); say(f"size, {rows} rows in a list", end=e, seconds=round(L[-1]["t"] - L[0]["t"], 1), after_the_run={"flow.json KB": s1[0], "largest event KB": s1[1], "GET ms": s1[2]}, after_15_notes={"flow.json KB": F.size(app, v), "largest event KB": round(max(q[1] for q in app.ev[n0:]) / 1024, 1), "GET ms": round(1000 * sorted(g)[10]), "answer of GET KB": round(len(json.dumps(o)) / 1024), "skill part KB": round(len(json.dumps(o["skill"])) / 1024), "says": len(o["run"]["says"]), "files in flow": sum(len(z) for _, _, z in os.walk(fl)), "folder MB": round(sum(os.path.getsize(os.path.join(p, q)) for p, _, z in os.walk(fl) for q in z) / 1e6, 1)}, seconds_between_two_steps=round(sorted(gap)[len(gap) // 2], 2))
        json.dump(OUT, open(os.path.join(__import__("tempfile").gettempdir(), "stress_cases.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("log:", [l for l in open(os.path.join(app.T, "app.log"), encoding="utf-8", errors="replace") if "Error" in l][:5])
    finally: print("cleaned:", app.close())
if __name__ == "__main__": main()
