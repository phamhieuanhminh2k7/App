# The plan with pictures, in the tight form; the sheet of the kind; planners without Opus.
#   python "research/night of roles/words A orchestrator/plan2.py" plan <run> <opus|sonnet|haiku> [sheet]   |   sheet <from run>
import sys, os, json, time, re
sys.path.insert(0, "research/night of roles/words A orchestrator")
import pipe as W
A = W.A
def catalogue_lines():
    return ("WORD TREATMENTS (how the words stand):\n" + "\n".join(f"- {n}: {W.CAT[n].LINE}" for n in W.BESIDE_A_PICTURE) +
            "\n- versus: " + W.CAT["versus"].LINE + " (no picture)\n- list_stack: " + W.CAT["list_stack"].LINE + " (no picture)\n- tip_over: " + W.CAT["tip_over"].LINE + " (no picture)\n- fall_away: " + W.CAT["fall_away"].LINE + " (no picture)" +
            "\nPICTURES (drawn under the words, they act out what is said):\n" + "\n".join(f"- {n}: {v['LINE']}" for n, v in W.PICS.items()) +
            "\nThe things a picture can name: " + " ".join(W.pics.THINGS))
FORM = """Answer with ONLY this JSON, no other text:
{"m":[[last,hero,"treatment","ground","enter","picture","says",to], ...]}
one row per moment in order (its first word is the one after the last row's "last"):
last = number of its last word; hero = number of its word that carries the sentence; ground = paper | night | sun; enter = clear | cut | push_up | push_left | flood | wipe_up | zoom;
picture = a picture's name or "-"; says = at most 8 words: what the picture does, with its values and things from the script ("column 10 to 23 beside building"), "" if "-"; to = the number the picture's counter or level ends on, or null."""
def script(t): return f"THE SCRIPT (number:word, |0.3| = a pause), {t['length']:.0f} s:\n{W.marked(t['words'])}"
def rules():
    return """Cut the script into moments: one thought, 2 to 9 words, about 1.2 to 3.5 s, ending at a sentence end or a pause. Words on screen means words PLUS small pictures that act out what is said: give a picture wherever a phrase names a thing or an amount (most moments), and none to link talk, the quiet before a hit, or the very end.
Keep ONE object through the story where you can, and let it come back. Show sizes against known things. Never the same treatment twice running. 3 or 4 changes of ground at the story's turns (grounds: paper = cream, night = dark navy for space and depth, sun = yellow for the one hit). Loud only at loud moments, the last moment still."""
def prompt(t, sheet=None):
    head = "You are the director of a \"words on screen\" video (upright phone picture): the narrator's words are the picture, with small drawings under them that act out what is said."
    body = sheet if sheet else rules() + "\n\nTHE CATALOGUE:\n" + catalogue_lines()
    return f"{head}\n{body}\n\n{FORM}\n\n{script(t)}"
def to_plan(raw, t):
    rows = W.json_of(raw)["m"]; look = W.read(A + "/runs/first/plan.json")["look"]; M = []; first = 0; faults = []
    for r in rows:
        r = list(r) + [None] * (8 - len(r)); last, hero, tr, ground, enter, pic, says, to = r[:8]; last = min(int(last), len(t["words"]) - 1)
        if last < first: faults.append(f"a row ends before it begins at word {first}"); continue
        if pic not in W.PICS:
            if pic not in ("-", None, ""): faults.append(f"no picture {pic}")
            pic = None
        if tr not in W.CAT: faults.append(f"no treatment {tr}"); tr = "build_poster"
        if pic and tr not in W.BESIDE_A_PICTURE: tr = "build_poster"
        ws = " ".join(w["w"] for w in t["words"][first:last + 1]); show = [f"'{W._base.plain(t['words'][min(max(int(hero), first), last)]['w'])}' is the biggest word"] + ([f"the drawing shows: {says}"] if pic else [])
        M.append({"first": first, "last": last, "hero": int(hero), "agent": tr, "ground": ground, "enter": enter, "pic": pic, "says": says or "", "to": to, "show": show, "carry": None, "drift": 0}); first = last + 1
    p = {"look": look, "moments": M}; f = W.mend_plan(p, t); p["code_mended"] = faults + f; return p
def plan(run, model, sheet=None):
    t = W.read(run + "/times.json"); start = time.time()
    s = open(sheet, encoding="utf-8").read() if sheet else None
    r = W.call(run, "orchestrator", model, prompt(t, s), run + "/plan raw.txt", timeout=900, think=False)
    if not r["ok"]: raise SystemExit(r["error"])
    p = to_plan(r["text"], t); W.write(run + "/plan.json", p)
    print(f"plan by {model}: {len(p['moments'])} moments, {sum(1 for m in p['moments'] if m['pic'])} with a picture ({len({m['pic'] for m in p['moments'] if m['pic']})} kinds), ${r['dollars']:.4f}, {time.time() - start:.0f} s, answer {len(r['text'])} characters; mended: {p['code_mended']}")
def sheet(run):
    t = W.read(run + "/times.json"); p = W.read(run + "/plan.json")
    rows = "\n".join(f"{' '.join(w['w'] for w in t['words'][m['first']:m['last']+1])!r} -> treatment {m['agent']}, ground {m['ground']}, enter {m['enter']}, picture {m['pic'] or '-'} {m['says']!r}" for m in p["moments"])
    s = f"""You planned the video below. Write once THE SHEET OF THE KIND, so that a much weaker model can plan the NEXT video of this kind (another subject) without you. At most 90 lines, plain short rules: how to cut moments; when a moment gets a picture and when not; which picture or treatment answers which SORT of sentence (a table "sort of sentence -> agent"); how one object is carried through a story; grounds and entries; two typical joins; the mistakes a weak planner will make and the rule against each. Do not copy this video's words as if they were the rule. Answer with only the sheet.

THE CATALOGUE:
{catalogue_lines()}

YOUR PLAN OF THE FIRST VIDEO:
{rows}"""
    r = W.call(A + "/runs/sheet", "sheet of the kind (once)", "opus", s, A + "/sheet of words on screen.txt", timeout=900)
    if not r["ok"]: raise SystemExit(r["error"])
    body = r["text"] + "\n\nTHE CATALOGUE:\n" + catalogue_lines(); open(A + "/sheet of words on screen.txt", "w", encoding="utf-8", newline="\n").write(body)
    print(f"sheet: ${r['dollars']:.4f}, {r['seconds']} s, {len(r['text'])} characters")
if __name__ == "__main__":
    if sys.argv[1] == "plan": plan(A + "/runs/" + sys.argv[2], sys.argv[3], A + "/" + sys.argv[4] if len(sys.argv) > 4 else None)
    else: sheet(A + "/runs/" + sys.argv[2])
