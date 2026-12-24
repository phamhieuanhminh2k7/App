# How the growing-up test is done (the same in all three blocks)

You run ONE block: `draw/`, `place/` or `cut/`. Read `../BRIEF.md` first (binding), then this, then `common.py` (use it for every model call).
The question: a new agent's block starts as one Sonnet. After how many approved works may cheap Haiku tasks do it, part by part, and how does a program know?

## Words used here
- **Block**: one agent of the workflow. **Work**: what the block made for one video, approved.
- **Rows**: every work's result is a list of ROWS (one thing on screen / one placed effect / one cut), each a flat dict. All numbers a row holds are plain fields.
- **Part**: a group of fields of the rows that can be handed over by itself (timing, placing, choosing, drawing...). Your parts are named below.
- **Hidden taste**: `taste.md` in your folder: 8 to 10 likes of ONE invented client, each visible in the result (stills or text), at least 4 of them things
  a good worker would NOT do by himself, at least one per part. The Sonnet that makes the works never sees it, nor does Haiku. Only the Opus judge does (STAND-IN for
  the client). That is the only way to see whether the block LEARNS.
- **Store**: what the block keeps from approved works: `library` (pieces with cards), `rules` (from notes; with a code check where possible), `examples` (input and approved rows).

## Steps
1. `inputs.json`: 10 video inputs in one consistent style as one client would bring, plus 3 more for the drift (step 6). Scripts or moments are yours, varied. Commit to them before any run.
2. **The approved works, in order 1 to 10**: Sonnet alone, one call where possible (it is shown the rules and the library/cards kept so far, as it would be in the app, and code's faults
   once). Code checks. The Opus judge sees the result with the taste and answers approve or at most 3 notes in a user's loose words, each naming its row or moment. Sonnet applies notes
   (the cheaper of: rewrite, or a changed row). At most 2 rounds, then approved as it stands. Write every work to `works/<n>.json` in the form below. Record dollars and seconds, notes per work.
3. **The taking** after each work: pieces to the library with cards; each note to {part, rule, check} by one Haiku call; the example.
   Try 2 or 3 forms of the card and measure which lets Haiku CHOOSE the right piece later (right = the approved work's choice, or an "none fits, draw new" that is true).
4. **The curve.** With the first k works in the store, k = 1, 2, 3, 5, 8: hold back the works k+1, k+2 and always also work 10, make each of them the cheap way 4 times (12 runs a point).
   (k = 0 too, if it costs you no extra code.) Three things at every point:
   a. **Each part alone** (Haiku does this part, every other part is taken from the approved work): code comparison of its fields with the approved ones + the rules' checks + first-try-valid.
   b. **The whole cheap way** (all parts by Haiku; a piece the library lacks is drawn by Haiku, and as a second variant by Sonnet): code comparison, then `judge_pair` blind against the approved one.
   c. **The yardstick: Sonnet again** on the same held-back input with the same store (2 or 3 times a point). Two good workers never choose alike; Haiku has to be as near to the approved
      work as a second Sonnet is, not 100%. The judge judges Sonnet's second try against the approved one too.
   Write every run as one line to `curve.jsonl`: {"k", "held", "run", "who": "haiku"|"sonnet"|"mix", "part": "timing"|...|"whole", "agree": 0..1, "rules_broken": n, "valid_first": bool,
   "coverage": 0..1 or null, "verdict": "better"|"level"|"worse"|null, "approve": bool|null, "broken": [...], "dollars", "seconds"}.
   The part "alone" is judged by `judge_pair` too where it can be seen (at least 6 of the 12 runs a point).
5. **Which likes were learned**: per taste line, from which work on do the notes / rules hold it, and does Haiku keep it.
6. **Drift.** The client changes his style from video 9 on (3 inputs `drift 1..3`, with a changed taste `taste drift.md`: new sorts of pieces / moments and one like turned round).
   Store = works 1 to 8. The cheap way makes each drift input BEFORE anybody says so: does coverage or a rule or the judge see it, in which part? Then the approved drift works are made by
   Sonnet, only the parts that failed; after each, is the block back? Record what it cost. Lines to `drift.jsonl`, same form plus "stage".
7. `RESULT.md` in your folder: at most 90 lines, plain words, tables: price and time of the works one by one; the curve per part (haiku against sonnet's second try); what a card must hold;
   the drift; what surprised you; what is not proven. Plus `sheet.png` (approved beside cheap at k = 1, 3, 8) where there is something to see.

## A work's form (`works/<n>.json`)
{"id": "3", "input": {...}, "rows": [{"id": "a", ...fields...}], "pieces": [{"id": "jar", "card": {...}, "file": "pieces/jar.js", "new": true}],
 "notes": [{"text": "the user's words", "row": "a"|null, "part": "placing", "rule": "one general sentence", "check": {...}|null, "round": 1}], "dollars": 0.31, "seconds": 80, "standin": true, "who": "sonnet"}

## A rule's check (a closed form, so one program runs all of them on rows)
{"field": "size", "op": "min"|"max"|"in"|"not_in"|"equals", "value": ..., "where": {"kind": "chart"}|null}   on every row (that matches `where`)
{"count": "rows"|"distinct:<field>", "op": "min"|"max", "value": n, "where": ...}                             on the whole list
{"gap": ["from", "to"], "op": "min"|"max", "value": seconds}                                                  between a row's end and the next one's beginning
{"length": ["from", "to"], "op": "min"|"max", "value": seconds, "where": ...}                                  of a row
{"first"|"last": "<field>", "op": ..., "value": ...}                                                           of the first / last row
What none of these can say stays a rule in words (check null) that the worker reads.
The module `engine/block_grow.py` (mine) runs them: `run_check(check, rows) -> [faults]`; it will exist about 02:00, till then write your own in ten lines.

## The parts of each block
| block | the job | parts (fields) |
|---|---|---|
| draw | the pictures of a silent 25 to 30 s vertical explainer (script about 70 words, words timed by `times()`), one client (e.g. a money channel) whose subjects come back in other words | choosing (piece: an id from the library or "new"), inputs (the piece's own props), timing (word on which it comes, each state's word, word it leaves), placing (x, y, w, h), drawing (code of a new piece) |
| place | effects, objects, marks, transitions and sounds from `resources/cards/*.json` laid on the moments of a 40 s script, one client | moments (which words get something), choosing (card id), timing (from, to in words or seconds), placing (place, size) |
| cut | a 35 to 50 s short out of a long transcript (about 4,000 to 6,000 words with sentence numbers and seconds), one client (one podcast) | moment (which story), sentences (which of its sentences stay), order (what comes first: the hook), edges (from, to of every piece) |

## Limits
- Hard end 04:15; your RESULT.md must be readable from 02:45 on and final at 03:55. Steps 1 to 3 done by about 02:20. If time runs short: fewer k (1, 3, 8), never fewer runs a point.
- 8 model calls at once at most (other leads work on this PC). Budget: about 25 dollars at API prices a block. Opus only as judge.
- Write only in your own folder. Never a full path. No commit. Nothing is heard: sounds are only NAMED in rows, never made, never played.
- Stills: one hidden Chrome at a time, closed after. Measure free RAM first (stay under 80% used).
- Every number in RESULT.md must come from a file in your folder. If a result is bad, write it as it is. Look at some stills YOURSELF before you say anything about looks.
