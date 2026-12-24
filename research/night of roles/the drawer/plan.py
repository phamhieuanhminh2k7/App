# the orchestrator (Opus, the short form): which drawings, their ideas in checkable lines, their states, what moves, how one object is carried, which word names each state
import json, os, re, sys
from common import *
def prompt(name, cards=None):
    have = ""
    if cards: have = "\nDRAWINGS THE LIBRARY ALREADY HAS (free to use again, re-coloured, another label; take one only if it truly shows what the words say; then write `D its-name | ... | reuse` and its states by their library names):\n" + "\n".join(cards) + "\n"
    n = len(times(name)["words"])
    return f"""You direct a 30 second upright "words on screen" short, silent. The narrator's words are set on screen by other agents. You plan the small PICTURES that act out what is said, and nothing else.
The best such video has one object carried through several screens as ONE thing that changes (a sheet that folds again and again), plus a few others. A picture per idea, not per sentence.

SCRIPT (number:word)
{numbered(name)}
{have}
Name 4 or 5 drawings. At least one is carried over 3 or more sentences and changes state on the words. Each drawing is a flat simple picture, big, no words inside it except one short label or number if it needs one. Its states must look CLEARLY different in a small still. A drawer who never sees the script must be able to draw it from your lines.

Answer with only lines in this form, nothing else:
P blue|warm|green|black|paper
D name-in-one-word | what it is, at most 12 words
S state-name | what must be SEEN in this state, one checkable line
(2 to 4 S lines, in order)
M what moves between the states, one line
L label text or -
A first-word last-word big|low|top      (when it is on screen; more A lines if it moves to another place or returns; big = the picture is the point, words below; low = words above; top = words below)
G state-number word-number              (the word on which it arrives in that state; state 0 is there from the start; one G line for every later state, and more if it goes back)
Only one drawing is on screen at a time: A ranges never overlap. Word numbers go from 0 to {n - 1}."""
def parse(t, n):
    P = {"palette": "blue", "drawings": []}; d = None
    for line in t.splitlines():
        line = line.strip().strip("`")
        m = re.match(r"^([PDSMLAG])\s+(.*)$", line)
        if not m: continue
        k, v = m.groups()
        if k == "P": P["palette"] = v.split()[0].strip(".,")
        elif k == "D":
            parts = [x.strip() for x in v.split("|")]; d = {"name": re.sub(r"[^a-z0-9-]", "", parts[0].lower().replace(" ", "-").replace("_", "-")) or "thing", "what": parts[1] if len(parts) > 1 else "", "reuse": "reuse" in parts[2:], "states": [], "moves": "", "label": "", "at": [], "goes": []}; P["drawings"].append(d)
        elif d is None: continue
        elif k == "S": a, _, b = v.partition("|"); d["states"].append({"name": a.strip(), "seen": b.strip()})
        elif k == "M": d["moves"] = v
        elif k == "L": d["label"] = "" if v.strip() in ("-", "none") else v.strip()[:14]
        elif k == "A":
            x = v.split()
            try: d["at"].append([max(0, int(x[0])), min(n - 1, int(x[1])), x[2] if len(x) > 2 and x[2] in ("big", "low", "top") else "big"])
            except (ValueError, IndexError): pass
        elif k == "G":
            x = re.findall(r"\d+", v)
            if len(x) >= 2: d["goes"].append([int(x[0]), min(n - 1, int(x[1]))])
    return P
def plan(name, cards=None, tag=None):
    run = os.path.join(H, "runs", "plan"); tag = tag or name
    t = ask(run, "orchestrator " + tag, "opus", prompt(name, cards), os.path.join(H, "plans", tag + ".txt"))
    P = parse(t, len(times(name)["words"])); json.dump(P, open(os.path.join(H, "plans", tag + ".json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False); return P
if __name__ == "__main__":
    for name in sys.argv[1:]:
        plan(name); print(open(os.path.join(H, "plans", name + ".txt"), encoding="utf-8").read()); print([(r["role"], round(r["dollars"], 4), r["seconds"]) for r in ledger(os.path.join(H, "runs/plan"))][-1])
