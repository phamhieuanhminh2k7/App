# follows both videos at once; ends as soon as one of them waits, failed or is finished
import sys, time, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import go
V = ["projects/he_survives_any_fall", "projects/this_guy_eats_16_kilos_of_steak"]; skip = sys.argv[2:]; t0, was, told = time.time(), {}, set()
while time.time() - t0 < float(sys.argv[1]) * 60:
    for v in V:
        if v[9:12] in skip: continue
        go.V = v
        try: r = go.run_of()
        except (Exception, SystemExit): continue                                  # the app was busy for a moment: asked again
        if r['state'] == 'working' or any(x['state'] == 'working' for x in r['steps'].values()): told = {x for x in told if x[0] != v}
        now = ", ".join(k for k, s in r["steps"].items() if s["state"] == "working")
        if now != was.get(v): print(time.strftime("%H:%M:%S"), v[9:12], round(r["credits"]), "|", now, flush=True); was[v] = now
        w = [i for i, q in r["resources"].items() if q["state"] in ("approval", "give")]; bad = [f"{k}: {s['error']}" for k, s in r["steps"].items() if s["state"] == "failed"]; ask = [(q["id"], q["text"], q.get("choices")) for q in r["questions"] if q["state"] == "open"]
        if (v, now, str(w), r["state"]) not in told and (r["state"] == "finished" or not now and (w or bad or ask or r["hold"] or r.get("wrong"))): print("STOPS", v, r["state"], w, bad, ask, r["hold"], r.get("wrong"), flush=True); told.add((v, now, str(w), r["state"]))
    time.sleep(3)
print("still", was)
