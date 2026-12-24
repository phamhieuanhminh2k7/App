# python run.py first <a|b|c>  |  repair <a|b|c>  |  check <file>   (from the app's folder)
import sys, os, json, subprocess, shutil, re
sys.path.insert(0, "tools"); from role_run import call
sys.stdout.reconfigure(encoding="utf-8")
D = "research/workers by role/skill/trials/jobH5 v6"
rd = lambda n: open(f"{D}/{n}", encoding="utf-8").read()
def check(f, hills=False):
    r = subprocess.run(["node", f"{D}/check.js", f] + (["--hills"] if hills else []), capture_output=True, text=True, encoding="utf-8", timeout=200)
    lines = r.stdout.splitlines()
    if not lines: return 999, [r.stderr[-600:]]
    return int(lines[0].split()[0]), lines[1:]
EXT = {"a": "js", "b": "json", "c": "js"}
MODEL = {"a": "haiku", "b": "haiku", "c": "sonnet"}
def order(w):
    if w == "b": return rd("order.txt") + "\n" + rd("sheet_b.txt") + rd("task_b.txt")
    return rd("order.txt") + "\n" + rd("iface.txt") + "\nAnswer with only the JavaScript file."
def ask(w, role, prompt, out, model=None):
    r = call(f"{D}/{w}", role, model or MODEL[w], prompt, out, timeout=900)
    print(w, role, "ok" if r["ok"] else r["error"], round(r["dollars"], 4), round(r["seconds"]), "s")
    return r
if __name__ == "__main__":
    cmd, w = sys.argv[1], sys.argv[2]
    os.makedirs(f"{D}/{w}", exist_ok=True)
    if cmd == "first":
        out = f"{D}/{w}/v1.{EXT[w]}"; r = ask(w, "maker", order(w), out)
        if r["ok"]: n, l = check(out); print(n, "faults"); print("\n".join(l[:40]))
    elif cmd == "repair":
        src, out = sys.argv[3], sys.argv[4]
        n, l = check(f"{D}/{w}/{src}")
        p = order(w) + f"\n\nYOUR FILE:\n{rd(w + '/' + src)}\n\nCODE FOUND THESE FAULTS:\n" + "\n".join(l[:40]) + "\n\nChange only what these need. A fault that is not true: leave it and say so. Answer with the whole file."
        r = ask(w, "repair", p, f"{D}/{w}/{out}")
        if r["ok"]: n2, l2 = check(f"{D}/{w}/{out}"); print(n, "->", n2, "faults"); print("\n".join(l2[:30]))
    elif cmd == "check":
        n, l = check(w, "--hills" in sys.argv); print(n, "faults"); print("\n".join(l[:60]))
