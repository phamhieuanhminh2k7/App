# Gaps in the skill (trial F, 24 December 2026, start 21:09)
Worst first. The skill carried the work to the end; none of these stopped it.

1. **Words without seconds.** All 151 seconds in `words.txt` were 0.00. Section 0 promises "words with their seconds" and only knows "silent" as the other case. I read half-second times off the captions. Change: "Check the seconds first. All alike or empty: say so in DESIGN.md, take phrase times from the captions, mark them +/- half a second. No captions: ask for the seconds." `measure.py` could test this in one line.
2. **`check_design.py` needs `flow.json`, but section 10 says to check before `flow.json` is written.** Run on LOOK, CATALOGUE and SHEET alone it stops with an error. Change: skip the flow part when the file is missing, still compare the words.
3. **"Every word in a call, every state joins" has no tool.** I wrote a small checker (words missing or doubled, tops crossing scenes, tops in the second half). It found real faults in my own sheet. Change: put such a checker beside the skill and fix one form for a plan line.
4. **Two layers of calls are not described.** Section 5 has one kind of line over a stretch of words. In this kind several things act on one view, so I had to invent SCENE (owns the view, every word in exactly one) and TOP (lies on it, may stay). Change: say this in section 4, with the rule how long a TOP stays: both cold runs got stuck exactly there.
5. **The mending never ends by rule.** "More than three rules: one more call, else write `mended, not tried again`." The second call again found four general holes. Change: say plainly that two calls are the limit and that the rest is listed in DESIGN.md.
6. **A cold call is dearer and slower than stated.** $0.25 and 167 s, then $0.18 and 118 s, against "$0.06 to $0.09". A normal command stops at 120 s. Change: new numbers, and "run it in the background, write flow.json and PIECES meanwhile".
7. **What the kind must be true to gets one line (section 1, 13).** For a map it is the largest risk: old borders and old shores are on no shelf, and both cold plans were full of `unsure`. Change: ask for a line per sort of truth: where it comes from, what is shown until it is known.
8. **The scratch folder is shared.** Other files there (`dis.py`) broke my Python script. Change: "make your own subfolder in the scratch folder".
End: 21:18.
