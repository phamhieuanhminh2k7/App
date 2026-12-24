# Draws the whole second set: out/<name>--<view>.png.   python set.py [name ...]
import os, sys, ask
HERE = os.path.dirname(os.path.abspath(__file__))
VIEWS = ("front", "turned")
def settings(n): return {"name-badge": {"name": "Sam Lee", "role": "Founder"}}.get(n, {}) if False else {}
def main(argv):
    jobs = [ask.job(n, {"view": v}, os.path.join(HERE, "out", f"{n}--{v}.png")) for n in (argv or ask.THINGS) for v in VIEWS]
    ask.draw(jobs)
if __name__ == "__main__": main(sys.argv[1:])
