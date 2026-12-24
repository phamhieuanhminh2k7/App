# The stage: the faults that lie between the seats (24 December 2026, night)

1. One checking tool, no model: it reads what is on screen ten times a second and names 11 fault types with their seconds.
2. It ran on 14 results from 8 leads: three word-video ways, the drawer, the carried thing, the example kind, Among Us, the app's own.
3. Most found: the same word twice (43, of which 23 are Among Us name tags, so about 20), bare frame (36), words out of step (35), a lone little word (29).
4. It saw what eyes saw: the jar that empties on "fill it", the still snowball, lone words, the tiny "20%", the jar lost by a "stay longer" fix.
5. It saw what nobody reported: a drawing's label saying the word the line says (PAPER, BUILDING, MEMORY, EXAM; checked on stills).
6. It missed: an ice cube that looks still while it drips, a wrong colour, a picture that is weak or says nothing.
7. Code repairs some by itself (`before after.png`): A v2 15 of 18 faults gone, the loan video 9 of 17 (2 more only look gone), the Sonnet video 7 of 15 (by the tool's count).
8. Code cannot repair bare moments while words are still arriving, wrong states, a still drawing: those go back to a seat with one line.
9. A fix can now be compared before and after: of 7 fixes of tonight 4 changed only what was asked, 2 spilled, 1 cannot be judged.
10. Stills and counts only. Nobody watched a repaired video move; no video was rendered; you have judged nothing.

## The smallest common thing: the TRACE
Ten pictures a second, each with: the words on screen (text, box, spoken word number, how much can be seen, colour),
the drawing's box and fingerprint, named states, and from the pixels the share used and the share changed.
No piece was changed. Three thin hooks write it:
| surface | hook | works on | cannot say |
|---|---|---|---|
| the words tool (Python) | `trace_words.py`, at the drawing surface | A, B, C, drawer, D | words a piece letters as shapes (C: 'TWO') |
| any canvas page | `stage_page.mjs`, at `fillText` in a hidden browser | example kind, Among Us | things over words, spoken word number |
| any finished film | `video_trace.py`, pixels only | the app's videos | anything about words: only EMPTY, STILL, BLANK |

## Counts (14 results)
| result | lead | s | EMPTY | LONE | STILL | TIMING | DOUBLE | LEFTOVER | BLANK | STATE | TINY | OVER | CUT |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A v1 (words only) | words A | 47 | 7 | 1 | 0 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| A v2 | words A | 47 | 2 | 0 | 0 | 3 | 9 | 1 | 0 | 0 | 2 | 0 | 1 |
| A second (Sonnet) | words A | 36 | 5 | 5 | 0 | 2 | 0 | 2 | 0 | 0 | 1 | 0 | 0 |
| B v2 | words B | 46 | 1 | 0 | 0 | 3 | 6 | 0 | 0 | 0 | 4 | 0 | 0 |
| B second | words B | 32 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C v2 | words C | 47 | 2 | 0 | 0 | 3 | 2 | 0 | 0 | 0 | 2 | 0 | 2 |
| drawer bees | drawer | 31 | 0 | 7 | 0 | 3 | 0 | 0 | 0 | 8 | 0 | 0 | 0 |
| drawer loan | drawer | 32 | 3 | 5 | 2 | 3 | 0 | 0 | 0 | 3 | 1 | 0 | 0 |
| drawer forget | drawer | 32 | 3 | 8 | 0 | 5 | 0 | 0 | 0 | 7 | 0 | 0 | 0 |
| D y1 | words D | 47 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 5 | 1 | 0 |
| example kind v1 | example kind | 49 | 1 | 3 | 0 | 9 | 2 | 0 | 0 | 0 | 2 | 4 | 0 |
| among us 1.2 | among us wave 2 | 60 | 1 | 0 | 1 | 0 | 23 | 0 | 0 | 0 | 1 | 7 | 3 |
| in app a (Opus) | in the app | 46 | 5 | - | 0 | - | - | - | 0 | 0 | - | - | - |
| in app c (Sonnet) | in the app | 46 | 5 | - | 0 | - | - | - | 0 | 0 | - | - | - |
| **all** | | | 36 | 29 | 3 | 35 | 43 | 4 | 0 | 18 | 18 | 12 | 6 |
| seconds | | | 65 | 9 | 13 | 24 | 136 | 1 | 0 | 9 | 99 | 7 | 6 |
| results with it | | | 12 | 6 | 2 | 10 | 6 | 3 | 0 | 3 | 8 | 3 | 3 |

## Against eyes
- Agrees: jar state; snowball still 18.8 to 24.2 s; drawer lone "THEN", "BUT"; words leaving early in `forget` (5 found, 3 reported);
  tiny "20%"; bare upper half of the loan video; words A's leftovers.
- The two "thick" words: the saved build no longer has them (the lead repaired it). Proven only on a made-up trace (`test_stage.py`, 16 of 16).
- Noise, not faults: Among Us name tag plus line (DOUBLE 23); its names cut while the camera moves (CUT 3); the example kind's
  stand-in labels "face box" (TINY, OVER); dim preview words and cards that show a number early (some TIMING);
  "brief state" includes states passed quickly on purpose (STATE is the loosest check).
- Missed: looks still but changes a little (ice); colour; meaning; a doubled thing that is not text; pipes left behind.

## Repairs by code (`repairs.py`, run on A v2, A second by Sonnet, drawer loan)
| video | before | after |
|---|---|---|
| A v2 | EMPTY 2, TIMING 3, DOUBLE 9, LEFTOVER 1, TINY 2, CUT 1 | EMPTY 2, CUT 1 |
| A second | EMPTY 5, LONE 5, TIMING 2, LEFTOVER 2, TINY 1 | EMPTY 5, TIMING 3 |
| drawer loan | EMPTY 3, LONE 5, STILL 2, TIMING 3, STATE 3, TINY 1 | EMPTY 3, STATE 3 |
What it does: a label that repeats the line is dropped; a leftover's join becomes a cut; the second word comes with a lone
first one; a screen is held until its last word was seen 0.5 s; small words grow to 55 px; a screen with much bare room is
scaled up into the safe zone (at most 1.45 times, gliding between screens); a blank picture holds the one before.
Price: nothing in models. A dropped label can leave a drawing unnamed (the sheet of paper is blank now).
STILL went from the loan video partly because the scaled screens now glide: the drawing moves, but nothing new happens. Do not count that as repaired.

## What code cannot repair: who gets it back, in what words (one retry; a named fault took Haiku from 56% to 95%)
| fault | seat | words sent back |
|---|---|---|
| EMPTY (time) | the layout or typesetter worker | "From <a> to <b> s only <n>% of the frame is used. Show the phrase's words together, larger, or ask for a picture." |
| EMPTY (place) | the orchestrator's plan (picture place) | "The <top/bottom> of the frame is bare from <a> to <b> s. Choose another place for the drawing or a bigger one." |
| STILL | the orchestrator | "<thing> does not change from <a> to <b> s while the voice says <words>. Name what it does, on which word." |
| STATE | the drawer / timer | "<thing> is '<state>' while the voice says '<word>'. Arrive on <word> or choose the other state; hold it 1 s." |
| STATE (brief) | the timer worker | "'<state>' is seen <n> s. Move its word earlier or drop the state." |
| TIMING (early label) | the labelling worker | "'<label>' shows <n> s before it is said. Show it on word <i> or later." |
| OVER | the piece that drew on top | "<thing> hides <n>% of '<word>' from <a> to <b> s. Move or shrink <thing>; change nothing else." |
| CUT | the layout worker | "'<word>' is <n>% outside the frame." |
| UNASKED | the fixer | "The note names <list>. You also changed <what> on screens <n>. Keep those as they were." |

## The fixes of tonight, before against after (`fixes checked.txt`)
- Clean: B "calmer", B "warmer", A "BUILDING big", A "warmer". One spill: A "calmer" also changed a drawing on screen 4.
- drawer "flowers stay longer": the jar lost 3.8 s and the comb 2.2 s, not asked (the lead saw the jar only).
- B "memory big" shows 35 other changes on 5 screens. Not a fair test: the two builds may come from different versions of
  that lead's code. Rule 19 exists for this.

## The design this points to (my view, not tried)
- The surface, not the piece, should report. Three hooks of about 60 lines each covered every lead of the night.
- Put the check after code's drawing and before the stills: it takes 5 to 40 s for a 47 s video with no model.
- A piece's form needs four short facts code cannot guess: LINE / LABEL / TAG / MARK, the spoken word number, the state, and self-lettered text.

## Files (`research/night of roles/the stage/`)
`stage_checks.py` (table | show | diff | video), `trace_words.py`, `trace_page.py` + `stage_page.mjs`, `video_trace.py`, `pixels.py`,
`repairs.py`, `fixes_check.py`, `run.py`, `trace_videos.py`, `frames.py`, `test_stage.py`, `results.json`, `traces/`, `faults.json`,
`repairs.json`, `FAULT TYPES OF THE STAGE.md`, `RULES FOR THE SKILLS.md`, `before after.png`, `verify1.png` to `verify3.png`.
Run all again, from the app's folder: `python "research/night of roles/the stage/run.py"`, `trace_page.py`, `trace_videos.py`, then `stage_checks.py table`.
My own work is in no price: about an hour, no model call by the tool. No engine, preview or skills file changed. No commit.
