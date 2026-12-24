# stills and the film, through the PC's one lock.  python draw.py look RUN out.png 1,2,3 | python draw.py make RUN out.mp4
import sys, os, json, subprocess, time
sys.path.insert(0, "engine"); sys.path.insert(0, "research/kinds by skill/words on screen/tool")
import safe, kinetic
_P = subprocess.Popen
class Few(_P):                                                                 # ffmpeg never takes more than 6 threads here
    def __init__(s, cmd, *a, **k):
        if isinstance(cmd, list) and cmd and str(cmd[0]).endswith("ffmpeg"): cmd = cmd[:-1] + ["-threads", "6"] + cmd[-1:]
        super().__init__(cmd, *a, **k)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); what, run, out = sys.argv[1:4]
    here = os.path.dirname(os.path.relpath(__file__)) or "."; score = f"{here}/runs/{run}/score.json"
    with safe.heavy(f"words B layers: {what} {run}"):
        t = time.time(); F = kinetic.Film(score)
        if what == "look":
            only = [int(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
            P = []
            for x in F.screens:
                if only and x.n not in only: continue
                P.append((F.picture(x.t1 - 1, .3, blur=False), f"{x.n}"))
            kinetic.sheet(P, 8, out, 200)
        else:
            subprocess.Popen = Few; print(kinetic.make(F, out, procs=4))
        print(f"{what} {time.time() - t:.0f} s -> {out}")
