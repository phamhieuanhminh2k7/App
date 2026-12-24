# One program of this kind at a time and never the whole PC: 7 of 12 lanes, low priority, in the app's own line for heavy work (engine/safe.py). Taken over from "day in pieces/tool/slow.py".
#   python slow.py [--free] program.py ...        --free: does not ask for the lock (a test copy of the app: its own steps ask)
import os, sys, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "day in pieces", "tool")); import slow as S
if __name__ == "__main__":
    a = sys.argv[1:]; free = a[:1] == ["--free"]; a = a[1:] if free else a; S.quiet(); run = lambda: subprocess.run([sys.executable, *a] if a[0].endswith(".py") else a).returncode
    if free: sys.exit(run())
    sys.path.insert(0, os.path.join(S.APP, "engine")); import safe
    with safe.heavy("just watch: " + os.path.basename(a[0]), say=lambda t: t and print(t, flush=True)): sys.exit(run())
