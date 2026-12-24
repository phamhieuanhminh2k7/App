# Lines for `CLAUDE.md` (written by the engine lead, 25 December; numbers of the checks: see the end of `REPORT.md`)

## Take out: it describes code that is NOT on this branch (it lies on `engine-functions-wip`)
- The whole point "**Only when named** (24 December): an agent whose skill says `named_in` ..." under "What it is".
- In the table, row `engine\flow_work.py`: "A crew's shared texts stand in the system part. A one-answer call without tools may be the STRIPPED one ... else `answers_once` in the skill".

## Put in
Under "What it is", after "An agent has a name...":
- **A subagent workflow inside one agent** (25 December): a step of an agent may carry `block`, a design as data: steps of cheap workers, code checks between them, a ladder of
  repairs (the fault is named to the same worker once, then one Sonnet call for that piece, then the whole job on Sonnet; the version with the fewest faults stays). To the rest of the video it is
  one agent. A note goes to a "seat" (one Haiku call) that says whose it is; only that piece works again. Every call is a line in the video's `flow\ledger.jsonl`. The builder does not show it.

In "Where things are":
| `engine\flow_block.py` | a subagent workflow inside one agent's step, as data (its form stands at the top of the file); names of code a design may use: `CODE`, `CHECKS` |
| `engine\pc.py` | how full this PC is: memory and graphics memory, measured by Windows' own counters, and what a program with all it started holds |
| `engine\flow_tools_rows.py` | a silent film of words from a table, and the code steps of a design that only chooses |

In the row `engine\programs.py`, `safe.py`, instead of "`safe.heavy`, the lock for one heavy job ...":
  `safe.heavy(what, sort=...)`, the lock for heavy work: up to three at once (`HEAVY_MOST`), only while memory and graphics memory stay under 80% with what each sort takes (`SORTS`, corrected by what
  was measured); no sort said = it has the PC for itself; two jobs of one video never at once; in the order of asking (`python engine\safe.py` says who works, who waits, how full the PC is).

In "Rules here", instead of "One heavy job at a time on this PC (renders, stills, speech-to-text).":
- Heavy work goes through `safe.heavy` with its `sort`, or is measured by hand first: it starts only if memory and graphics memory both stay under 80% (the owner, 25 December).

In "The free checks": `test_runs.py` 81, `test_flow.py` 266, `test_block.py` 38 (new).
- The ceiling part of `test_flowpages.mjs 8799 --count` is repaired: how many shots have begun when the ceiling comes is chance, so a second "Go on" may be needed. Take out "its ceiling part depends on timing and has failed with nothing wrong".
