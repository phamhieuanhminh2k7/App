# Writes capture/<video>/works.md and capture/BOTH.md: the numbers from works.py (the app's own log), the words from the agents' records and lists, completed by the lead. Free.
import os, re, shutil, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; import works as X
from capture import HERE, one
import bench as B, safe
E_ORDER = ["learn the style and the shelf", "read the order and the talk", "read words and seconds", "look at the footage", "choose and try the cut", "write the plan", "keep the record", "answer and list the works", "carry the long talk along"]
M_ORDER = ["read the order and the plan", "learn the style and the shelf", "look at the footage", "have the speaker cut out", "build the stage", "draw the things", "set the letters", "build the rows", "look and judge", "correct: rows", "correct: stage", "correct: things", "correct: letters", "film the whole", "read its own work again", "read the user's note and begin again", "keep the record", "answer and list the works", "carry the long talk along"]
# kind: (what it had before it, what it gave, how it was checked and corrected, the store of the redraw)
SAY = {
 "editor": {
  "learn the style and the shelf": ("STYLE.md, RECORD.md, the sheets of the 27 kinds, the list of sounds and music", "which kinds may be changed, what was weak before", "never corrected", "yes: this is the store"),
  "read the order and the talk": ("all the words of the talk with their seconds", "the talk in its head", "-", "no"),
  "read words and seconds": ("the exact seconds inside the passages it considers", "seconds for the edges and for the rows", "-", "no"),
  "look at the footage": ("the words; then stills of the places it considers: faces, eyes, hands, free room beside the head, things in the room", "{look}", "{lookc}", "no"),
  "choose and try the cut": ("the words, the stills", "{cut}", "{cutc}", "no"),
  "write the plan": ("the cut in its own seconds, the stills, the store's sheets", "{plan}", "code found nothing to refuse at the first try; the user approved at once", "{planstore}"),
  "keep the record": ("-", "3 entries; in A the third one was written together with the planning of the rows, so a part of the planning lies here", "-", "no"), "answer and list the works": ("the count", "its list of works (`editor works.md`)", "-", "no"), "carry the long talk along": ("-", "nothing: at every message all that was said before is read again, at a fortieth of the price of new words", "-", "-")},
 "maker": {
  "read the order and the plan": ("its text, the plan, the footage note", "-", "-", "no"),
  "learn the style and the shelf": ("the sheets, STYLE.md, RECORD.md, then the CODE: lib.js, kinds.js, set.js, the ray tracer", "{learn}", "-", "yes: this is the store"),
  "look at the footage": ("the plan; the bare short at one still a row and closer at doubtful places", "framing for every row, where letters can stand, where the patch or the hand is", "never written down as a table; it cost corrections later (words over patches, words on bare skin)", "no"),
  "have the speaker cut out": ("the plan, the footage", "see-through pictures of nearly the whole short (more than the plan asked)", "edges looked at once large; the fine edge was made by code beside it", "no"),
  "build the stage": ("the store's lib.js as a model", "{stage}", "{stagec}", "{stagestore}"), "draw the things": ("the plan's list of things", "{things}", "{thingsc}", "{thingsstore}"),
  "set the letters": ("the store's way of setting words (one by one with the voice)", "{letters}", "later larger, and moved away from patches or from the lower edge", "the way, not the code"),
  "build the rows": ("everything above", "{rows}", "{rowsc}", "{rowsstore}"),
  "look and judge": ("its own pictures: first one still a row, then 8 to 16 consecutive pictures at every entry and passage, then large stills", "the list of what is weak: this is where the level is decided", "{lookm}", "no"),
  "correct: rows": ("the look before it", "{corr}", "{corrn}", "no"), "correct: stage": ("the look before it", "{corrs}", "-", "no"), "correct: things": ("the look before it", "{corrt}", "-", "no"), "correct: letters": ("the look before it", "tracking of the slanted letters", "-", "no"),
  "film the whole": ("the finished page", "all pictures, and code's list of suspicions (always \"nothing wrong\")", "code missed: a second mirrored Jessica (A), smeared letters and comb stripes (B)", "no"),
  "read its own work again": ("-", "after the user's note it reads its whole code again; in A also once before a large correction", "-", "no"), "read the user's note and begin again": ("the note, the plan, the footage note", "-", "-", "no"),
  "keep the record": ("-", "9 entries, too few and too large (told to write one for each row)", "-", "no"), "answer and list the works": ("-", "last words, and its list of works (`maker works*.md`)", "-", "no"), "carry the long talk along": ("-", "nothing: everything said before is read again at every message", "-", "-")}}
V = {"two_astronauts": dict(title="A, \"Two astronauts\" (lying, two people, two rooms)", look="two stories weighed (the girl from the home town; the joke of the eight), the joke chosen; the name patch and the round windows of the station found, which later became pictures", lookc="2 of 13 calls showed the wrong place (crop given in the wrong scale)", cut="7 passages, 6 joins, 52.4 s out of 11:48", cutc="3 cuts compared: 43.2 s (too short), 48.5 s (edges in running speech), 52.4 s; one call refused", plan="20 rows; one leading picture (the chair) in 7 of them",
   planstore="13 of 20 rows name a kind of the store, nearly all \"changed\"; 7 are wholly new", learn="it took NO file: it wrote its own stage and used the store as a model for paper, letters, landing and blur", stage="gl.js, 262 lines: live 3D, one light, shadows, depth, motion blur, footage and cut-out as layers, night, paper", stagec="9 changes after looks (colour behind the window, a mirrored edge that made a second Jessica, streaks)", stagestore="as a model only", things="chair, line-chair, table, window ring, threads, knot, card letters, map of the globe: drawn live, only 2 test drawings", thingsc="ribbed letter sides, torn knot", thingsstore="no: every thing is new",
   letters="text.js, 22 lines", rows="shots.js, 238 lines: all 20 rows, framing, words, passages in ONE message", rowsc="17 changes after looks", rowsstore="kinds 1, 4, 5, 6, 9, 14, 16, 21, 22 as ideas; no code taken", lookm="67 looks, 119 pictures", corr="entries and exits, words away from patches, the knot, threads off the big word, the first second after the note", corrn="17 (12 by itself, 5 for the note)", corrs="see the stage", corrt="outlines smoothed"),
 "daniel_speaks": dict(title="B, \"Daniel speaks\" (upright, one person, one room)", look="both takes of every sentence compared; the upward look before \"cherries\", the wave, the pointing finger, the laugh found, and all four used in the plan", lookc="more looks than A, because the content is thin and the faces carry it", cut="13 passages, 12 joins, 52.6 s out of 4:24, sentences of two takes mixed", cutc="6 cuts tried; two takes changed after a trial", plan="23 rows; leading picture (cherry, twig, tag) in nearly all of them, a count from 1 to 9",
   planstore="18 of 23 rows name a kind of the store, nearly all changed; 5 are wholly new", learn="it took ONE file, the ray tracer (code/rt/core.js), and changed it", stage="lib.js, 114 lines: flat layers (room, things behind him, him, things before him), grading, paper, blur", stagec="11 changes after looks: pale ceiling in the hair, blur with too few steps (comb), hard moving edges", stagestore="as a model; much is close to the store's lib.js", things="cherry ripe and unripe, forked stem, twig that grows (100 states), tag, slot machine: ray traced once, then only shown", thingsc="first versions too bright, grey rim, square highlight, torn tag, half a twig: 9 rounds before the first row was built", thingsstore="YES: the tracer drew every thing",
   letters="inside lib.js and film.js", rows="film.js, 206 lines: all 23 rows in ONE message", rowsc="12 changes after looks", rowsstore="kinds 1, 3, 5, 7, 12, 14, 16, 17, 18, 21, 22, 25 as ideas; no code taken", lookm="52 looks, 75 pictures", corr="tag no longer falls across his mouth, leaf off his cheek, cuts on their exact picture, all words set again higher and larger after the note", corrn="12 (6 by itself, 6 for the note)", corrs="see the stage", corrt="twig, slot machine, tags")}
fmt = lambda t, k: re.sub(r"\{(\w+)\}", lambda m: k.get(m[1], "-"), t)
R = {}
for v, k in V.items():
    to = os.path.join(HERE, v); os.makedirs(to, exist_ok=True); out = [f"# {k['title']}: every kind of work, by the app's own count", "Written by the lead from the call log (`works.py`: what a message wrote goes to the calls it made, what came in goes to the calls that brought it), with the agents' own words from their records and lists. Tokens \"again\" (the long talk read anew at every message) are one line of their own. Prices found from the log: new $8, again $0.20, out $20 a million; 1,000 credits = 1 dollar.\n"]
    for a in ("editor", "maker"):
        one(v, a, os.path.join("cache", "talk short", v, a), to); r = R[v, a] = X.split(v, a); K = r["kinds"]; p = r["parts"]; out += [f"## The {a.capitalize()}: {r['whole']:,.0f} credits" + (f" ({p['first']['credits']:,.0f} until it said done, {p['note']['credits']:,.0f} for the user's one note)" if "note" in p else ""), "| Kind of work | Calls | Tokens in, new | Tokens out | Credits | Share | What it had before it | What it gave | Corrected | Used the store |", "|---|---|---|---|---|---|---|---|---|---|"]
        for q in [x for x in (E_ORDER if a == "editor" else M_ORDER) if x in K]: c = K[q]; s = SAY[a].get(q, ("-",) * 4); out.append(f"| **{q}** | {c['calls'] or '-'} | {c['new'] or c['read']:,.0f}{' again' if not c['new'] and c['read'] else ''} | {c['out']:,.0f} | {c['credits']:,.0f} | {c['credits'] / r['whole']:.0%} | " + " | ".join(fmt(z, k) for z in s) + " |")
        out.append("")
        for f in ("call by call.jsonl", "changes.txt"):
            g = os.path.join("cache", "talk short", v, a, f)
            if os.path.isfile(g) and os.path.getsize(g): shutil.copyfile(g, os.path.join(to, f"{a} {f}"))
    out += ["## Files here", "`plan.md`, `cut.md`; for each agent: `record`, `works` (its own list for a team), `steps.md` (piece by piece: what it saw before, what it made, what it changed), `kinds of work.md` (by its own record), `call by call.jsonl` (every call, joined to its message), `changes.txt` (every changed line). The code itself: `cache/talk short/" + v + "/maker/page`, every version of it in `maker/kept`; every picture it saw in `maker/looked`."]; safe.write_text(os.path.join(to, "works.md"), "\n".join(out) + "\n")
G = {"understand (style, order, talk, plan, footage)": ["learn the style and the shelf", "read the order and the talk", "read words and seconds", "look at the footage", "read the order and the plan"], "choose the passages": ["choose and try the cut"], "plan the rows": ["write the plan"], "speaker cut out": ["have the speaker cut out"], "stage (camera, light, blur, layers)": ["build the stage", "correct: stage"], "things drawn": ["draw the things", "correct: things"], "rows, letters, passages: first build": ["build the rows", "set the letters"], "look and judge": ["look and judge", "film the whole"], "rows and letters corrected after a look": ["correct: rows", "correct: letters"], "begin again after the note, read own code": ["read its own work again", "read the user's note and begin again"], "record and lists for the capture": ["keep the record", "answer and list the works"], "the long talk read again and again": ["carry the long talk along"]}
def share(v, L): return sum(R[v, a]["kinds"][q]["credits"] for a in ("editor", "maker") for q in L if q in R[v, a]["kinds"])
A, D = "two_astronauts", "daniel_speaks"; wa, wd = (sum(R[v, a]["whole"] for a in ("editor", "maker")) for v in (A, D)); rows = [(n, share(A, L), share(D, L)) for n, L in G.items()]
t = lambda v, a, q: R[v, a]["kinds"][q]
safe.write_text(os.path.join(HERE, "BOTH.md"), f"""# The kinds of work of both shorts side by side (one Editor and one Maker each, all Opus 5.6)

## Where the money went
| Kind | A, credits | A | B, credits | B |
|---|---|---|---|---|
""" + "\n".join(f"| {n} | {x:,.0f} | {x / wa:.0%} | {y:,.0f} | {y / wd:.0%} |" for n, x, y in sorted(rows, key=lambda r: -(r[1] + r[2]))) + f"""
| **All** | **{wa:,.0f}** | | **{wd:,.0f}** | |

Of it the user's one note: A {R[A, 'maker']['parts']['note']['credits']:,.0f}, B {R[D, 'maker']['parts']['note']['credits']:,.0f}. The whole of the choosing and planning (both Editors) is {R[A, 'editor']['whole'] / wa:.0%} and {R[D, 'editor']['whole'] / wd:.0%}: a cheap part, and the one that decides the film (writing the plan itself: 2%).

## What was the same in both
1. **The order of work**: words of the whole talk -> stills of the places considered -> cut tried 5 or 6 times -> ONE leading picture that only this talk has -> rows -> (yes) -> store and footage -> stage -> things -> ALL rows in one single message -> one still a row -> consecutive pictures at every entry and passage -> corrections in batches -> whole film -> largest faults -> whole film.
2. **One leading picture carries the film** (chair; cherry) and comes back changed at the end. It was found from words said in the talk ("we sat there", "flying together"; "cherries").
3. **A stage of its own first, then the rows.** Both wrote a stage (camera, layers, light, blur, paper, words on the voice) although the store has one; neither took the store's code for it, both used it as a model.
4. **Building is cheap, looking is dear**: the first version of all rows cost 7% and 4%; looking at it 22% and 17%, correcting rows and letters 10% and 9%.
5. **The same faults**: words where they cannot be read (patches, bare skin, the lower edge), blur with too few steps, something at the edge in a fast move, a thing across the face, a cut one picture late. Code did not report one of them.
6. **Each said "done" with its weak places named** and did not correct them until the user spoke; both notes were carried out fully at the first try.
7. **The record**: 9 entries each, although told to write one for each row. The app's own log is what counts.

## What was different
| | A | B |
|---|---|---|
| Things | drawn live in 3D by its stage (chair, table, ring, knot, map): 2 drawing calls | ray traced once with the store's tracer, then only shown: 20 drawing calls, 9 rounds before the first row |
| Money on things | {share(A, G['things drawn']):,.0f} | {share(D, G['things drawn']):,.0f} |
| Stage | {share(A, G['stage (camera, light, blur, layers)']):,.0f} (3D is dearer to build, then every new thing is nearly free) | {share(D, G['stage (camera, light, blur, layers)']):,.0f} (flat layers) |
| Pictures looked at | {t(A, 'maker', 'look and judge')['pictures']:.0f} (lying ones, larger) | {t(D, 'maker', 'look and judge')['pictures']:.0f} |
| Store taken | no file | the tracer |
| Joins in the talk | 6, hidden behind pictures and flashes | 12, one at nearly every row |
| Speaker | words beside her, name patch and station windows became pictures | his glance, wave, finger and laugh are answered by things |

## Time, and where the Makers waited
| | A | B |
|---|---|---|
| Editor | 4 min | 5 min |
| Maker until "done" | 52 min | 42 min |
| Maker, the note | 10 min | 24 min |
| Of this in tools | {sum(R[A, 'maker']['waited'].values()):.0f} min: film {R[A, 'maker']['waited']['film']}, cut-outs {R[A, 'maker']['waited']['cutout']}, looks {R[A, 'maker']['waited']['look']}, draw {R[A, 'maker']['waited']['draw']} | {sum(R[D, 'maker']['waited'].values()):.0f} min: film {R[D, 'maker']['waited']['film']}, draw {R[D, 'maker']['waited']['draw']}, cut-outs {R[D, 'maker']['waited']['cutout']}, looks {R[D, 'maker']['waited']['look']} |
| Waiting for the line of heavy work, not for work | about 12 min (four cut-outs of 2 to 4 min that need 1; one drawing 2.5 min) | about 10 min (one cut-out; two drawings of 4 min that need 10 s) |

The waits came from my first setting: the fine cut-out on the same processor threads and at the front of the line. Repaired at 18:49; since then the background work gives way. Filming the whole (2 to 4 minutes, 5 and 7 times) is real work.

## What this says for breaking it down (facts, not a design)
- Must see the whole: thought, cut, leading picture, rows; then stage and the passages between rows. Both Makers say so too.
- Can stand ready and not be made again: the stage (both are in the store now), words on the voice, framing, cut-outs, filming.
- Can be checked by code and was not: words against face, patch, logo and lower edge; a face that appears twice; blur steps against speed; cut on its exact picture; counting.
- The dear part, looking and correcting, is the same few faults again and again.
"""); print("written", round(wa), round(wd))
