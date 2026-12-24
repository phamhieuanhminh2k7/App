# Writes "WHAT IS IN IT.md" and the refused drawings in resources/REFUSED.md from the database as it is now
import os, sys, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")); sys.path[:0] = [HERE, os.path.join(APP, "engine")]; import make_cards as M, flow_tools_resources as D
C = D.cards(); S = D.sections(); by = {s: [c for c in C.values() if c["section"] == s] for s in S}; _, lost = M.cards(); no = [(x.split(" REFUSED BY ITS LOOKER: ")) for x in lost if " REFUSED BY ITS LOOKER: " in x]; mb = lambda b: f"{b / 1e6:.1f} MB"
kits = sum(k["bytes"] for k in D.kits().values()); pics = sum(os.path.getsize(os.path.join(D.HOME, "pictures", f)) for f in os.listdir(os.path.join(D.HOME, "pictures"))); files = sum(os.path.getsize(os.path.join(r, f)) for r, _, F in os.walk(os.path.join(D.HOME, "files")) for f in F)
rows = "\n".join(f"| **{s}** | {len(L)} | {S[s]['who']} | {', '.join(c['id'] for c in L[:7]) or 'nothing yet'}{' ...' if len(L) > 7 else ''} |" for s, L in by.items())
R = {}; [R.__setitem__(c["rights"]["kind"], R.get(c["rights"]["kind"], 0) + 1) for c in C.values()]
open(os.path.join(APP, "research", "directions", "resources", "WHAT IS IN IT.md"), "w", encoding="utf-8", newline="\n").write(f"""# What is in the resource database today?

**{len(C)} things in {sum(bool(L) for L in by.values())} of {len(S)} sections, nearly all drawn by our own programs: enough for an animation, a map story, a data story and things on footage; almost nothing to hear, no photographs, no music.** They need little room: the drawing programs {mb(kits)}, the files (two fonts, two sounds) {mb(files)}, the small pictures for looking {mb(pics)}. A drawn thing is a few lines of code and not a picture file: that is why it can be recoloured and moved.

**How sure:** counted by code (`python engine/flow_tools_resources.py check`: no fault). Each drawn thing was drawn once by exactly the call that stands on its card, and an agent who had not made it looked at the still. Nobody saw one move. The two sounds were measured, nobody listened. You have judged none of it.

| Section | Things | Who uses it | For example |
|---|---|---|---|
{rows}

## Whose they are
{'; '.join(f'{n} {k}' for k, n in sorted(R.items(), key=lambda x: -x[1]))}. Each card says by whom, when, and where one can read the licence (`RIGHTS.md`).

## How an agent sees it
It asks "a small arrow that points left, hand drawn" and gets at most three cards: what it is, how it looks, the call that draws it, when it fits, when not, where it stands, what can be changed. Never a path. It sees only its own sections: an animator is not offered a map's ship.

## What was refused
- **{len(no)} drawings** by the ones who looked at them: {', '.join(i for i, _ in no)}. Reasons in `resources/REFUSED.md`. Some that failed at first were drawn again with another size or moment and came in.
- **All letters the kits use now** (they are Windows'), **music and two sounds** whose page nobody could see a second time, **game artwork, memes, the looks of real people, other people's footage**.

## Weak, and still in
Some faces are nearly the same (sad, worried). A few movements cannot be recognised on a still (nodding, shaking the head). The autumn meadow is mostly green. The small signs for maps are plain. Everything drawn has ONE style: thick dark line, flat colours, round heads.

## Where it lies
`resources/` in the app's folder; its form in `resources/README.md`. The lists it was made from, and the programs that draw the stills again: `research/directions/resources/tool/`. The stills in larger size: `C:\\Users\\Quan\\raw-work\\resources\\look\\`.
""")
f = os.path.join(D.HOME, "REFUSED.md"); t = open(f, encoding="utf-8").read().split("\n## Drawings of our own")[0].rstrip()
open(f, "w", encoding="utf-8", newline="\n").write(t + "\n\n## Drawings of our own that did not pass the look\nThe rights are clear, the drawing is not good enough. Mend it in its kit (or the call in `research/directions/resources/tool/items_*.py`), draw the still again, let somebody look.\n\n| Drawing | What the one who looked said |\n|---|---|\n" + "\n".join(f"| `{i}` | {w} |" for i, w in no) + "\n"); print(len(C), len(no), kits, files, pics)
