# one film, upright 1080x1920, through the PC's one lock for heavy work: python render.py v1 "video v1.mp4"
import os, sys, time, subprocess
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "../../..")
sys.path.insert(0, os.path.join(R, "research/kinds by skill/words on screen/tool")); sys.path.insert(0, os.path.join(R, "engine"))
import kinetic
def main():
    from safe import heavy
    real = subprocess.Popen
    class Few(real):                                                           # never the CPU at full load: ffmpeg with 6 threads at most
        def __init__(s, cmd, *a, **k):
            if isinstance(cmd, list) and cmd and cmd[0] == "ffmpeg": cmd = cmd[:-1] + ["-threads", "6", cmd[-1]]
            super().__init__(cmd, *a, **k)
    kinetic.subprocess.Popen = Few
    t = time.time()
    with heavy("words C film " + sys.argv[2]):
        waited = time.time() - t; t = time.time()
        F = kinetic.Film(os.path.abspath(os.path.join(H, sys.argv[1], "score.json")))
        m = kinetic.make(F, os.path.join(H, sys.argv[2]), procs=3)
    kinetic.subprocess.Popen = real
    print(f"waited {waited:.0f} s, rendered in {time.time() - t:.0f} s"); print("\n".join(m) or "measured: every word is seen when it is heard")
if __name__ == "__main__": main()
