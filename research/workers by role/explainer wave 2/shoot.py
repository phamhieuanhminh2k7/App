# the stills go through the app's lock for heavy work, one hidden browser:  python shoot.py jobs.json
import sys, os
sys.path.insert(0, "engine"); import safe, programs
H = os.path.relpath(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
def shoot(jobs_file):
    with safe.heavy("stills: explainer wave 2", say=lambda s: s and print(s, flush=True)):
        p = programs.run(["node", f"{H}/stills.mjs", jobs_file], 900, "the stills", merged=True)
    print(p.stdout[-3000:])
if __name__ == "__main__": shoot(sys.argv[1])
