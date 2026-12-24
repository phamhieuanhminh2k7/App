# THE STORY SEAT: one Opus call writes the story table, check_story.py (the designer's, free) refuses it, at most two repairs, then a new story.
#   python ".../kit/story.py" sN [model]     from the app's folder
import sys, os, json, shutil
sys.path[:0] = ["tools", "research/night of roles/whole road story/design trial"]
import role_run, check_story
D = "research/night of roles/whole road story"; T = D + "/design trial"
rd = lambda p: open(p, encoding="utf-8-sig").read()
def jsn(t):
    i = t.find("{"); return json.JSONDecoder().raw_decode(t[i:])[0]
def faults(s, m):
    try: return check_story.check(s, m)
    except Exception as e: return [f"the form is broken, code could not read it: {type(e).__name__} {e}"]
def main(n, model="opus", role="story"):
    job = f"{D}/{n}"; run = job + "/out/run"; os.makedirs(run, exist_ok=True); os.makedirs(job + "/video", exist_ok=True)
    m = json.loads(rd(T + "/map.json"))
    used = []
    for k in ("s1", "s2", "s3", "s4"):
        p = f"{D}/{k}/video/story.json"
        if k != n and os.path.exists(p):
            s = json.loads(rd(p)); ev = {e["id"]: e for e in s["events"]}
            used.append(f"- secret: {s['secret']['question']}; told {s['secret']['told']}; deed: {ev[s['secret']['deed']]['kind']}; clue kinds: {', '.join(c['kind'] for c in s['clues'])}; ending: {s['ending']['kind']}; false trail on somebody because: {ev[s['false_trail']['true_reason']]['caption']}; captions: " + " / ".join(e['caption'] for e in s['events'] if e['caption']) + f"; names {', '.join(p['name'] for p in s['people'])}")
    rules = rd(D + "/kit/STORY RULES.md") if os.path.exists(D + "/kit/STORY RULES.md") else ""
    prompt = f"""You write ONE new story of a silent drawn mystery of about 60 seconds. The viewer reads short captions and watches small people on a map of rooms. Decide the whole story BEFORE anyone moves, as ONE JSON table.

{rd(T + '/STORY FORM.md')}
THE CHECKS CODE WILL RUN ON YOUR TABLE:
{rd(T + '/STORY CHECKS.md').split('## The frames')[0]}
THE MAP (doors are the only ways):
{json.dumps(m)}
A VALID TABLE (copy the form only):
{rd(T + '/story example.json')}
MAKE IT WORTH WATCHING:
- The first caption is a question or a danger, not a list of who is there. The deed happens before second 20 (within the first third of the events).
- The viewer can work the answer out from PICTURES he has really seen, and only by putting two clues together. The last caption pays it off.
- Every person who does something has a reason a viewer can see or guess at once (their want, or an earlier event). Nobody walks into danger for no reason.
- Once somebody is thrown out wrongly, those who remain learn something or act on it: the story does not stop thinking.
- Captions are plain short English, at most 7 words. Never say in a caption what is not yet known.
{rules}
{('ALREADY USED, so make everything different (secret, deed, order of parts, clue kinds, ending, names):' + chr(10) + chr(10).join(used)) if used else ''}
Answer with only the JSON object."""
    open(job + "/video/story prompt.txt", "w", encoding="utf-8").write(prompt)
    got = None; hist = []
    for i in range(3):
        p = prompt if i == 0 else prompt + f"\n\nYOUR LAST TABLE WAS REFUSED:\n{got}\nFAULTS:\n" + "\n".join(hist[-1]) + "\nMend these faults and give the whole table again."
        r = role_run.call(run, role if i == 0 else role + " repair", model, p, f"{job}/video/story {i+1}.txt", think=True, effort="medium", timeout=900)
        print(f"{n} try {i+1}: {'ok' if r['ok'] else r['error']} ${r['dollars']:.3f} {r['seconds']} s", flush=True)
        if not r["ok"]: return 1
        got = r["text"]
        try: s = jsn(got); F = faults(s, m)
        except ValueError as e: F = [f"not JSON: {e}"]
        hist.append(F); print("  faults:", len(F), *F[:12], sep="\n    ")
        if not F:
            open(job + "/video/story.json", "w", encoding="utf-8").write(json.dumps(s, indent=1))
            break
    json.dump(hist, open(job + "/video/story faults.json", "w"), indent=1)
    return 0 if not hist[-1] else 1
if __name__ == "__main__": sys.exit(main(*sys.argv[1:]))
