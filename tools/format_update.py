# Updating a format after the owner's note: the note becomes "this video only" or "from now on"; "from now on" changes only the jobs it
# touches, those are tested again on the examples, and the workflow gets a new version (undo: formats.undo).
#   python tools/format_update.py note <fmt> "<the owner's words>" --source "<which video>"      -> sorts it (Haiku), records it, says the cost
#   python tools/format_update.py param <fmt> <rule id> '<json patch of workflow.json>'           -> a small change: a value code reads; re-checks by code
#   python tools/format_update.py undo <fmt>
import os, sys, json, argparse
from format_lib import formats, ask, json_in, spent
SORT = """You sort one note of the owner about a kind of video into the jobs that make it. The jobs and what each owns:
{jobs}
How each job is done now: {who}
Answer with JSON only: {{"scope": "this video" | "from now on", "jobs": [job ids it touches], "size": "small" | "big",
 "how": "param" (a value code reads: a size, a place, a colour, a length) | "rule" (a sentence a model job follows) | "new" (something the examples never had: the flagship must show it first),
 "patch": {{...}} (only for param: the change to workflow.json, e.g. {{"caption_style": {{"y": 330, "size": 110}}}}), "rule": "the note as one rule, in the owner's sense", "sure": "sure" | "unsure", "why": "one line"}}
"from now on" only when the owner says so or says it for all such videos ("always", "every", "from now on", "in all of these"); otherwise "this video".
small = a param or a rule for one job; big = a new element, or three or more jobs."""
def note(fmt, text, source):
    wf = formats.read(fmt, "workflow.json"); jobs = "\n".join(f"- {j['id']}: {j['owns']}" for j in wf["jobs"]); who = "; ".join(f"{j['id']} = {j['who']}" for j in wf["jobs"])
    a, w = ask(f"sort note {fmt}", "haiku", SORT.format(jobs=jobs, who=who), f"THE NOTE: {text}\nON: {source}\nCURRENT caption_style: {json.dumps(wf.get('caption_style') or formats.MEME_TEXT)}"); d = json_in(a)
    r = formats.learn(fmt, d.get("rule") or text, d["scope"], d["jobs"], d.get("sure", "unsure"), {"note": text, "video": source, "how": d.get("how"), "size": d.get("size"), "patch": d.get("patch")})
    jobs_now = {j["id"]: j for j in wf["jobs"]}; touched = [jobs_now[j] for j in d["jobs"] if j in jobs_now]
    if d["scope"] != "from now on": plan = "this video only: the crew's apply_notes does it on that video; the workflow does not change"
    elif d.get("how") == "param": plan = f"small: change {json.dumps(d.get('patch'))}, re-run the code jobs {[j['id'] for j in touched]} on the examples (free), check by code"
    elif d.get("how") == "rule": plan = f"small: the rule goes into the instructions of {[j['id'] for j in touched]}; replay only those, with the model they have now, on the examples: about ${sum(j['price'] for j in touched) * 2 + 0.06:.2f}"
    else: plan = f"big: the flagship shows it once on one example (a note in its chat, about $0.5-2), that example's cut list is read again by code, then replay {[j['id'] for j in touched]} with 2-3 candidates (about ${0.3 * len(touched):.2f})"
    print(json.dumps({**r, "plan": plan, "sort_worth": round(w, 4)}, ensure_ascii=False, indent=1)); return r, d, plan
def param(fmt, rid, patch):
    wf = formats.read(fmt, "workflow.json"); wf = {k: v for k, v in wf.items() if k not in ("version", "why", "saved")}
    for k, v in patch.items(): wf[k] = {**(wf.get(k) or (formats.MEME_TEXT if k == "caption_style" else {})), **v} if isinstance(v, dict) else v
    n = formats.save_workflow(fmt, wf, f"rule {rid}: {json.dumps(patch)}"); print(f"workflow v{n}"); return n
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("what"); ap.add_argument("format"); ap.add_argument("rest", nargs="*"); ap.add_argument("--source", default=""); g = ap.parse_args()
    if g.what == "note": note(g.format, g.rest[0], g.source)
    elif g.what == "param": param(g.format, g.rest[0], json.loads(g.rest[1]))
    elif g.what == "undo": print("workflow v", formats.undo(g.format))
