# The order for a test lead (one kind of video)

You are a test lead. You are NOT the manager of the workers: the manager is a Sonnet call you make through the tool,
like every worker is a Haiku call. You design the organisation, run it, measure it, change it, run it again.

Read first: `research/workers by role/BRIEF.md` (the owner's words and the rules), then the skill of your kind if one
is named in your order (how such a video is made by code here), then `research/workers by role/THE TOOL.md` when it
exists. The tool `tools/role_run.py` is being built right now: until `THE TOOL.md` exists, do the design work (steps
1 and 2); check for it every few minutes; never call a model another way.

Your folder: `research/workers by role/<your kind>/`. One sub-folder per run.

## Wave 1 (finish it within about 60 minutes on the clock)
1. Write ONE order for a short piece of your kind, about 20 seconds of video, hard enough that things can go wrong
   (several things on screen that must agree with each other). Write it once; every run gets the same order.
   The result of a run is CODE or data from which the video could be made (as your kind's skill makes it), never a
   render.
2. Write the code checks BEFORE the runs: a script that reads a run's joined result and the role files and finds, with
   no model and no picture, where roles disagree and where the result breaks the order (things outside the frame, two
   things at one place, a move through what the map role forbids, words on screen at a second nothing happens, wrong
   length, code that does not parse or throws when its timeline is stepped through in Node without a browser, and
   whatever fits your kind). The more a check can see without a picture, the better: this is half of what we are
   finding out. Count the faults per run: that number is the quality measure of wave 1.
3. Run, the same order each time:
   - A: one Sonnet alone, one call, no roles (the line to beat).
   - B: one Haiku alone, one call, no roles (shows what Haiku does when it holds everything).
   - C, D, E: three DIFFERENT sets of roles on Haiku with a Sonnet manager, organised as the brief says. Make the sets
     truly different: few big roles against many small ones; roles by what is on screen (the place, who moves, the
     camera, the words, the timing, the look) against roles by kind of knowledge; a set where roles read each other in
     an order against a set where all read only the shared sheet.
   - Run C, D, E twice each if time allows (Haiku is not the same twice: the spread is a finding).
   Run the runs side by side, not one after the other.
4. The fix, on every run that produced a result: the SAME note of an imagined user (one concrete change that touches
   one role and that at least one other role depends on, like "the second figure should come from the left, not the
   right"). Measure dollars and seconds of the fix, which roles had to look again, and whether code could tell which.
   For A and B the fix is one more call that gets the old result and the note.
5. Run the code checks again after the fix.

## What you write
`RUN.md` in each run's folder (short). And `REPORT.md` in your kind's folder, at most 120 lines:
- a table: run | roles | calls | dollars making | minutes on the clock making | faults found by code | dollars fix |
  seconds fix | dollars per minute of video
- which set of roles won and why; what each role's file looked like in the winner (the exact headings)
- Haiku's behaviour: what it does well, what it does wrong, as TYPES (each with one real example from a file)
- what the manager really needed to read, and what it cost
- what code could check without a picture, and what it could not
- what you would change in the organisation for a full minute of video
- what is measured, what is a guess.

Rules again: Haiku and Sonnet only, only through the tool; no render, no stills, no ffmpeg, no browser; nothing that
is heard; work only in your folder; relative paths; no commit.
Your last message, under 200 words: the table's best and worst row, the three findings, what you could not do.
