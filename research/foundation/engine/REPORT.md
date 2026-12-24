# The engine, foundation night (25 December) - stopped at 02:15 because of the usage limit

| Job | State |
|---|---|
| 1. The red check | cause found, check repaired; ten green runs in a row NOT shown (1 green with the last version, then stopped) |
| 2. Several heavy jobs at once | built and checked with played memory; never seen with two real renders |
| 3. A subagent workflow inside one agent | built; 38 free checks; ran for real on two scripts, up to the table, not to a film |
| 4. Wiring | not begun |
| 5. Full check run, real run to a film | full `check_all.py` NOT run; no film was made |

## 1. The red check
- Twelve shots work side by side. 8 to 11 of them have begun when the price ceiling comes: chance. With few, one "Go on" is not enough and the engine rightly stops again. The check expected one stop.
- Now the check says Go on at every new ceiling, waits until what it typed was answered, and gives the test app five minutes to start.
- My first explanation (only the engine is at fault) was not enough: with that repair alone, 1 of 3 runs was still red.
- The engine fault I found is real too: work paid before "Go on" could stop the video a second time. Repaired, two new checks.
- Runs of the repaired check on untouched build-2 code: green; red ("the stand-in did not start", so the longer wait was added); green. Then stopped.

## 2. Heavy jobs
- Before a start, memory and graphics memory are measured (Windows' own counters, nothing installed: this card has 16 GB). Both must stay under 80% with what the jobs may still take.
- Three at most. Order of asking stays. Two jobs of one video never at once. Work that says no sort runs alone.
- Memory unreadable: one at a time. Graphics memory unreadable: two such jobs. Sizes are first guesses, corrected by what is measured.
- If other programs fill the memory and nobody works, a job waits two minutes and then starts all the same, as before.
- `engine/watch_reference.py` (another lead's) says no sort, so it blocked both of my films for over eight minutes. It should say `sort="speech"`.

## 3. The block (`engine/flow_block.py`)
- Steps of cheap calls, code checks between. A fault: the same worker once, then Sonnet for that piece, then the whole job on Sonnet. The version with the fewest faults stays.
- A note goes to one Haiku call that says whose it is; only that piece works again. Every call is a line in the video's `flow/ledger.jsonl`. Stop, a crash and the ceiling pay nothing twice.
- Real run (test copy, two scripts): 2 Haiku calls each, right at the first try, **1.25 and 1.12 credits**, about 48 seconds. Ledger: `run/out/ledger.jsonl` (one of the two; the copies had one name).
- Not real yet: repairs, notes, Sonnet's part. They were only played.
- From last night's work only the stripped call came over (0.22 against 0.45 credits). "Works only when named" stayed out: 165 against 90 credits.
- `engine/block_design.py` (another lead's) takes its caller from outside, `run(design, job, call)`, so it can be joined to `Block.ask`. Not done.

## 4. The hooks that would be wired (off by default)
- `block_grow.py` was not there. Hook: when a thing is approved (`FlowRun.approve`), hand the block's kept pieces and his notes to the store.
- `build_add_agent.py` is there, its check was not run by me. Hook: `FlowRun.note`, when no agent owns the note, calls `take_note`.

## Checks, and is it safe to commit?
| check | result |
|---|---|
| `test_flow.py` | 266 passed (1 skipped as always), with the final code |
| `test_block.py` (new) | 38 passed |
| `test_skills.py` | 66 passed when run alone; failed twice while three or four checks ran at once |
| `test_runs.py` | 81 passed at 01:29, before the block was joined in. Never whole and green since: with four checks at once 73 passed, 4 failed. One of the four was the film tool, now taken out; "takes too long" passed later in a part run (19 of 19), failed again under load; the two "app" ones were not seen green again |
| `test_flowpages.mjs 8799 --count` | 100 passed on untouched code with the last version, once; not run on tonight's final engine |
| everything else in `check_all.py` | NOT run |

Changed: `safe.py`, `programs.py` (heavy jobs), `flow.py`, `flow_work.py`, `flow_skill.py`, `crew.py` (block, Go on), and in 19 more files of `engine/` only `sort=` at a heavy job.
New: `pc.py`, `flow_block.py`, `tools/test_block.py`. Changed checks: `test_flow.py`, `test_flowpages.mjs`, `test_runs.py`.
Nothing is half-written. **Commit only after `python tools/test_runs.py` is green alone, better after a full `check_all.py`.**
The heavy lock is ON for everybody at once; the variable `HEAVY_MOST=1` brings back one at a time.
The block is off unless a skill holds one.

## Decided by me
- A design sits at an agent's STEP, as data; it can only name code the app has, so a project from a file brings no code with it.
- After a note, what reads the changed piece is only looked at by code, not asked again: cheaper, and nothing else moves. Risk: a change code cannot see is missed.
- Leftover faults are told to the owner and do not stop the video.
- The small film tool is taken out of `engine/`: it starts ffmpeg in a way the check for Stop refuses. It lies here as `flow_tools_rows.py (unfinished)`; `run/run_in_app.py` needs it.

## Needs the owner
Nothing tonight.

## What is not proven
Two real renders side by side. A film out of a block. A real note, repair or rescue in a block. Looks: nobody has judged anything.
Renders side by side are slower each, so an old time limit may be reached; not tried.

## Where things are
`engine/flow_block.py`, `engine/pc.py`, `engine/safe.py`, `tools/test_block.py`; here: `CLAUDE LINES.md` (its line on `flow_tools_rows.py` does not hold), `run/`.
