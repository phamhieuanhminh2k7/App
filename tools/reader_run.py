# Runs the crew flow read_video without the app window (the same engine/crew.py Run, with a small stand-in for the app):
# for tests and for reading a channel from the command line. The app itself runs it with the tool `crew` (flow "read_video").
# usage: python tools/reader_run.py <folder of videos | video[|video...]> --title <channel> [--work <folder>]
import os, sys, json, time, argparse, threading
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, os.path.join(APP, "engine"))
sys.stdout.reconfigure(encoding="utf-8")
import crew, chat
class Info:
    def now(self): return None
class App:
    show, address, key, info = None, "", "", Info()
    def name(self): return ""
    def tell(self, o): pass
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("what"); ap.add_argument("--title", required=True); ap.add_argument("--work", default=""); ap.add_argument("--titles", default="", help="a JSON file {file name: title}"); g = ap.parse_args()
    given = {"title": g.title, **({"folder": g.what} if os.path.isdir(g.what) else {"recording": g.what}), **({"work": g.work} if g.work else {}), **({"titles": json.load(open(g.titles, encoding="utf-8"))} if g.titles else {})}
    flow = next(f for f in crew.flows() if f["id"] == "read_video"); r = crew.Run(App(), flow, given, chat.program); t0 = time.time(); seen = {}
    th = threading.Thread(target=r.go, daemon=True); th.start()
    while th.is_alive():
        time.sleep(3)
        for j in r.jobs:
            k = (j["id"], j["state"], j["round"])
            if k not in seen and j["state"] in ("run", "done", "failed"): seen[k] = 1; print(f"{time.time() - t0:5.0f} s  {j['title']}: {j['state']}" + (f" (round {j['round']})" if j["round"] > 1 else "") + (f"  ${j['worth']:.4f}" if j["state"] != "run" else ""), flush=True)
    o = r.out(); print(f"\n{o['state']} in {time.time() - t0:.0f} s, ${o['worth']:.3f}"); by = {}
    for j in o["jobs"]: x = by.setdefault(j["step"], [0, 0.0]); x[0] += 1; x[1] += j["worth"]
    print("by step:", {k: f"{n} jobs ${w:.3f}" for k, (n, w) in by.items()})
    save = next((j for j in o["jobs"] if j["step"] == "save"), None); print(save["report"] if save else o["report"])
    json.dump({"given": given, "run": o, "seconds": round(time.time() - t0)}, open(os.path.join(APP, "cache", "reader", f"run_{r.id}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if __name__ == "__main__": main()
