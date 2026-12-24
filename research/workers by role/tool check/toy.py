# toy: three haiku roles side by side, then a sonnet manager; then 12 at once
import sys, json, time
sys.path.insert(0, "tools")
from role_run import call_many, call, summary
D = "research/workers by role/tool check"; run = D + "/toy"
sheet = "Shared sheet: a 10 second clip, vertical 1080x1920. A red ball and a blue box on a white floor. Seconds 0 to 10.\n"
roles = {"places": "Your ONE file: where the box stands and the floor line. Answer only JSON.",
         "movement": "Your ONE file: where the ball is at each whole second 0..10, as a JSON list of [second, x, y]. It ends on top of the box, which stands at x=800, top y=1400. Answer only JSON.",
         "captions": "Your ONE file: two short captions with start and end seconds, as a JSON list. Answer only JSON."}
got = call_many([{"role": k, "model": "haiku", "prompt": sheet + v, "out": f"{run}/{k}.json"} for k, v in roles.items()], run=run)
for r in got: print(r["role"], r["ok"], r["error"], r["seconds"], r["dollars"])
ask = sheet + "These are three role files. Do they agree? Answer YES, or name the ONE role that must change and why, in one line.\n" + "".join(f"\n--- {r['role']}\n{r['text']}\n" for r in got)
r = call(run, "manager", "sonnet", ask, run + "/manager.txt"); print("manager", r["ok"], r["seconds"], r["dollars"], r["text"][:200])
print(summary(run, 10))
two = D + "/twelve"
t = time.time()
got = call_many([{"role": f"w{i:02}", "model": "haiku", "prompt": f"{sheet}Write 5 short lines about second {i} of the clip.", "out": f"{two}/w{i:02}.txt", "tries": 1} for i in range(12)], run=two, at_once=12)
print("12 at once: ok", sum(r["ok"] for r in got), "clock", round(time.time() - t, 2), [r["error"] for r in got if not r["ok"]])
print(summary(two).split("per role")[0])
# thinking on or off, on the movement role
for name, kw in (("think-off", {}), ("think-on", {"think": True})):
    for model in ("haiku", "sonnet"):
        call(D + "/fixed", f"{model}-{name}", model, sheet + roles["movement"], f"{D}/fixed/{model}-{name}.txt", **kw)
        x = json.loads(open(D + "/fixed/ledger.jsonl", encoding="utf-8").readlines()[-1]); print(x["role"], "in", x["in"], "out", x["out"], x["dollars"], x["seconds"], x["error"])
