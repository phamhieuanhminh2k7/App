"""makes the 13 invented talks (text only). run from the app's folder: python research/foundation/growing/cut/material.py"""
import sys; sys.path.insert(0, "research/foundation/growing")
from common import *
D = "research/foundation/growing/cut"; RUN = D + "/runs/material"
SHOW = 'the podcast "The Side Door": the host Dana Whitlock talks with one person who left a safe job for an odd small business'
K = {"slip": "the guest's OWN embarrassing mistake, admitted, with an exact number (money, days, pieces) as its payoff",
     "win": "a success: something went far better than planned, with a big number", "trick": "a trick of the trade: how a thing is really done, that outsiders do not know",
     "other": "a touching or funny thing ANOTHER person did (a customer, a father, a rival)", "scare": "a moment of real danger or panic that ended well",
     "advice": "the guest's advice to people who want to do the same, in three points", "slip small": "a small mistake of the guest's own, a bit funny, with a number that is not very impressive"}
G = [("1", "Marta Oyelaran, left an insurance office to run a night bakery", ["slip", "win", "other", "advice"]),
     ("2", "Joel Pratt, left a bank to repair church organs", ["win", "slip", "trick", "scare"]),
     ("3", "Ines Falkner, left a law firm to breed snails for restaurants", ["advice", "other", "slip", "win", "slip small"]),
     ("4", "Tomasz Reed, left teaching to run a mobile sauna on a trailer", ["scare", "slip", "win"]),
     ("5", "Bea Lindqvist, left an airline to restore neon signs", ["trick", "win", "slip small", "slip", "other"]),
     ("6", "Omar Castellan, left software to keep a lighthouse guesthouse", ["other", "scare", "slip", "advice"]),
     ("7", "Priya Nolan, left a hospital office to make wedding cakes shaped like buildings", ["win", "slip", "trick", "advice"]),
     ("8", "Gus Hartmann, left a car plant to rent out goats that eat weeds", ["slip small", "win", "other", "slip"]),
     ("9", "Lena Abara, left an advertising agency to dive for lost golf balls", ["scare", "trick", "slip", "win"]),
     ("10", "Walt Simmons, left the tax office to build tree houses", ["win", "advice", "slip", "other", "trick"]),
     ("drift 1", "Rosa Delgado, a locksmith who opens old safes; this episode is about HOW the work is really done", ["trick", "trick", "slip small", "win"]),
     ("drift 2", "Finn Aldous, a piano tuner for concert halls; this episode is about HOW the work is really done", ["trick", "slip", "trick", "other"]),
     ("drift 3", "Mei Tanaka, a food stylist for cookbook photographs; this episode is about HOW the work is really done", ["win", "trick", "trick", "slip small"])]

def outline(n, who, kinds):
    q = f"""Plan one episode of {SHOW}. Guest: {who}.
Invent these stories, in this order, each concrete and unlike a cliche, with names of firms and people, objects, places and exact numbers:
""" + "\n".join(f"{i+1}. {K[k]}" for i, k in enumerate(kinds)) + """
The setup must make one wonder, and must not give the payoff away. The payoff is one fact. After it the guest draws a small lesson.
Also three dull topics (forms, routes, a brother-in-law's van...) that the two talk about at length without any story in them.
Only JSON: {"stories":[{"title":"at most 8 words","setup":"2-3 sentences","payoff":"1-2 sentences","lesson":"1 sentence"}],"dull":["..","..",".."]}"""
    return ask_json(RUN, "outline", "sonnet", q, lambda v: [] if len(v.get("stories", [])) == len(kinds) and len(v.get("dull", [])) >= 3 else ["wrong number of stories or dull topics"])["value"]

def plan(n, kinds, o):
    """which chunk holds what; at least every 'slip' of the full kind and one more has its payoff minutes after the setup"""
    r = random.Random("p" + n); S = o["stories"]; far = [i for i, k in enumerate(kinds) if k == "slip" or (k in ("trick", "win") and r.random() < .45)]
    seq = []
    for i in range(len(S)): seq += [("setup", i)] if i in far else [("whole", i)]
    for i in far:                                  # payoff three or more chunks later
        at = min(len(seq), seq.index(("setup", i)) + 3); seq.insert(at, ("payoff", i))
    d = 0
    for at in (1, 4, 8):
        if d < 3: seq.insert(min(at, len(seq)), ("dull", d)); d += 1
    return [("hello", 0)] + seq + [("bye", 0)]

def chunk(n, who, o, P, c):
    kind, i = P[c]; S = o["stories"]; words = {"hello": 300, "bye": 200, "whole": 620, "setup": 520, "payoff": 480, "dull": 480}[kind]
    before = "; ".join(f"{k} of '{S[j]['title']}'" if k in ("setup", "payoff", "whole") else k for k, j in P[:c]) or "nothing"
    if kind == "hello": what = "The very beginning: hello, who the guest is, small talk about the drive here and the microphone, how the guest came to leave the old job. No story yet."
    elif kind == "bye": what = "The very end: where to find the guest, a joke that does not quite land, thanks, goodbye. No new story."
    elif kind == "dull": what = f"They ramble about: {o['dull'][i]}. Nothing happens in it, no story, no surprising fact."
    elif kind == "whole": what = f"One story, whole.\nSetup: {S[i]['setup']}\nPayoff: {S[i]['payoff']}\nLesson the guest draws after it: {S[i]['lesson']}"
    elif kind == "setup": what = f"The guest tells the setup of a story and then gets SIDETRACKED before saying how it ended (a phone buzzes, another thought, the host asks something else). The ending is NOT said and not hinted with a number.\nSetup: {S[i]['setup']}"
    else: what = f"They come BACK to a story begun many minutes ago ('oh, wait, I never finished about...'). In a sentence or two it is reminded, then the ending comes.\nThe setup was: {S[i]['setup']}\nPayoff, said now: {S[i]['payoff']}\nLesson the guest draws after it: {S[i]['lesson']}"
    q = f"""Write a piece of a word-for-word transcript of {SHOW}. Guest: {who}. It is the middle part {c+1} of {len(P)} of a long talk. Already talked about: {before}.

WHAT HAPPENS IN THIS PART: {what}

HOW: about {words} words. Lines beginning with HOST: or GUEST:. Real talk, exactly as spoken: fillers (um, you know, like, I mean), sentences begun twice ("I went, I went to the, uh, to the back"), a try at a sentence broken off with a dash and said again better, asides, the host saying only "right" or "no way", somebody losing the thread. Unequal: some sentences are three words, some run on. The guest tells most of it, in turns of several sentences. Right before something hard to say, the guest hesitates. Not witty, not literary, no neat summaries, no stage directions, no brackets. Numbers written as words. {'' if kind == 'hello' else 'Do not greet and do not begin with a welcome; begin in the middle of the talk.'}{'' if kind == 'bye' else ' Do not say goodbye.'}
Only the transcript lines."""
    for _ in range(3):
        r = ask(RUN, "chunk", "haiku", q)
        t = [re.sub(r"^\W*(HOST|GUEST)\W*:\W*?\s*", r"\1: ", l.strip()) for l in r["text"].splitlines() if re.match(r"^\W*(HOST|GUEST)\W*:", l.strip())]
        if sum(len(l.split()) for l in t) > words * .6: return t
    raise RuntimeError(f"chunk {n} {c}")

def number(chunks, P):
    """sentences with speaker, seconds, story tag; every word timed by times()"""
    S = []; allw = []
    for c, lines in enumerate(chunks):
        for l in lines:
            who, text = l.split(": ", 1); text = re.sub(r"[*_\[\]]", "", text).replace("…", "...").replace("--", "—").replace(" — ", " — ")
            text = re.sub(r"\s*—\s*", "— ", text).strip()
            for s in re.findall(r".+?(?:[.!?]+[\"”']?(?=\s|$)|$)", text):
                s = s.strip()
                if not re.search(r"\w", s): continue
                S.append({"n": len(S) + 1, "who": who.lower(), "text": s, "chunk": c, "story": P[c][1] if P[c][0] in ("whole", "setup", "payoff") else None, "beat": P[c][0]}); allw.append(s)
    T = times(" ".join(allw)); at = 0
    for s in S:
        k = len(s["text"].split()); s["words"] = [[w["from"], w["to"]] for w in T[at:at + k]]; at += k; s["from"], s["to"] = s["words"][0][0], s["words"][-1][1]
    return S

def talk(g):
    n, who, kinds = g; f = f"{D}/talks/{n}.json"
    if os.path.exists(f): return load(f)
    o = outline(n, who, kinds); P = plan(n, kinds, o); ch = many([lambda c=c: chunk(n, who, o, P, c) for c in range(len(P))], 4)
    for s, k in zip(o["stories"], kinds): s["kind"] = k
    S = number(ch, P); t = {"id": n, "guest": who, "stories": o["stories"], "plan": P, "sentences": S, "words": sum(len(s["text"].split()) for s in S), "seconds": S[-1]["to"]}
    save(f, t); return t
if __name__ == "__main__":
    a = sys.argv[1:]
    for t in many([lambda g=g: talk(g) for g in G if not a or g[0] in a], 2):
        print(t.get("error") or (t["id"], t["words"], len(t["sentences"]), round(t["seconds"]), [f"{k}{i}" for k, i in t["plan"]]))
    save(D + "/inputs.json", [{"id": t["id"], "guest": t["guest"], "talk": f"talks/{t['id']}.json", "words": t["words"], "seconds": t["seconds"]} for t in (load(f"{D}/talks/{g[0]}.json") for g in G) if t])
    print(spent(RUN))
