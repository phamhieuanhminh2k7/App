# Trial 2: two Opus leaders, each one call, given the orchestrator skill + a one-line catalogue + a new script. Then the floor's plan check.
import sys, os, json, re
sys.path[:0] = ["tools", "research/night of roles/design to film/floor", "research/night of roles/words A orchestrator", "research/night of roles/example kind"]
sys.stdout.reconfigure(encoding="utf-8")
import role_run, floor, plan2, catalogue as EK
F = "research/night of roles/fresh trials"
SKILL = open(F + "/skills as tried/orchestrator.md", encoding="utf-8").read()
def put(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8", newline="\n").write(s)
jobs = {
 "t2a_lead": {"kind": "words on screen (upright, silent here): the narrator's words are the picture, small drawings under them act out what is said",
   "look": "cream paper ground, dark navy and sun yellow as the other grounds, heavy condensed type, fast but readable; never: emojis, gradients, clip art.",
   "cat": plan2.catalogue_lines(),
   "script": "You meet someone new. She says her name. Ten seconds later, it is gone. Your memory is not broken. You never stored it. While she spoke, you were busy planning your own hello. A name is a tiny thing with no hook. Baker is hard to keep. A baker, with flour on his hands, is easy. So hang the name on a picture. Say it back once. Then use it again before you leave. Three tries, and it stays."},
 "t2b_lead": {"kind": "a talking speaker short (upright): filmed footage of one man talking to the camera, with drawn scene pieces over it or a light page instead of him",
   "look": "light warm page, black serif words, one blue accent, grey clay objects, calm; never: emojis, neon, clip art.",
   "cat": "GROUNDS: footage = the speaker's room, page = the light page.\n" + EK.one_liners() + "\nThings an object setting can name: " + ", ".join(f"{k} ({v})" for k, v in EK.OBJECTS.items()) + "\nActs: " + ", ".join(EK.ACTS) + "\nTransitions: " + "; ".join(f"{k}: {v}" for k, v in EK.TRANSITIONS.items()),
   "script": "I used to say yes to everything. A favour, a meeting, a quick call. Each one looked small. Together they ate my whole week. My own work moved to midnight. Then a friend asked me one question. If this were tomorrow morning, would you still say yes? Almost always, the answer was no. Far-off weeks look empty, and that is the trick. Now I wait one day before I answer. Half of the requests solve themselves. The rest get an honest no, or a real yes."},
}
def one(name):
    j = jobs[name]; d = F + "/" + name
    put(d + "/video/script.txt", j["script"] + "\n"); put(d + "/video/facts.txt", "")
    names = []
    cat = []
    for l in j["cat"].splitlines():
        m = re.match(r"^-\s*([A-Za-z_]+)(\s*\[[a-z]+\])?\s*:\s*(.+)$", l)
        if m: names.append(m.group(1)); cat.append(f"{m.group(1)} - {m.group(3).replace('|','/')} | takes over: any | leaves: same")
    put(d + "/design/CATALOGUE.txt", "\n".join(cat) + "\n"); put(d + "/design/design.json", json.dumps({"leader": "opus"})); put(d + "/design/SHEET.txt", "")
    put(d + "/given catalogue.txt", j["cat"] + "\n")
    job = floor.Job(d); floor.cut(job)
    W = floor.jload(job.o("words.json"))["words"]
    prompt = (SKILL + "\n\n=== YOUR JOB NOW ===\nYou are the leader of one video of this kind: " + j["kind"] + ". The kind is NEW: there is no sheet of the kind yet. Only the plan is made.\n\nTHE CATALOGUE:\n" + j["cat"] +
              "\n\nTHE LOOK: " + j["look"] + "\n\nTHE FACTS given by the user: none.\n\nTHE SCRIPT, numbered (number:word, |x| = a pause in seconds):\n" + floor.numbered(W) + "\n\nAnswer with the plan in the one form, nothing else.")
    put(d + "/prompt.txt", prompt)
    r = role_run.call(d + "/run", "leader", "opus", prompt, d + "/out/plan.txt", think=False, timeout=600)
    print(name, r["ok"], r["error"], r["dollars"], r["seconds"], len(r["text"]))
    if not r["ok"]: return
    bad = floor.plan_faults(job); put(d + "/out/plan faults.json", json.dumps(bad, indent=1)); print("faults", len(names), "names;", bad)
    r2 = role_run.call(d + "/run_holes", "holes", "opus", prompt + "\n\n=== YOUR PLAN ===\n" + r["text"] + "\n\n=== AFTERWARDS ===\nThe plan is made. Now tell the builder of the skill, honestly and short (at most 25 lines): (1) every place you had to decide something the skill did not say: quote the nearest line or name what is missing; (2) every line of the skill that was wrong or unclear for this job: quote it exactly; (3) where the skill disagreed with itself or with the catalogue or script; (4) where you went your own way against a line, and why; (5) what code reading your plan could not know.", d + "/holes.txt", think=False, timeout=600)
    print(name, "holes", r2["ok"], r2["dollars"], r2["seconds"])
if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    list(ThreadPoolExecutor(2).map(one, sys.argv[1:] or list(jobs)))
