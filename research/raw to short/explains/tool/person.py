# The two person steps of the workflow, alone, for another person (costs credits): sheets and numbers of tool/earlier.py -> rules, stage, look.   python person.py <folder of earlier.py>
import os, sys, glob, json, tempfile; from concurrent.futures import ThreadPoolExecutor
os.environ.setdefault("APP_NOTE", os.path.join(tempfile.gettempdir(), "explains_person", "app.json")); os.makedirs(os.path.dirname(os.environ["APP_NOTE"]), exist_ok=True)
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", "app run"), os.path.join(H, "..", "..", "pack")]
from make_flow import SIGNS, PERSON
from ask import talk
if __name__ == "__main__":
    d = sys.argv[1]; S = sorted(glob.glob(os.path.join(d, "*.jpg"))); n = open(os.path.join(d, "numbers.txt"), encoding="utf-8").read()
    with ThreadPoolExecutor(3) as X: A = list(X.map(lambda f: talk("sonnet", "low", SIGNS, "Your sheet: " + os.path.basename(f), [f]), S))
    signs = "\n\n".join(f"## {os.path.basename(f)}\n{a[0]}" for f, a in zip(S, A)); a = talk("sonnet", "high", PERSON, "NUMBERS\n" + n + "\n\nWHAT THE HELPERS SAW\n" + signs)
    open(os.path.join(d, "signs.txt"), "w", encoding="utf-8").write(signs); open(os.path.join(d, "person.txt"), "w", encoding="utf-8").write(a[0]); print(a[0]); print(round((sum(x[1] for x in A) + a[1]) * 1000), "credits")
