# Try-outs: a finding the style marks "unsure" becomes two versions of one short stretch (or a variant in the next video), and one
# plain question in the owner's waiting list (formats/<fmt>/queue.json). His answer (formats.answer) makes it sure or removes it,
# and is kept in learned.json with its source.
#   python tools/format_tryout.py list <fmt>                                   the unsure findings and the try-outs so far
#   python tools/format_tryout.py stretch <fmt> <project folder> <from> <to> --finding "..." --a "with it" --b "without it" --calls-b '<json calls>' [--question "..."]
#        renders the stretch as it is (version A) and again after the calls of version B on a COPY of the project (version B): no model, two short renders
#   python tools/format_tryout.py next <fmt> --finding "..." --variant "..."  the next video of the workflow carries the variant; the item is asked when it is made
import os, sys, re, json, time, shutil, argparse, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, os.path.join(APP, "engine"))
import formats
from format_pair import heavy
def unsure(fmt):
    """the findings still to settle: the reader's unsure ones, the style's unsure lines, the take-apart's open questions"""
    out = []
    S = formats.read(fmt, "reader/style.json") or {}
    for f in S.get("findings", []):
        s = str(f.get("sure", "")).lower()
        if not (s.startswith("sure") or f.get("sure") is True): out.append({"from": "reader", "finding": f.get("finding") or f.get("what") or f.get("text") or f.get("rule"), "try": f.get("try") or f.get("test"), "state": s})
    for l in (formats.read(fmt, "style.md") or "").splitlines():
        if "unsure" in l.lower() and l.strip().startswith("-"): out.append({"from": "style.md", "finding": l.strip("- ").strip(), "state": "unsure"})
    for q in (formats.read(fmt, "jobs.json") or {}).get("open_questions", []): out.append({"from": "take-apart", "finding": q, "state": "open"})
    return out
def render_part(project_dir, a, b, out):
    def go():
        subprocess.run([sys.executable, os.path.join(APP, "engine", "render.py"), os.path.join(project_dir, "project.json"), "--from", str(a), "--to", str(b), "--out", out], capture_output=True, text=True)
        if not os.path.exists(out): raise RuntimeError("the stretch could not be made")
        return out
    return heavy(go)
def stretch(fmt, project_dir, a, b, finding, va, vb, calls_b, question=None, apply=None):
    """two versions of one stretch: A = the project as it is, B = a copy with calls_b applied (apply: a function(copy_dir, calls) that
    sends the calls; by default the calls must be a JSON patch the project accepts through the app). Returns the try-out"""
    tid = f"t{len(formats.tryouts(fmt)) + 1}"; d = formats.home(fmt, "tryouts", tid); os.makedirs(d, exist_ok=True)
    A = render_part(project_dir, a, b, os.path.join(d, "A.mp4"))
    cp = os.path.join(d, "project_b"); shutil.rmtree(cp, ignore_errors=True); shutil.copytree(project_dir, cp, ignore=shutil.ignore_patterns("*.mp4", "look.jpg", "cache"))
    (apply or patch_project)(cp, calls_b); B = render_part(cp, a, b, os.path.join(d, "B.mp4"))
    t = formats.tryout(fmt, finding, {"A": va, "B": vb}, [{"label": "A", "path": A}, {"label": "B", "path": B}], [round((b - a) / 2, 1)], source=f"style (unsure), stretch {a}-{b} s of {os.path.basename(project_dir)}",
                       question=question or f"Which do you like better here? A: {va}. B: {vb}.")
    T = formats.read(fmt, "tryouts.json"); x = next(y for y in T["tryouts"] if y["id"] == t["id"]); x["folder"] = d.replace("\\", "/"); x["cost"] = {"models": 0.0, "renders": 2}; formats.write(fmt, "tryouts.json", T); return x
def patch_project(cp, calls):
    """the simplest changes code can make to a copied project.json without the app: {"remove_parts": [ids]} and {"set": {item id: {field: value}}}"""
    f = os.path.join(cp, "project.json"); p = json.load(open(f, encoding="utf-8"))
    for t in p["tracks"]:
        for i in t["items"]:
            if "parts" in i: i["parts"] = [x for x in i["parts"] if x.get("id") not in calls.get("remove_parts", [])]
            i.update(calls.get("set", {}).get(i["id"], {}))
    json.dump(p, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def nxt(fmt, finding, variant, jobs=("beats",)):
    """the variant rides in the next video of the workflow: kept as a try-out waiting for its video; the run asks the question"""
    T = formats.read(fmt, "tryouts.json", {"tryouts": []}); t = {"id": f"t{len(T['tryouts']) + 1}", "finding": finding, "from": "style (unsure)", "variant": {"A": variant, "B": "as before"}, "jobs": list(jobs), "videos": [], "queue_id": None, "state": "next video", "made": formats.now()}
    T["tryouts"].append(t); formats.write(fmt, "tryouts.json", T); return t
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(); ap.add_argument("what"); ap.add_argument("fmt"); ap.add_argument("args", nargs="*"); ap.add_argument("--finding", default=""); ap.add_argument("--a", default="as it is"); ap.add_argument("--b", default="changed")
    ap.add_argument("--calls-b", default="{}"); ap.add_argument("--question"); ap.add_argument("--variant", default=""); g = ap.parse_args()
    if g.what == "list": [print(json.dumps(x, ensure_ascii=False)) for x in unsure(g.fmt)]; [print("TRYOUT", json.dumps(x, ensure_ascii=False)) for x in formats.tryouts(g.fmt)]
    elif g.what == "stretch": print(json.dumps(stretch(g.fmt, g.args[0], float(g.args[1]), float(g.args[2]), g.finding, g.a, g.b, json.loads(g.calls_b), g.question), ensure_ascii=False, indent=1))
    elif g.what == "next": print(json.dumps(nxt(g.fmt, g.finding, g.variant), ensure_ascii=False))
