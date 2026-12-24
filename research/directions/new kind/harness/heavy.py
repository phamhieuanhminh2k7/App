# One heavy job at a time on this PC. Runs ONE command inside the PC's lock and says how long it waited and worked.
#   python heavy.py <your log file> "<what, a few words>" [--most <seconds>] -- <program> <arguments ...>
# Put everything that belongs together (stills AND the sheet; pictures AND the mp4) into one script and one call: the wait in the line can be long.
import os, sys, subprocess, time
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, *[".."] * 4)); a = sys.argv[1:]; k = a.index("--"); log, what, opt, cmd = os.path.abspath(a[0]), a[1], a[2:k], a[k + 1:]
most = float(opt[opt.index("--most") + 1]) if "--most" in opt else 1500; os.environ["NK_LOG"] = log; sys.path[:0] = [os.path.join(HERE, "hook"), os.path.join(APP, "engine")]
import importlib; importlib.reload(sys.modules["sitecustomize"]) if "sitecustomize" in sys.modules else importlib.import_module("sitecustomize")
import safe
env = {**os.environ, "NK_INSIDE": "1", "PYTHONPATH": os.path.join(HERE, "hook"), "PYTHONIOENCODING": "utf-8"}; t = time.time()
with safe.heavy(what):
    g = time.time(); print(f"[got the PC after {g - t:.0f} s of waiting]", flush=True); p = subprocess.Popen(cmd, env=env)
    try: code = p.wait(most)
    except BaseException as e: subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True); print("STOPPED:", "longer than --most" if isinstance(e, subprocess.TimeoutExpired) else repr(e)); code = 124
print(f"[worked {time.time() - g:.0f} s, exit {code}]"); sys.exit(code)
