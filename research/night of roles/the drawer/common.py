import json, os, re, sys
import drawer as D
H = D.H; sys.path.insert(0, os.path.join(D.APP, "tools")); from role_run import call, call_many
K = D.K
SCRIPTS = {
 "bees": "One spoonful of honey looks like nothing. But that spoonful took twelve bees their whole lives. Each bee makes one twelfth of a teaspoon, then she dies. Now picture a full jar. To fill it, the hive flies fifty-five thousand miles. That is twice around the Earth. They visit two million flowers. And not one of those bees will ever see the jar full. So if your work feels tiny today, remember: you might be one bee.",
 "loan": "You borrow one thousand dollars at twenty percent a year. After one year you owe twelve hundred. Not so bad. But next year, interest is charged on the twelve hundred, not on the thousand. So you owe fourteen forty. The interest now earns interest. Year after year, the pile climbs faster. After five years it is almost two thousand five hundred. After ten, over six thousand. You borrowed one. You owe six. Pay early, and the snowball never starts.",
 "forget": "You study something tonight and it feels solid. By tomorrow, a big part of it may be gone. Your brain is not broken. It clears out what you never use. But every time you pull a memory back, it returns stronger, and it fades more slowly. So do not just read it again. Close the book and try to remember. Then wait a day and try again. Then a week. Forgetting is how your memory learns what matters.",
}
def times(name):
    p = os.path.join(H, "plans", name + " times.json")
    if not os.path.exists(p): json.dump(K.estimate(SCRIPTS[name], 156), open(p, "w", encoding="utf-8"), indent=0)
    return json.load(open(p, encoding="utf-8"))
def numbered(name):
    W = times(name)["words"]; out, line = [], []
    for i, w in enumerate(W):
        line.append(f"{i}:{w['w']}")
        if re.search(r"[.!?:]$", w["w"]) or i == len(W) - 1: out.append(" ".join(line) + f"   [to {w['e']:.1f} s]"); line = []
    return "\n".join(out)
def ask(run, role, model, prompt, out, system=None, effort=None, timeout=900):
    """one counted call; the answer is kept, a second time nothing is asked"""
    if os.path.exists(out): return open(out, encoding="utf-8").read()
    r = call(os.path.relpath(run), role, model, prompt, os.path.relpath(out), system=system, effort=effort, timeout=timeout)
    if not r["ok"]: raise RuntimeError(f"{role}: {r['error']}")
    return r["text"]
def ledger(run):
    p = os.path.join(run, "ledger.jsonl")
    return [json.loads(l) for l in open(p, encoding="utf-8")] if os.path.exists(p) else []
