# Two data stories made inside the app (night of 23 to 24 December 2026)

A test copy of the app (own skills, projects, port 8784), five agents, all **Sonnet 5.6** (Haiku cannot be chosen in the engine), three code tools (`engine/flow_tools_data.py`), no gates. Given: one sentence of an idea and a table with sources. No result was corrected by hand.

| Step | Coal (`result coal/`) credits, seconds | CO2 (`result co2/`) credits, seconds |
|---|---|---|
| Finder and writer | 98, 56 s | 98, 59 s |
| Number judge | 26, 8 s | 25 |
| The narrator's voice (service + finding every word's second) | 12, 25 s | 14 |
| Designer (writes story.json) | 419, 187 s, sent back twice by the eyes | 542, sent back by the eyes |
| Draws the stills (code) | 0, 18 s | 0 |
| Picture judge (a crew, one per sheet) | 260, 31 s | 229 |
| Makes the video (code) | 0, 91 s | 0 |
| Final judge | 40, 17 s | 45 |
| **Together** | **855 credits, 7 minutes** | **953 credits; about 7 minutes of work, and 24 minutes for the film step, nearly all of it waiting for other leads' films (one of them had died and left its lock)** |

## What broke
1. **Coal ran to the end at the first try.** Its final judge gave 6 of 10. Its main fault: wind was drawn in the colour that had meant coal. Repaired in the kit: the story names its hero, code finds every place where the colour means something else.
2. **CO2 stopped at the stills**: the designer wrote the scale in billions, the table is in tonnes; the line chart drew dashes far outside the picture without end. Nobody told: the step just worked on. I stopped the copy, repaired the kit (the divisor now holds for lines too, a scale that does not hold its numbers is refused with a sentence, the step has a time limit), and went on with `go_on`: nothing paid was lost.
3. The picture judge said, rightly, that one unit in a thousand cannot be seen among 100 dots. The designer then typed "0.1%" as words, with an excuse to the check, instead of a reference. The number was right, but nobody would have noticed a wrong one. Percentages can no longer be excused.
4. The picture judge of CO2 found what code did not: no unit on the bars, no year in a picture.

## Gaps of the engine this showed
- A code tool that never ends looks like one that works: no clock on the page, no limit of its own.
- `safe.heavy` lets one heavy job run on the whole PC; the film waited behind another lead's film for minutes, and the run only says "working". (The free rehearsal never got past that wait: the film step was first proven in the real run.)
- The app's own word timing (`engine/measure.py word_times`) loses numbers; `kit/listen.py` shows a way (not put into the engine: shared code).
- Judges that look must be a crew; Haiku cannot be chosen.
- `tools/project_standin.py` fell over the word lists of real voices, so `tools/test_flow.py` could not start on this PC once any real voice existed. One word added there; 263 checks pass.

## Run it again
`python "research/kinds by skill/data story/app run/run_in_app.py" real` (coal) or `real co2`; `rehearse` is free.

## The second film's own judge: 7 of 10
Best: the blocks stacked to 2.5 and 5 times. Weakest: the line chart, too small at the turning point (said of both films: the first thing to repair in the kit). Also: "?" bars again at 45 s although all is known; "no imports" can be misread; 2.55 in one picture and 2.5 in another; the first bar's name is "?" while the title asks "Who".
