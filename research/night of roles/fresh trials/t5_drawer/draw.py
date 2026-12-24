# the ways of ordering a piece.  python draw.py WAY [rep] [model]   way a | b | c  ->  runs/<way><rep>/  (one call a kind, 3 pieces a call)
import os, sys, json, re, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path[:0] = [os.path.join(APP, "tools"), HERE]
import role_run, specs, form
def split(text):
    t = text.strip()
    parts = re.split(r"^\s*(?://\s*)?===\s*\"?([a-z]+)\"?.*$", t, flags=re.M)
    out = {}
    for name, body in zip(parts[1::2], parts[2::2]):
        out[name] = "\n".join(l for l in body.splitlines() if not l.strip().startswith("```")).strip() + "\n"
    return out
def one_call(run, role, model, prompt, name):
    out = f"{run}/answers/{name}.txt"
    if os.path.exists(out): return open(out, encoding="utf-8").read()
    r = role_run.call(run, role, model, prompt, out, timeout=900)
    print(f"  {role}: {'ok' if r['ok'] else 'FAILED ' + r['error']}  ${r['dollars']:.4f}  {r['seconds']} s", flush=True)
    return r["text"]
def draw(run, way, model, order=None):
    os.makedirs(f"{run}/pieces", exist_ok=True); os.makedirs(f"{run}/prompts", exist_ok=True)
    def kind(k):
        pieces = specs.of(k); prompt = (order or (lambda w, p: form.order(w, p)))(way, pieces)
        open(f"{run}/prompts/{k}.txt", "w", encoding="utf-8").write(prompt)
        got = split(one_call(run, f"draw {k}", model, prompt, k))
        for p in pieces: open(f"{run}/pieces/{p['id']}.js", "w", encoding="utf-8", newline="\n").write(got.get(p["id"], ""))
        return [p["id"] for p in pieces if p["id"] not in got]
    t = time.time()
    with ThreadPoolExecutor(4) as pool: missing = sum(pool.map(kind, specs.KINDS), [])
    print("missing:", missing or "none", f"{time.time() - t:.0f} s")
if __name__ == "__main__":
    way = sys.argv[1]; rep = sys.argv[2] if len(sys.argv) > 2 else "1"; model = sys.argv[3] if len(sys.argv) > 3 else "sonnet"
    name = way + rep if model == "sonnet" else f"{way}{rep}_{model}"
    draw(f"{HERE}/runs/{name}", way, model)
