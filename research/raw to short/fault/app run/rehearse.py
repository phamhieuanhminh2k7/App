# The free rehearsal in ONE turn at the PC's lock: started by slow.py, which holds the lock; the copy of the app gets a lock file of its own, so its steps do not wait for the turn they are already in.
import os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); W = "C:/Users/Quan/raw-work/fault/app"; os.makedirs(W, exist_ok=True)
sys.exit(subprocess.run([sys.executable, os.path.join(H, "run_in_app.py"), "rehearse"], env={**os.environ, "HEAVY_LOCK": os.path.join(W, "rehearsal.lock"), "PYTHONIOENCODING": "utf-8"}).returncode)
