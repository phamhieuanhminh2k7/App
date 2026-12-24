# Words on screen as a real project of the app, and who should orchestrate (24 December)

1. It runs in the app, in a test copy: Haiku workers, their reviewers, code, a film with your voice take. Ten runs, all finished.
2. `video a.mp4` to `video d.mp4`: you watched them: **"all videos feel like the same to me. I think it is a good sign"**.
3. So on this consistent kind the orchestrator made no difference you can see. That is the only judgement by eyes there is.
4. Cheapest: Sonnet with the skill, 9 cents. Opus with a short order and no skill, 12. Opus with the skill, 15.
5. Every "pass some of it up to Opus" design cost MORE than Opus doing all of it: 20 to 22 cents against 15.
6. Why: Opus read the long skill again for a few lines. The same question without it (outside the app): 1.5 cents, not 8.4.
7. So Opus is not mainly dear because it writes: in a short call about 85% of its bill is what it READS.
8. Your two designs: one Sonnet that passes up (h) and the router (g) end the same as run (21 and 22 cents); neither won.
9. Your frame, kept: this is only for consistent work. A new or uneven kind goes to Opus, all of it.
10. The reviewer that let "thick" twice through could not have seen it: no table holds it. Code sees it now.
11. The layout you liked (B) itself shows the same word twice about 22 times a video (a drawing's name plus the line).
12. Nobody has listened to anything; I judged stills only.

## The workflow as it stands in the app (project "Words Night a" in `cache\words night\app`)
| agent (kind) | what it does |
|---|---|
| Cuts into units (code) | script and word seconds to numbered units |
| Orchestrator (one model) | plans moments and which agent works where; code check `n_plan`, one retry |
| Sorts the orders (code) | one order per called agent; an agent nobody calls gets "none" and is passed over, free |
| Reader, Motion (crews of 2 Haiku) | key word and loudness; how a phrase arrives and acts |
| Layout, Colour, Shapes (one Haiku each) | lines; ground colour; a figure |
| Picture timer, dresser, placer (one Haiku each) | the drawing's words and moments; its names; a word into the drawing |
| six Reviewers (one Haiku each) | hold tables against the orchestrator's lines, send back |
| Code checks the tables (code, sends back) | names a fault, at most two rounds |
| Builds the screens (code) | score; words on words, same word twice, leftovers, with repairs |
| Makes the film (code) | through the PC's one lock, ffmpeg with 6 threads |

The picture chooser is the orchestrator and the drawer is B's library of 12 drawings (drawn once). The placer's choices are
only written down: B's drawings declare no place for a spoken word, and taking one out of the text broke sentences
("you read until the blur"). C's one object living through the film is not in it: every drawing lives on one screen.
New: `engine\flow_tools_night.py` and its one import line in `engine\flow_tools.py`. No gates.

## Ten orchestrators, same script, same workers (46 s video; 1000 credits = 1 dollar)
`four orchestrators.png` has all ten as rows of 8 stills at the same seconds. Workers are in "all".
| row | who plans | seats: credits | all | a video minute | model time |
|---|---|---|---|---|---|
| a | Opus with the skill | Opus 130 | **149** | 194 | ~61 s |
| b | Opus, short order, no skill | Opus 92 | **120** | 156 | ~90 s |
| c | Sonnet with the skill | Sonnet 74 | **90** | 117 | ~66 s |
| d | Sonnet, skill and a sheet from Opus | Sonnet 83 (+58 once) | **105** | 137 | ~64 s |
| e | Sonnet plans, Opus checks every moment | 79 + Opus 118 | 217 | 282 | 97 s |
| f | Opus first takes its kinds, Sonnet rest | Opus 101 + 85 | 222 | 289 | 108 s |
| g | Router with abilities sheet, 3 seats | 20 + 77 + Opus 84 | 214 | 278 | 102 s |
| g2 | Router, own judgement | 15 + 87 + Opus 80 | 197 | 256 | 77 s |
| h | One Sonnet passes up, with sheet | 90 + Opus 110 | 224 | 291 | 94 s |
| h2 | One Sonnet passes up, own judgement | 82 + Opus 0 | 107 | 139 | 82 s |

The film adds 60 to 80 s (a to d), plus waiting for the lock. b took longer only in its workers (more sent back).
What differs in the picture: colour sets, which moments get a drawing, what stands on it. Faults by code left in a video:
b has two words below the picture on one screen, d one. Film measured: two empty frames at 19.6 s.

## Where Opus did better than Sonnet, decision by decision
Plans of a and c side by side (`compare.py`); the judgement of "better" is mine. Full counts: `abilities.md`.
| kind of decision | same / Opus / Sonnet better |
|---|---|
| where a moment ends | 17 same cuts of 22; of 3 differing places 1 / 1 / 1 |
| the word that carries it | 18 / 3 / 0 (Ebbinghaus, "No", coming) |
| which drawing | 17 / 1 / 1 |
| a line that turns on one word (the end strike) | Sonnet 1 clear error of about 6 |
| colour and the look coming back | 0 / 0 / 1 |
| handover and rhythm | Sonnet 17 of 22 "calm", Opus 9; the drawing code never reads it |

How many of those four decisions (three key words, one strike) each row's final plan had: a 4, b 3, c 0, d 1, e 0, f 4,
g 3 (Opus itself answered "next"), g2 1, h 4, h2 4. Decisions Opus was sent: e all 22 moments (rewrote 8, no key word,
and left the strike wrong), f 15, g 5, g2 1 (kept a wrong strike), h 4, h2 none.
**Chance is large.** h2 passed nothing up and still had all four: over four Sonnet plans each decision was right only 1
or 2 times in 4, against Opus's 2 of 2. One plan a row is not enough to rank rows e to h.

## Your questions
- **Can Sonnet orchestrate a consistent kind?** By your eyes, yes. By mine too, with one thing to watch: it misses the
  carrying word and an ending detail more often than Opus. Those are cheap to catch by code (a name or a "no" in the
  phrase; the strike on the drawing's second word), which costs nothing.
- **Which of your two designs won?** As run, g (router) 214 and h (one Sonnet) 224: h kept 4 of 4, g 3 of 4: a tie.
  With Opus asked without the skill (measured once: 15 instead of 84 credits) they would be about 145 and 130, so h, by
  about 15. Still no better than Opus alone with the short order (120) and dearer than Sonnet alone (90).
- **Does Sonnet know its limits?** No. On its own judgement it passed up nothing (h2) or one thing (g2), and not the
  ones Opus did better. With the sheet it passed up the right kinds.
- **Is "pass 90% down to Sonnet" worth it?** Not at this size. Sonnet writes as much as Opus or more (4,000 tokens against
  3,300 in a and c), so it saves little: 74 against 92 for Opus with a short order. It pays where Opus's share is read
  once and the answer is long: longer videos (not measured).
- **Flags that need no Opus:** two cheap plans disagreeing found all three Opus wins with no false alarm (c against h2,
  one pair; c against d found one), but two cheap plans cost more than one Opus plan, so no. An abstract word with no
  thing to show: none of Opus's wins was of that sort (a name, a denial, an ending). A reviewer failing twice: it cannot
  find a wrong PLAN, the reviewers hold the workers against the plan. Code rules on the words can, free.
- **What "consistent" must mean.** Not measured. My guess: the kind has a written sheet, five videos you accepted, and in
  the last three an Opus check would have changed nothing you would notice. The sheet written from one video (d) fixed
  the strike and no key word.

## The reviewer that failed
A Haiku reviewer reads the order and one worker's table. A word twice on screen comes from two tables together (a
drawing's name and the text line) or from timing (the screen before has not left). Neither is in what it reads, and no
reading of a table shows a frame. What can: code. `flow_tools_night.py` draws every second frame without ink, records
every word and label drawn, and flags the same word at two places and words of the phrase before after the new one is
heard. It repairs by a cut or by dropping the drawing's name. First builds had 21 to 33 such places a video; after repair
none, except one "37" in b (a number on a block beside the big number). Not covered: words drawn letter by letter, and
numbers written differently ("37%" and "37").

## Inside the app against outside
Outside (the three cuts): 13 to 19 cents a video minute. Inside: 12 (c) to 19 (a). The same, in other places:
- a Haiku call reads about 2,250 tokens (0.08 cents), about 1,000 more than the text sent; not the 43,000 of the plain way;
- ten workers and six reviewers against B's six tasks; send-backs; all Haiku together 1.6 to 2.8 cents against 1.2;
- every one-answer call pays to write a cache that is never read again; thinking cannot be switched off.

## The app's limits
| the workflow needed | what the engine did | what I did instead | repair |
|---|---|---|---|
| an agent works only when the orchestrator names it | every box runs every video | code writes "none" into its order; a step is passed over only when ALL it reads is "none" | small: a "call only if named" mark |
| passed-over agents shown as such | they show as done, nothing tells them apart | nothing | small |
| one agent called for several moments | one step per video | one call holding all its moments | medium |
| a catalogue of 50 agents, 90% unused | each needs its box, order, table, reviewer on the drawing (33 resources for 10 workers) | built them all | large: a shelf of agents outside the drawing |
| neighbours fixed to one handover state | no such thing; the plan's "handover" lines go nowhere | nothing | medium |
| a reviewer inside the agent | a box of its own with a line back | six boxes | medium |
| a reviewer that stays silent on no fault | it sent back "no failure here" and cost a redo | left it | small |
| code names a fault, two retries | a check on an agent retries once; on a crew it only tells | a code tool with `finds: send_back` (two rounds work) | small: the same for checks |
| one answer, no tools, for a small worker | done well | - | none |
| no cache cost on a single answer | writes the cache every call: most of a short Opus call | nothing | small, saves most |
| a short order for a second call of the strong model | each agent carries its whole text | tried outside the app | none, a way of writing |
| the same text for a crew | paid again by every member | crews only for two tasks | medium |
| ask a stronger model in the middle of an answer | an agent asks only the maker of what it reads | flags in the plan, a second step | medium |
| small workers that never ask you | a Haiku worker asked you about "zoom" and guessed | left it | small: a switch per agent |
| a decision the code cannot use | "No" refused as a key word; handover ignored | noted | small (the drawing code) |
| something made once a project (the sheet) | no such step | Opus outside the app, 58 credits | medium |
| your note on the video finds its worker | refused on the video and the score: "write it on the thing it is about"; you pick the table yourself | tried free with stand-ins | medium: a map from a second to the worker |
| a note with no gates | the noted table still waits for your approval | approved by script | small |
| a new code tool | needs a file in `engine\` | the one new file | medium |
| what the pages show meanwhile | not looked at: I watched through the app's routes only | - | unknown |

## Not proven, and what it cost
One script, one plan per row. Stills only; nobody watched rows e to h move; no sound was checked. The model names are the
app's short names (opus, sonnet, haiku). Making all rows cost about 1.75 dollars of model calls; my own work as lead is
not in any price and was many times that. Free checks: `check_all.py flow`: `test_flow.py` 264 passed, 1 skipped
(no voice takes on this PC); `test_flowpages.mjs` 339 passed, 1 failed ("only the two models are offered": a check of the
pages, which I did not touch; the engine offered Haiku before tonight).

Run again: `python "research/night of roles/in the app/run_in_app.py" rehearse | real a ... h2 | again a`;
sheets: `stills.py out.png a b c d`. Tables and plans of every row: `runs\<row>\`.
