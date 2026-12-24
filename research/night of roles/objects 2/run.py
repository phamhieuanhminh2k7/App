# The one way Blender is started here: under the PC's lock for heavy work, 6 threads, its own settings folder outside Windows' profile.
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(APP, "engine"))
import safe, programs
TOOLS = os.environ.get("BLENDER_TOOLS") or os.path.join(os.path.expanduser("~"), "raw-work", "tools")
EXE = os.path.join(TOOLS, "blender", "blender-4.5.18-windows-x64", "blender.exe")
FIGURES, MODELS = os.path.join(TOOLS, "figures"), os.path.join(TOOLS, "models")
def blender(script, args, seconds=600, what="drawing grey objects"):
    env = {"BLENDER_USER_RESOURCES": os.path.join(TOOLS, "blender-user")}
    with safe.heavy(what):
        t = time.time()
        r = programs.run([EXE, "-b", "--factory-startup", "-t", "6", "--python-exit-code", "1", "-P", os.path.join(HERE, script), "--", *args], seconds, what, env=env, merged=True)
        r.seconds = time.time() - t
    return r
if __name__ == "__main__":
    r = blender(sys.argv[1], sys.argv[2:])
    print("\n".join(l for l in r.stdout.splitlines() if any(k in l for k in ("FIGURE", "Error", "error", "Traceback", "File ", "DONE", "Exception")))[-4000:]); print("exit", r.returncode, "seconds", round(r.seconds, 1))
