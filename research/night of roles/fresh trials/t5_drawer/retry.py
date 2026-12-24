# way d: code runs the pieces, hands the named faults back ONCE.  python retry.py RUN [model]  ->  runs/d_RUN/
import os, sys, json, shutil, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
import specs, form, draw, piececheck as check
def fault_lines(spec, faults):
    seen, out = set(), []
    for x in faults:
        k = (x["kind"], x["inputs"])
        if k in seen: continue
        seen.add(k); out.append(f"- [inputs {x['inputs']}] {x['kind']} {x['where']}: {x['what']}")
    return "\n".join(out)
def prompt_for(way, spec, code, faults):
    b = spec["B"]
    return (form.order(way, [spec]) + f"\n\nYOUR CODE BEFORE:\n{code}\n\nCode ran it on every frame, with the example inputs (A, slot 960 x 1100, ground {check.PAL['A']['ground']}) and with inputs you had not seen "
            f"(B: {json.dumps(b)}; slot 900 x 900, ground {check.PAL['B']['ground']}). It found:\n{fault_lines(spec, faults)}\nMend these, keep the rest. Answer with the whole corrected piece in the same form.")
def retry(src, dst, way, model="sonnet"):
    F = json.load(open(f"{src}/faults.json", encoding="utf-8")); os.makedirs(f"{dst}/pieces", exist_ok=True); os.makedirs(f"{dst}/prompts", exist_ok=True)
    def one(i):
        old = open(f"{src}/pieces/{i}.js", encoding="utf-8").read()
        if not F[i]: shutil.copy(f"{src}/pieces/{i}.js", f"{dst}/pieces/{i}.js"); return
        p = prompt_for(way, specs.ALL[i], old, F[i]); open(f"{dst}/prompts/{i}.txt", "w", encoding="utf-8").write(p)
        got = draw.split(draw.one_call(dst, "retry " + i, model, p, i))
        new = got.get(i)
        if not new:                                    # answered without the === line
            t = open(f"{dst}/answers/{i}.txt", encoding="utf-8").read(); new = "\n".join(l for l in t.splitlines() if not l.strip().startswith(("```", "===")))
        open(f"{dst}/pieces/{i}.js", "w", encoding="utf-8", newline="\n").write(new)
    with ThreadPoolExecutor(5) as pool: list(pool.map(one, list(F)))
    G = check.check(dst, list(F))
    for i in F:                                        # a worse second try is not taken
        if F[i] and len({x["kind"] for x in G[i]}) > len({x["kind"] for x in F[i]}): shutil.copy(f"{src}/pieces/{i}.js", f"{dst}/pieces/{i}.js")
    G = check.check(dst, list(F))
    return G
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); run = sys.argv[1]; way = run[0]
    G = retry(f"{HERE}/runs/{run}", f"{HERE}/runs/d_{run}", way, sys.argv[2] if len(sys.argv) > 2 else "sonnet")
    print(json.dumps(check.short(G))); print(f"passed code: {sum(not v for v in G.values())} of {len(G)}")
