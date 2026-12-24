# The whole workflow with groups of cheap agents: a 60 s explainer, "why a bank run happens" (24 December 2026)

Order in `ORDER.md`, checks in `check.mjs`, organisations in `runner.py`, each run's `RUN.md`. Models only through `tools/role_run.py`.
Nothing was rendered, watched or heard. The picture was stepped through on a pretend canvas. Dollars are API prices as the program reports them.

## The runs
- A: one Sonnet, one call per job (script, narrator marks, picture, subtitles, sound), no roles.
- B: Haiku roles (idea, lines, pace, pauses, stress, event list, bank, people, money, labels, subtitle pieces, emphasis, music, sounds), a Sonnet manager per job, a Sonnet manager of the whole.
- C: as B, job managers Haiku. D: as C, no job managers; code joins and checks, the manager of the whole reads a summary made by code.
- E (mine): Sonnet writes the script and the picture plan (colours, places, events, and until which line each thing stays); Haiku marks and draws; CODE shows and hides every drawn thing, sets the pauses and cuts the subtitles.

| run | calls | $ making | min | faults left | faults, all checks* | judge** | $ fix line / colour / pace | s fix line / colour / pace*** | $ per minute |
|---|---|---|---|---|---|---|---|---|---|
| A  | 9  | 0.507 | 7.4 | 0 | 3 | 8 | 0.156 / 0.105 / 0.050 | 122 / 113 / 50 | 0.51 |
| B1 | 37 | 0.153 | 5.2 | 2 | 7 | 6 | 0.005 / 0 / 0.0002 | 109 / 63 / 49 | 0.15 |
| B2 | 43 | 0.153 | 7.1 | 2 | 2 | 5 | 0.009 / 0 / 0.0002 | 135 / 23 / 39 | 0.15 |
| C1 | 34 | 0.078 | 7.0 | 0 | 5 | 6 | 0.005 / 0 / 0.0002 | 148 / 35 / 46 | 0.08 |
| C2 | 39 | 0.067 | 6.9 | 3 | 8 | 6 | 0.006 / 0 / 0.0004 | 108 / 24 / 29 | 0.07 |
| D1 | 24 | 0.066 | 5.0 | 2 | 5 | 6 | 0.010 / 0 / 0.0002 | 163 / 62 / 48 | 0.07 |
| D2 | 21 | 0.067 | 6.0 | 0 | 0 | 6 | 0.006 / 0 / 0.0002 | 105 / 26 / 41 | 0.07 |
| E1 | 22 | 0.109 | 5.7 | 2 | 2 | 6 | 0.016 / 0 / 0.0002 | 147 / 19 / 34 | 0.11 |
| E2 | 17 | 0.108 | 5.3 | 0 | 0 | 6 | 0.004 / 0 / 0.0004 | 101 / 28 / 15 | 0.11 |

\* Two checks were added after A to D showed a hole (a text call with its words in the wrong place; a thing drawn under 150 points). E ran with them.
\** A Sonnet "manager of the whole" scoring 1 to 10 from the code summary, not from a picture. It judged Sonnet's own work highest; that can be self-liking.
\*** Clock time, mostly the code check stepping the 60 s (15 to 30 s each pass on this PC). Model time alone: line fix 59 to 123 s, pace fix 2 to 4 s (A: 16 s).

## Three findings
1. **The price goal is met with room.** A whole minute costs $0.07 to $0.15 with Haiku roles, $0.51 with Sonnet alone; a line fix under 2 cents. Not counted: the voice, the render.
2. **Haiku roles pass the code checks but draw weakly.** The judge gave every Haiku picture 5 or 6 and Sonnet's 8: tiny things (a 16 x 33 point crack for "the bank fails"), labels piling up, a queue squeezed into a strip. Checks count faults; they do not see weak drawing. More managers did not help: B paid $0.08 more than D and was no better. Two runs each: a small sample.
3. **A fix is cheap because of the form of the files, not because of a manager.** Events tied to a word of a line, colours in one sheet, seconds made by code: the colour fix cost nothing in all 8 role runs, and the pace fix moved 73 to 138 words with one tiny Haiku call. No event left its word.

## The fixes, measured apart
- **One line changed** ("The third sentence should say ..."). Code named: stress and emphasis if the word is gone, the subtitle pieces of line 3, the events of line 3, then the drawers that own a changed event. Kept by code: all other lines, the marks, music, sounds (they move with their events). Some named drawers answered UNCHANGED, so code names "who must look", not "who will change". The picture's new meaning cannot be checked by code.
  New faults left: A 0, B1 0, B2 1, C1 0, C2 2, D1 0, D2 1, E1 8, E2 1. E1: a drawer rewrote its whole file and broke its layout. B2 and E2: the new sentence is longer and the video runs 63 s; code must tell the user, not squeeze. (In E the runner also let a model touch the pauses that code should own: a fault of my runner.)
- **Bank red, not blue.** Code edited the sheet: bank red in all 8 role runs, $0. But in 6 of 9 runs some other thing was drawn with the bank's colour (the central bank, a house) and turned red too. Code lists them; "one colour name, two things" needs its own names. A's one extra call cost $0.105.
- **Slower in the middle.** Haiku's pace role changed the middle lines and let the video grow to 61.5 to 63.7 s; Sonnet (A) kept 60.8 s. Words, events, subtitles and sounds moved by code. Music still covered it.

## Haiku's faults as types (one real example each)
- Arguments in the wrong order, silently nothing: `g.text(0, 0, "RUMOUR", ...)` (B1). Three repairs failed because the message said only "never drawn"; the Sonnet manager said the same. A check that names the cause fixes this.
- Tiny drawing: C1 money at 50 to 90 points. Named colour borrowed: the business building drawn in the bank's blue (D1).
- Things never removed: old labels under new ones (B2). A group never drawn: "people" (C2).
- Arithmetic of pauses: "lengths add up to" failed at first in B1, B2, C2, D1, D2 and needed a retry. Code should set pauses (E does).
- A whole-file repair that breaks what was right (E1 line fix).

## The manager of the whole
- Really needed twice: the shared sheet before the drawers (about 2,000 tokens in, $0.011 to 0.018) and one look at the end (4,000 to 4,600 tokens of code summary, about $0.01 to 0.015). It never read a role file.
- Its look found what code did not: the weak climax, piled labels, a garbled last line, an unseen payoff. Its ordered repair often did not help, and twice was undone because faults rose (C1 money three times larger; D2 last line).
- Job managers: not needed. In D code routed every fault and nothing was lost. But their test was spoilt in one place: my runner showed them only the first 2,500 letters of each file, so three of them (C1, C2, B2) reported the event list as "cut off" and ordered it rewritten; the lists were complete. It is also a lesson: a manager believes what the summary shows.
- **Where a Sonnet manager decided wrongly:** B1 told the labels role to draw what it had already written wrongly (it cannot see code); C1 asked for a change Haiku could not make without new faults; B2's direction manager asked for pauses of 0 s, below the code's limit it had not been told. None of these needs Opus: they need a better summary (the cause, the limits). Opus was not called and no test showed a need for it. Whether an Opus judge would see more than this Sonnet judge is not tested.

## Music and sounds
The app's database holds **0 music cards and 2 sounds** (pencil, camera shutter). `shelf.json` adds 6 music and 8 sound cards marked STAND-IN (no files). So only the choosing by card and the seconds were tested; with the real database the video has no music.
Subtitles by a model is wasted work: code cut them in E with no fault.

## Organisation for the next test
Roles only where a thing is separate and lasts the whole video (bank, people, money). Drop the labels role and give each label to the drawer of its event, or give labels to code (words and seconds are data). Code: clock, pauses, subtitles, sound seconds, the time each thing is on screen, colour edits. Give the drawing to Sonnet where the judge matters, or give each Haiku drawer a kit of ready large things (bank, person, coin stack) so that it places rather than draws. That last is a guess, not tested.

## What the app's engine needs for this
1. A step that is a group: several roles with one file each, run side by side in stages.
2. Code steps between them: join, check, name the role, repair, at most twice.
3. Model-free makers: word seconds, pauses, subtitles, sound seconds.
4. Files made of small entries with ids (line, event, card) so a fix changes one entry and code merges it.
5. Each entry says what it hangs on (line and word); code works out who must look, and a role may answer "unchanged".
6. A shared settings sheet (colours, places) that a note can change with no model, plus the list of what else took that colour.
7. A change is kept only if the checks find no more faults than before; otherwise the old version returns.
8. The manager reads a short summary made by code, with the limits code uses.
9. Price and time per role in the run's record; a warning when a fix makes the video longer.
10. A fast check: stepping the whole picture is the slowest part of a fix.

## Measured and guessed
Measured: calls, dollars, seconds, faults by code, what changed in each fix. Read, not measured: the judge's verdicts and scores. Guessed: how it looks and sounds; nothing was watched. The fact check is by key words and can be wrong (after a line change it reported later facts as missing).
