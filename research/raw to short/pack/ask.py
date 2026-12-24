# The reading tried outside the app: eyes on the sheets, then the reader. Costs credits. What it used is kept in OUT/<model>.cost.json.
#   python ask.py eyes SEEN [haiku]            |   python ask.py read SEEN haiku|sonnet [low|medium|high]
import os, sys, json, tempfile, time, glob; from concurrent.futures import ThreadPoolExecutor
os.environ.setdefault("APP_NOTE", os.path.join(tempfile.gettempdir(), "pack_ask", "app.json")); os.makedirs(os.path.dirname(os.environ["APP_NOTE"]), exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import reading as R; from core import *
sys.path.insert(0, os.path.join(APP, "engine")); import crew, chat
def talk(model, effort, prompt, text, pics=(), fix=None):
    """-> (answer, dollars, seconds). fix(answer) -> what is wrong: told once"""
    w = crew.Worker("pack test", {"model": model, "effort": effort, "tools": [], "turns": 6, "prompt": prompt}, ("", ""), chat.program(), lambda o: None); t = time.time()
    try:
        a = w.ask(text, [open(p, "rb").read() for p in pics]); bad = fix(a) if fix else []
        if bad: a2 = w.ask("Code looked at your answer. Give these lines again, corrected, only these:\n" + "\n".join("- " + x for x in bad[:30])); a = a + "\n" + a2
        return a, w.worth, time.time() - t, bad
    finally: w.close()
def eyes(seen, model="haiku"):
    d = os.path.join(seen, "reading"); S = sorted(glob.glob(os.path.join(glob.escape(d), "sheet *.jpg")), key=lambda f: int(re.findall(r"\d+", f)[-1]))
    with ThreadPoolExecutor(4) as X: A = list(X.map(lambda f: talk(model, "low", R.text_of(os.path.join(R.PACK, "eyes.md")), "Your sheet.", [f]), S))
    R.write(os.path.join(d, "eyes.txt"), "\n".join(a[0] for a in A)); R.script(seen, "\n".join(a[0] for a in A)); return {"sheets": len(S), "credits": round(sum(a[1] for a in A) * 1000, 2), "seconds": round(max(a[2] for a in A))}
def read(seen, model="haiku", effort="medium"):
    d = os.path.join(seen, "reading"); t = R.text_of(os.path.join(d, "script.txt")); a, c, s, bad = talk(model, effort, R.text_of(os.path.join(R.PACK, "reader.md")), t, fix=lambda a: R.take(seen, a)[1]); n = f"{model} {effort}"
    R.write(os.path.join(d, n + ".answer.txt"), a); r, w = R.take(seen, last(a), model); save(os.path.join(d, n + ".json"), r); R.write(os.path.join(d, n + ".txt"), R.told(r)); q = {"by": n, "credits": round(c * 1000, 2), "seconds": round(s), "pieces": len(r["pieces"]), "wrong first": len(bad), "wrong left": len(w), **{m: sum(p["mark"] == m for p in r["pieces"]) for m in R.MARKS}}; save(os.path.join(d, n + ".cost.json"), q); return q
def last(a):
    """a corrected line stands after the first one: it counts"""
    L, out = {}, []
    for l in a.splitlines():
        m = re.match(r"\W*(\d+)\W*\|", l)
        if m: L[int(m[1])] = l
        else: out.append(l)
    return "\n".join([L[k] for k in sorted(L)] + out)
if __name__ == "__main__": a = sys.argv[1:]; print(a[1].split("/")[-1], {"eyes": eyes, "read": read}[a[0]](*a[1:]), flush=True)
