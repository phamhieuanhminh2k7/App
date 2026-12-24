# The one real run (24 December 2026, test copy, port 8791, all agents Sonnet 5.6, no gates)
**NOT finished.** Raw film and six earlier videos went in; no short has come out of the app yet. It got to the look at the stills, before the film. State: 1,070 credits.

| Step | Credits |
|---|---|
| Watches the clips (code) | 0 |
| Eyes on the clips | 46 |
| Eyes on the earlier videos | 138 |
| Reads the person | 108 |
| Plans the thread | 285 |
| Cutter | 103 |
| Cuts (code) | 0 |
| Lower part, three times | 174 |
| Laid-in things; captions | 111; 25 |
| Edit, stills (code) | 0 |
| Eyes on the edit, two send-backs | 79 |

Time: 08:15 to 08:33 (18 minutes, about 7 of them waiting in line for the PC), then a stop; 12:21 to 12:22 it went on.

## Breaks
1. **The lower part shrank to one row.** The person's rules said by themselves "never both at once" (caption and lower part); the judge used that against the design twice; the maker obeyed and left one row; the drawing refused it (2 to 6 rows). Repaired in the workflow's texts (`make_flow.py`: that both are there is decided; a remark changes words, never the growing) and in the tool (`day_edit`: a lower part that cannot be drawn is replaced by the newest one that could, and named). The new texts have NOT been run; the run goes on with the old ones and the repaired tool: that step then went through.
2. **The Claude plan's usage limit**, 12:22, at "Eyes on the edit". Free again at 14:40.
3. In the free rehearsals before: files must lie in the copy's work folder; `"hooks": True` was missing in the stand-ins. The third rehearsal ran to the end, film and sheet included.

## Go on
`python "research/raw to short/day in pieces/tool/slow.py" --free "research/raw to short/day in pieces/app run/run_in_app.py" go_on`
Left: eyes on the edit, film, check, sheet, final judge. The result then lies in `app run/result/` (texts) and `C:\Users\Quan\raw-work\day in pieces\app\real\result\` (film, sheet).

## Read so far
- **Reads the person** found by itself most of what I had found by hand: the typewriter time stamp, the white tag, the one short line when the picture cannot say it, no zoom, no captions, the place at the end. It missed the colours of his logo.
- **The planner** chose the same question as I did, left the other man's name out, added up its seconds and gave no cross because "he never says a place failed" (stricter than my own version, which has one at Humbug).
