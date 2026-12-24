"""Holds the PC's one heavy-job lock for as long as OUR game runs: starts one game (mod), waits for run/stop_game, ends it.
    python "research/workers by role/minecraft video/game.py"      (in the background; stop: create the file run/stop_game)"""
import os, subprocess, sys, time
sys.path.insert(0, "engine")
import safe

D = "research/workers by role/minecraft video/run/"
MC = os.path.join(os.path.expanduser("~"), "mc-film")
MOD = os.path.join(MC, "mod")
stop = D + "stop_game"
if os.path.exists(stop): os.remove(stop)
with safe.heavy("minecraft video: one game filming", say=lambda t: print(t, flush=True)):
    env = dict(os.environ, JAVA_HOME=os.path.join(MC, "jdk", "jdk-25.0.5.1+2"))
    status = os.path.join(MOD, "run", "film", "status.txt")
    if os.path.exists(status): os.remove(status)
    log = open(D + "game.log", "w")
    p = subprocess.Popen(["cmd", "/c", os.path.join(MOD, "gradlew.bat"), "--no-daemon", "runClient"], cwd=MOD, env=env, stdout=log, stderr=log,
                         creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    print("game started, process", p.pid, flush=True)
    try:
        while p.poll() is None and not os.path.exists(stop): time.sleep(2)
    finally:
        if p.poll() is None: subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
        print("game ended", flush=True)
