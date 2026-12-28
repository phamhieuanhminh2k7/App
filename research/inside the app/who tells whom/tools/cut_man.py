# The man of the free clip without his background: engine/bench_cutout.py, called in pieces.  cut_man.py quick|fine <clip> <folder> <from> <to> <step> [venv]
import os, subprocess, sys
how, clip, to, a, b, step = sys.argv[1:7]; APP = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 4)); N = range(int(a), int(b), int(step)); os.makedirs(to, exist_ok=True)
N = [n for n in N if not os.path.isfile(os.path.join(to, f"f{n + 1:05d}.png"))]
py = os.path.expanduser(r"~\raw-work\tools-env\venv\Scripts\python.exe") if "venv" in sys.argv else sys.executable
for k in range(0, len(N), 200):
    r = subprocess.run([py, os.path.join(APP, "engine", "bench_cutout.py"), how, os.path.abspath(clip), os.path.abspath(to), "3000", str(os.getpid()), *map(str, N[k:k + 200])], capture_output=True, text=True); print(r.returncode, r.stdout[-200:], r.stderr[-600:], flush=True)
