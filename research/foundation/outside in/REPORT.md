# Outside in: REPORT (25 December 2026, stopped at 02:12 because the usage limit was near)

**In short.** Today a stranger with one reference video does not get to a video. Two new functions are written for that road. Their free checks pass. With real models, two workflows were BUILT from references; **no film was finished, and no agent was added in a real run**: the first runs were stopped after about two minutes.

## 1. The walk: where the road ends (`WALK.md`, 55 pictures, 1,083 credits; 83 over its cap)
| # | He wants | What happens | Missing function |
|---|---|---|---|
| 1 | a workflow like his video | the assistant: "I can't build a new workflow from here" | handing wish and video to a builder |
| 2 | the app to watch the video | no agent can watch a given video | watching (`engine/watch_reference.py` exists now, joined to nothing) |
| 3 | a place for the reference | none in a project | a shelf of the project |
| 4 | to answer an agent | it asked for a recording "id" and refused his video | a check of what an agent may ask |
| 5 | a workflow from words | six agents in half a minute, but one gives what the next cannot use | a list of abilities, a check of handing over |
| 6 | a new agent in a finished video | the button is grey, the engine could do it | a page button only |
| 9 | "add music", "captions should bounce" | went to the only agent and counted as done | needs nobody owns |
| 15 | to build an agent in peace | it starts at once in a waiting video, unfinished | a ready check |
| 16 | the ceiling to hold | ceiling 600, stood at 736 when stopped | a stop inside a step |

The other nine are in `WALK.md`. Notes there were tried on a stand-in agent.

## 2. `engine/build_from_reference.py`: from a reference to a workflow
1. Three Sonnet readers fill one short closed form about the reference. Code takes what most of them say.
2. The say-back, and at most four questions with choices and a guess, come from the form by code.
3. **Code, not a model, draws the workflow.** One agent for each sort of judgement (writing, choosing, drawing). The rest is code. One gate, on the words.
4. Opus writes once how this kind does it, into the agents' instructions.

| Real build | Agents (models) | Time | Cost |
|---|---|---|---|
| data story | Writer, Drawer | 39 s | $0.186 |
| talking day | Chooser, Drawer | 62 s | $0.184 |

The watching before it is not in these numbers. The say-back alone, "within a minute", was not timed.
Free check: 24 pass (25 with one small real film of a few seconds, drawn from a test drawing).

## 3. `engine/build_add_agent.py`: when and how a new agent comes
- **Who owns a note:** Haiku says only which layer and which sort of change. Code finds the owner.
- **First time:** the nearest agent tries it, and it is written down. **Second time, or when he asks for an agent outright:** one Sonnet with an empty library is added, on a branch.
- **The video that asked** goes over to the branch. What is made stays; only the new agent and the film work. Other videos stay as they are.
- **What the new agent is told:** his own words, what is not its job, the form of its answer, the four properties.
- **Undo:** the branch goes, the video goes back, and it comes again only when he asks.
- **It stays** after two finished videos with work. **Three in a row without work:** laid aside, kept whole. The engine's own "switches itself off" does not allow this for an agent that makes something, so this file counts itself.
- Larger captions need nobody: a number is set. Single sounds: it says the app lacks the tool.

Free check: 36 pass, all with stand-ins. **Not one real note was run.**

## 4. The same reference, given three times
| Reference | Readers | Same workflow | Cost a reading |
|---|---|---|---|
| data story | Sonnet | 3 of 3 | $0.047 |
| talking day | Sonnet | 3 of 3 | $0.052 |
| data story | Haiku | 2 of 3 | $0.0024 |
| animation, hands cooking | - | not measured | - |

This is the drawing (agents, resources, gates). The texts Opus writes differ each time; that was not measured.

## 5. Unfinished, and how to go on
1. `python "research/foundation/outside in/real.py" run data talk` starts new first videos. The skills are built and lie in the copy `C:/Users/Quan/raw-work/outside/copy`. The stopped runs: the data story had its words and was at the drawing (87 credits); the talking one was still waiting to watch the clip.
2. Look at the stills (`raw-work/outside/<name>.jpg`).
3. Then the notes: a file for `real.py py <file>` with `r = find("Data Story 1"); note(r, "add music")`, the same on a second video (`second data 1`). Three notes, twice.
4. `consistency.py sonnet 3 anim`: its tables are ready. `hands` was not watched to the end.
5. Join the files: the exact lines are in `HOOKS NEEDED.md`. Until then a workflow built this way does not run in the app itself.

## Decided by me
| Decision | Why |
|---|---|
| Code draws the workflow, the model only fills a form | the same reference must give the same workflow |
| Sonnet reads, not Haiku | Haiku gave another workflow once in three |
| A new agent goes on a branch | the walk: a new agent started by itself in a waiting video |
| A music agent chooses from the app's shelf | nothing that is heard is made |
| The test copy said yes to the script by itself | STAND-IN approval, nobody judged it |

## Needs the owner
- May the lines of `HOOKS NEEDED.md` go into the engine? They change what the assistant and a note do.
- The numbers 2 (times until an agent comes), 2 (videos until it stays) and 3 (idle videos) are my guesses.

## What is not proven
- That a built workflow makes a good video, or any video. That a real new agent does its work.
- That real notes are sorted right: only made-up forms were tested.
- The facts in `real.py` are typed by hand for the trial and not checked.
- `python tools/check_all.py` was not run with the new files.

## Where things are
`engine/build_from_reference.py`, `engine/build_add_agent.py`, `tools/test_build_from_reference.py` (`--film` draws a real one), `tools/test_build_add_agent.py`. Here: `WALK.md`, `walk/`, `HOOKS NEEDED.md`, `real.py`, `consistency.py`, `watch_refs.py`, `real/` (the built workflows, say-backs, ledgers). Outside the app: `C:/Users/Quan/raw-work/outside/`.
