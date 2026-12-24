# Runs ONE program so that the PC stays usable: it (and all it starts) may use only 7 of the 12 lanes of the processor (58%), at low priority, and waits its turn
# at the app's lock for heavy work (engine/safe.py), so that never two heavy programs run side by side.
#   python slow.py [--free] program.py ...        --free: does not take the lock (for a test copy of the app, whose own steps take it)
import ctypes, os, subprocess, sys
APP = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 4)); LANES = 7
def quiet():
    k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p; me = ctypes.c_void_p(k.GetCurrentProcess())
    if not k.SetProcessAffinityMask(me, ctypes.c_size_t((1 << LANES) - 1)) or not k.SetPriorityClass(me, 0x4000): raise SystemExit("WRONG: the PC did not take the limit; nothing was started")
    os.environ.update(OMP_NUM_THREADS="6", MKL_NUM_THREADS="6", OPENBLAS_NUM_THREADS="6", PYTHONIOENCODING="utf-8")
if __name__ == "__main__":
    a = sys.argv[1:]; free = a[:1] == ["--free"]; a = a[1:] if free else a; quiet(); run = lambda: subprocess.run([sys.executable, *a] if a[0].endswith(".py") else a).returncode
    if free: sys.exit(run())
    sys.path.insert(0, os.path.join(APP, "engine")); import safe
    with safe.heavy("day in pieces: " + os.path.basename(a[0]), say=lambda t: t and print(t, flush=True)): sys.exit(run())
