# one film, ffmpeg with 6 threads at most (the caller holds the PC's lock): python film.py score.json out.mp4
import os, sys, subprocess
sys.path.insert(0, "research/kinds by skill/words on screen/tool")
import kinetic
_P = subprocess.Popen
class Few(_P):
    def __init__(s, cmd, *a, **k):
        if isinstance(cmd, list) and cmd and str(cmd[0]).endswith("ffmpeg"): cmd = cmd[:-1] + ["-threads", "6", cmd[-1]]
        super().__init__(cmd, *a, **k)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); F = kinetic.Film(os.path.abspath(sys.argv[1])); kinetic.subprocess.Popen = Few
    m = kinetic.make(F, os.path.abspath(sys.argv[2]), procs=3); print("\n".join("MEASURED: " + v for v in m) or "measured: every word is seen when it is heard")
