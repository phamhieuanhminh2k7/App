# The four skills brought up to the night's findings (24 December 2026)

## For all four
- One name per seat: designer, leader (skill `orchestrator`), drawer (skill `drawer`), worker, reviewer, carried thing, code, the floor's tools. A note goes to `fix-note`.
- Each opens with two lines saying which skill takes over.
- One plan form (designer section 5, orchestrator section 6), one piece form (the floor's), one design form (`design.json`).
- History moved to a `NOTES.md` beside each skill.
- Lengths now: designer 191, orchestrator 134, role-workflow 178, words-on-screen 83 (plus `SCORE.md` 60).

## designer
Added (from `design to film`): `design.json` with a filled example (a made-up knot kind), field types, facts, checks in fixed forms, closed state names, targets as ids, the floor's tools, one plan form, pieces in one Sonnet call with their price. From `the stage`: size, fill and stillness numbers; what a piece reports. From `the drawer`: the drawing seat. From `example kind` and `in the app`: where a Sonnet leader is weaker. From `words D carried` and the owner: the carried thing.
Changed (each keeps a "believed before" line or a line in NOTES): no general tools existed (the floor ran two designs); a piece was `draw(t, box, settings, anchors)`; the handover was always leader-written data.
`check_design.py`: now also checks `design.json` and that catalogue states are short names.

## orchestrator
Added: frame fill, stillness, clearing and type size rules (`the stage`); named states; the one plan form and ids (`design to film`); the carried thing first, with the owner's "the best version so far" (`words D carried`); the owner's two quotes; named things and number/"not" sentences (`example kind`, `in the app`); drawer and fix-note pointers.
Changed: `P <look>` + `agent first last` to the one form; "yesterday's still looked better" taken out; the sheet is 20 to 35 rules, never over 50, written by the designer first; a cheaper leader gets the sheet instead of the skill.
Removed to NOTES: the price section (for builders, paid on every video) and the two-model design table. The skill keeps their conclusion in three sentences.

## role-workflow
Added: flat answer fields and code taking a word for a number (`design to film`); "also later than" and "step by step" refused (`words C`); reviewer blind to time (`words A`, OVERALL DESIGN); frame numbers (`the stage`); short order for a second strong call (`in the app`); several Haiku or one is unsettled.
Changed: "you are the designer" (clashed with the designer seat) to "you hold one job"; a new drawing: Haiku no longer places parts (`the drawer`: good 1 of 13); words videos point to `words-on-screen`; the user-change section points to `fix-note`.
Removed to NOTES: drawing code by nine small roles (never seen on screen).

## words-on-screen
Now describes the workflow: the agents with general names and small tasks (`words B layers`, `words C from yesterday/DETACHED.md`, `words D carried`, `in the app`, `the drawer`), the carried thing, the pictures that act, the orders workers got wrong without, the checks, where the code lies, price. The by-hand score format moved to `SCORE.md`.
Changed: "the words are the picture, simple shapes only" to words plus acting pictures (owner's judgement). Drawn little figures stay forbidden in the score.

## Designs against the new check: 0 of 8 pass
| design | design.json | states in the catalogue | flow.json |
|---|---|---|---|
| trials A, C | none | short names (not held against a list) | app takes it |
| trial B | none | 1 sentence | refused: one id used twice |
| trials D, E, F | none | 4, 1 and 8 sentences | app takes it |
| hand-written data | no `states`, `facts`, `checks` | short names | none |
| hand-written map | also no `captions`, `least_letter` | 7 sentences | none |
The filled example in the skill passes. The six trials were made before the form existed, so this says the form is new, not that they are bad.

## Left out, and why
- Fix rules 18 to 22 of `the stage`: `fix-note` covers them.
- Floor changes, tool sizes and the app's missing parts: for whoever builds the engine, not for a model at work.
- `objects 2`, `tools for the speaker`: not in the reports named for these skills; only the outlines in OVERALL DESIGN were read.
- `words A orchestrator`, `words B` rule sheets: taken only through the other reports.
- `drawer 2`: not read.
- `.claude/skills/drawer/SKILL.md` was not there yet when this was written; the four skills point to it by name.

## The lines I trust least
- The stage's numbers (13% and 30% filled, 55 px, 3 s and 4 s): one lead's starting values, stills only, the owner has judged none.
- `states`, `facts`, `checks` in `design.json`, and the check forms: no tool reads or runs them yet. I replaced "between word a and b" with "when call:Ability" myself.
- "Sonnet is weaker at X": one judge, small counts, one or two scripts.
- "CONSISTENT" means five accepted videos: a guess carried over.
- "The best version so far" is taken as his word on the carried-thing version as the task gave it; OVERALL DESIGN, written earlier that night, had no word of his on it.
- Words videos: "9 to 19 cents a video minute" is read across three leads' different builds.
- None of the four rewritten skills has been given to a fresh model and tried.
