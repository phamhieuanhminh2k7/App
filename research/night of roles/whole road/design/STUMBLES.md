# Stumbles in the designer skill (this run)
1. **The drawer does not exist.** "the drawer makes it per video, skill `drawer`": no such folder in `.claude/skills`. Nor does design.json have a place for a drawer or its files' form. I wrote its order in flow.json and the file form in `assets_note`. For a kind made of drawings this is the largest hole.
2. **measure.py cannot take the rate I was given.** "`--fps=N`" with 2.5 stops with `ValueError: invalid literal for int()`. I ran a patched copy (`work/measure_float.py`).
3. **measure.py's change list is useless on a drawn world.** 69 of 120 steps counted as "big changes"; the skill calls them "seconds where the picture changes". I found the cuts by eye and with a coarser comparison.
4. **`not drawn` against plan.txt.** "A piece not drawn yet stands in the list marked `not drawn`": in a new kind nothing is drawn, so every line would be marked, the leader would see nothing, and check_design.py reports "not drawn yet" for each. I marked none and said so in PIECES.
5. **`captions`: "word by word" or "whole line"** is never explained. Here a group of 2 to 4 words stands and the spoken word lights up: neither. I took "word by word" and wrote the truth in LOOK.
6. **`font` is one string**; this kind has two (captions, letters on things). The second stands only in LOOK.
7. **facts has two meanings.** Section 4: "who says it, value, unit, source" (numbers); section 5: "Every head name and target is one fact id" (things). I made one table of things, with a role `value` for numbers.
8. **States say little when a kind cuts hard.** Almost every line is `takes over: any`, so "every state joins" passes almost anything. What must carry over is the FORM of each thing (snowy, bare); there is no field or check for it. I wrote it as a rule of the sheet and a ledger in code.
9. **Workers per line**: whether a job named for an ability replaces `*` or adds to it is not said. I repeated all fields in each job. Whether lines laid on top get a call is not said either: I said yes.
10. **Checks**: the tag names (`hero`, `face`, `target`) are nowhere defined; no form for "comes back changed", "first = last", "A counts as many as B". Four KEY rows can be guarded in prose only.
11. **`kind` of a resource** has no list of allowed values in the skill; "audio" was refused, the check's message gave them.
12. "name the likely base in words" was possible only from the skill list in my own prompt.
13. The order of writing is said twice and differently: table of section 0 (LOOK, CATALOGUE, flow, design.json, ...) and section 10 (LOOK, CATALOGUE, SHEET, design.json, ... then flow). I followed section 10.

Opened beside what was allowed: nothing. (`ls` of the skills folder's names, to see whether `drawer` exists.)
