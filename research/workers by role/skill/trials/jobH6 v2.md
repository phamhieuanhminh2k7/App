# Trial H6 (siege, 60 s), skill version 2, 24 December 2026

One data file (11 drawings, action rows, camera show lists); code writes places, narrator, day labels and frames the camera.
Nothing was rendered or looked at: "drawn well" below means what code or the Sonnet look could read from the numbers.
Folder: `jobH6 v2/` (`job.py` order, `check.py`, `extra.py`, `one.py`, `look.py`, `fix.py`, `out/`, `runs/`).

| way | calls | dollars making | minutes | faults by code first try | tries to zero | dollars fix | seconds fix | dollars per video minute |
|---|---|---|---|---|---|---|---|---|
| a: one Haiku | 2 | 0.025 | 3.6 | 3 flagged, 0 real | 2 | 0.0025 | 17 | 0.025 |
| b: the skill (a, green, then one Sonnet look, one change) | 4 | 0.057 | 4.2 | 3 flagged, 0 real | 2, then 1 after the look | 0.0025 | 18 | 0.057 |
| c: one Sonnet | 2 | 0.120 | 1.2 | 1 flagged, 0 real | 2 | not run | not run | 0.120 |

- Every flagged fault was the designer's. Two: the check counted a falling archer as standing on the ground (repaired after
  the runs; all files re-checked). One (all three ways): the check wanted "gate" in line 5's show list, but the order says
  "every thing the line speaks of" and line 5 does not speak of the gate.
- After the look, three checks were added (ladder rungs, horse 4 legs, crack lines 6 or thicker): a fails all 3, b and c pass.
- The fix ("bridge takes 3.5 s; the horse waits for it"): a and b each changed exactly 2 rows (bridge lower, horse walk);
  no drawing or show list changed; all checks and the wish green, first try.
- Designer's written characters: shared order, checks, known-good result 19,000; (a) runner 1,000; (b) extra 2,200;
  (c) none; fix 1,900. With edits and this report about 38,000 characters = 9,500 tokens = $0.10 by the skill's rule.
  My real output with reasoning is nearer 30,000 tokens ($0.30, guess), about 20 minutes. 2.5 to 12 times a whole way.

## Smooth?
Close to smooth: no failed call, checks before the runs, one repair, no crash in a run. Not smooth on my side: three
phantom faults went into repair orders (Haiku obeyed them and moved people who were fine), the known-good result took
several rounds, and a full path with `cd` put my files in the OneDrive twin (moved back; the twin's new folders removed).

## Where one Haiku alone broke
Not on agreement: 6 events, 16 things, 13 lines, no real fault (moat, gate, fallen stay down, broken stays broken).
It broke on DRAWING TO THE MINIMUM that passes: a ladder with 2 rungs (both in the upper half), a horse with 2 legs and a
head floating off the body, cracks 2 units thick. Type: a named part was required, so it gave the part, not the thing.
Its own repair never touched these (nothing was red). The Sonnet look named all three, with exact shapes to paste.

## Did the split rule name the right moment?
It never fired: green after one repair, so no roles. So this trial does NOT answer whether roles help.
By code that was right. The weak drawings are the one place a separate drawing role might have helped (untested).
The "about 6,000 tokens" trigger is ambiguous: the file was about 1,000 tokens, the bill said 39,012 output tokens.
Read by the bill, or by "a whole minute", it says split, and a split was not needed.

## Decided by me because the skill does not say
- The narrator lines, and how much of the staging goes in the order. I listed, line by line, what must happen (needed so
  that no check is stricter than the order). That hands the worker most of the direction; the biggest choice here.
- The form: drawings, actions and show lists in one file; shape kinds; box sizes; palette; castle plan; verbs.
- Camera: the role names things, code frames; "large enough" as a number (I chose at most 2,200 units, too loose).
- "Two things in one place": lying width, off screen, walkers may pass.
- (b)'s first try is the same as (a), so I reused those two calls. Sonnet alone also got one repair.
- The repair order for ONE worker (order + old file + fault lines); the skill's section 7 is written for roles.
- After the look: the "role" field is empty talk with one worker; which version is "better" when both have 0 faults.
- The fix: "the ONE role that owns it" is the whole file; it was rewritten whole.
- A kit: section 2 says use one from `research/kinds by skill/`; this trial did not allow reading there.

## Wrong or unclear lines
- "The one answer would pass about 6,000 tokens (a long drawing, a whole minute)": visible or billed? A minute was 1,000.
- "a Haiku role 10 to 40 s" (section 10): the whole job took 170 s, the repair 46 s; hidden output tokens (39,012), with
  thinking off. THE TOOL speaks of about 300 hidden tokens. Price stayed $0.02.
- "Green: take it." (section 0) against "Only after code is green" the look (section 8): is there a look after a green
  one-Haiku job? "Take it" says no, section 8 says yes. Here the look was worth it ($0.03).
- "DRAWING CODE with many parts that must agree": does a data file of shapes count? I said no.
- "add a check for it where code can": a check written from one answer can fail another (my rung check asked for
  rectangles and flagged Sonnet's 7 line rungs; repaired).
- "make ids from content": the skill never says rows should carry ids in the form; mine had none, so rows were compared
  by who and verb.
- Section 6 has no check "a falling or moving thing is not standing", nor "the known-good result must hold the hard
  moments"; my reference passed and still hid two wrong rules.
- Missing: for drawings, say a least number of repeated parts (rungs, legs) and that parts must touch.

## Haiku's assumptions (what it assumed; what the order said)
- A part name present once or twice is enough ("rung", "leg"); order: "every listed part name appears", 3 to 14 shapes.
- A 2-unit line reads as a crack; order: "the same door with dark crack lines", no thickness.
- The head needs no neck; order: nothing about parts touching.
- A fault list is always true: it moved two people for faults that were not there, note left empty.
- It left the gate out of line 5's list; that was NOT a wrong assumption, the order's words allow it (Sonnet did the same).

## Not checked
Looks, readability, facing direction, arrows (none exist: "shoot" shows nothing in data), walls between the towers (I
gave no wall kind), captions against the camera. In b's file line 3 spans 1,925 units and line 6 2,050: the camera is
very far out there, and my limit let it pass.
