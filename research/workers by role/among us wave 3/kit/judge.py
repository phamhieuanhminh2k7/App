# the last judge: ONE Opus call on text only. python .../judge.py 3   (from the app's folder)
import sys, json
sys.path[:0] = ["tools"]
from role_run import call
W3 = "research/workers by role/among us wave 3"; n = sys.argv[1]; d = f"{W3}/runs/{n}/v2"
rd = lambda p: json.load(open(p, encoding="utf-8"))
D = rd(d + "/data.json"); s = D["story"]
table = [(t["t0"], f"{t['who']} works in {t['room']} until {t['t1']}") for t in s["tasks"]] + [
    (s["lights"]["off"], "lights go out (nobody is shown touching anything)"), (s["lights"]["on"], "lights come back"),
    (s["kill1"]["t"], f"{D['impostor']} kills {s['kill1']['victim']} in {s['kill1']['room']}"), (s["found"]["t"], f"{s['found']['by']} finds the body"),
    (s["meeting"]["t"], "meeting: vote table")] + [(v["t"], f"{v['who']} votes {v['for']}") for v in s["votes"]] + [
    (s["eject"]["t"], f"{s['eject']['who']} thrown out; card: '{s['eject']['who']} was not the impostor.'"),
    (s["kill2"]["t"], f"{D['impostor']} kills {s['kill2']['victim']} in {s['kill2']['room']}"), (s["end"]["t"], f"end card: 'IMPOSTOR WINS', '{D['impostor']} was the impostor.'")]
prompt = ("A 60 s silent vertical animation in the style of Among Us. Aboard: " + ", ".join(c["name"] for c in D["cast"]) + f". The viewer is told {D['impostor']} is the impostor. You get text only, no pictures.\n"
    "STORY (second: what happens):\n" + "\n".join(f"{t:5.1f}  {x}" for t, x in sorted(table)) +
    "\n\nCAPTIONS (from-to: line):\n" + "\n".join(f"{w['t0']}-{w['t1']}: {w['text']}" for w in D["words"]) +
    "\n\nWHO SAW WHAT (worked out by code from the walking; only the captions reach the viewer, this sheet does not):\n" + open(d + "/sheet.txt", encoding="utf-8").read() +
    "\n\nList the breaks of logic you still find, worst first, one line each. Then two scores out of 10: LOGIC (does every event, vote and claim hold, and does a viewer see why) and STYLE (as far as text shows it: captions, pace, shape of the story). "
    "Judge as hard as an Among Us viewer would. At most 250 words.")
open(f"{W3}/runs/{n}/judge_prompt.txt", "w", encoding="utf-8").write(prompt)
r = call(f"{W3}/runs/{n}/judge", "judge", "opus", prompt, None, system="You are a hard, fair judge of story logic. Plain words.", timeout=600)
open(f"{W3}/OPUS.md", "w", encoding="utf-8").write(r["text"] + f"\n\n(Opus, text only: ${r['dollars']:.4f}, {r['seconds']} s)\n")
print(r["text"]); print(r["ok"], r["dollars"], r["seconds"], r.get("error"))
