# Draws objects:  python make.py [name ...] [--angle front|turned] [--size 1024]     -> out/<name>--<angle>.png and out/<name>--<angle>.json
# One object at a time under the PC's one lock for heavy work; the lock is given back between objects.
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [HERE, os.path.join(APP, "engine")]
import safe, programs, clay, things

def main(argv):
    size = 1024; only = None
    if "--size" in argv: i = argv.index("--size"); size = int(argv[i + 1]); del argv[i:i + 2]
    if "--angle" in argv: i = argv.index("--angle"); only = argv[i + 1]; del argv[i:i + 2]
    missing = "--missing" in argv
    names = [a for a in argv if a != "--missing"] or list(things.THINGS)
    for n in names:
        for k, (angle, yaw, pitch) in enumerate(things.ANGLES):
            if only and angle != only: continue
            if missing and os.path.isfile(os.path.join(HERE, "out", f"{n}--{angle}.json")): continue
            p = things.PITCH.get(n, (pitch, pitch))[k]
            job, info = clay.build(things.THINGS[n](), yaw, p, size)
            job["out"] = os.path.join(HERE, "out", f"{n}--{angle}.png"); jf = os.path.join(HERE, "jobs", f"{n}--{angle}.json")
            with open(jf, "w", encoding="utf-8") as h: json.dump(job, h)
            with safe.heavy("drawing a grey object"):
                t = time.time(); r = programs.run(["node", os.path.join(HERE, "render.mjs"), jf], 300, "drawing " + n)
            if r.returncode: print(n, "FAILED", r.stderr[-1500:]); return 1
            d = json.loads(r.stdout.strip().splitlines()[-1]); info.update(angle=angle, yaw=yaw, pitch=p, seconds=round(time.time() - t, 1), draw_seconds=d["seconds"], graphics=d["card"])
            with open(job["out"][:-4] + ".json", "w", encoding="utf-8") as h: json.dump(info, h)
            print(n, angle, info["W"], info["H"], "seconds", info["seconds"], "drawing", d["seconds"], d["card"], flush=True)
    return 0
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
