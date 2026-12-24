"""Prepares the test material and runs the built workflow in ONE turn at the PC's lock: this program holds the real lock, the test copy inside gets a lock file of its own, so that still only one heavy program works at a time.
  python slow.py one_turn.py"""
import glob, json, os, subprocess, sys, time
W = "C:/Users/Quan/raw-work/from a reference"; T = os.path.dirname(os.path.abspath(__file__)); S = W + "/given/shifter/"; t = time.time(); E = {**os.environ, "HEAVY_LOCK": W + "/state/own.lock", "PYTHONIOENCODING": "utf-8"}
if not os.path.isfile(S + "SEEN/reading/sheet 1.jpg"): subprocess.run([sys.executable, T + "/prep_shifter.py"], check=True, env=E)
print(f"prepared in {time.time() - t:.0f} s", flush=True); json.dump({"title": "Just getting outside", "port": 8871, "files": {"raw": [S + "talk.mp4"], "clips": [f.replace("\\", "/") for f in sorted(glob.glob(S + "clips/*.mp4"))]}, "seen": {"raw": ["seen", S + "SEEN"]}}, open(W + "/given/shifter.json", "w"), indent=1)
sys.exit(subprocess.run([sys.executable, T + "/run_built.py", "go_on" if "go_on" in sys.argv else "real", W + "/own/shifter.json", W + "/given/shifter.json"], env=E).returncode)
