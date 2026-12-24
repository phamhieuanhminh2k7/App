# Two small functions in the engine (24 December, night)

1. An agent can now work ONLY WHEN THE LEADER'S PLAN NAMES IT. Not named: not called, costs nothing, shows as "not used".
2. Named for three moments, it is called three times side by side, each time with only that moment's lines.
3. A note or a changed plan calls again only the moments it touches. In the builder it is the agent's row "Works".
4. A small worker's call is now stripped. Measured, one small Haiku answer: 0.45 before, 0.22 credits now (half).
5. A crew of six with a shared text of 4,900 letters: 5.5 before, 2.1 credits now (62% less).
6. BUT your night's workflow with both cost MORE: 165 credits against 90. Workers and reviewers 52 against 15.
7. Why: one call per moment is about 150 calls instead of about 20. A moment's line is tiny; each call pays for its instructions.
8. So use "once per moment" only where a moment is a big job (one special animation), not for one word of one line.
9. In that run every agent was named by the plan, so 0 showed as not used. "Not used" was seen on screen in a free test.
10. Nothing was rendered or heard. Nobody has judged anything.

## Built
| what | where |
|---|---|
| `named_in` (a resource the agent reads), the plan's form, "not needed" | `engine\flow.py` (`plan_rows`, `not_named`, `leave_unused`), `flow_skill.py` |
| one call per moment (it works like a crew whose pieces are the moments) | `engine\flow_work.py` (`units`, `crew`) |
| the stripped call, `answers_once`, shared texts in the system part | `flow_work.py` (`lean`), `engine\crew.py` (`Worker`) |
| "not used" in the row, the drawing and the phone; "Works" in the builder | `preview\graph.ts`, `skill.ts`, `flow.css`, `phone\h\app.js`, `phone_app.py` |

The plan's form, read without a model (outer bars optional, header and ---- lines passed over):

    | moment | agent  | lines                   |
    | 3      | reader | the key word is "leaks" |

- A plan with no such table stops the agent with a plain reason (it does not silently leave everybody out). "none" names nobody.
- A name in the plan that is no agent is said in the video's talk. A code tool with `named_in` runs whole, not once a moment.
- Whoever reads only what an unnamed agent left empty (its reviewer) is "not used" too.
- A note finds its moment by the field `pieces` or by the words "moment 2". A second on the timeline does not: then all moments.
- Stripped by itself: a crew member (or a named moment) on Haiku with no tools. `answers_once` true/false says otherwise.
- The shared part is kept (cached) only when it is long enough and three or more read it; then one call goes first alone.
- Crews with tools are not changed in order or caching; their shared text moved into the system part too.

## Measured (real Haiku, `measure.py`, `measure.json`; 1000 credits = 1 dollar)
| the same task | read, fresh or written | read from cache | written | credits |
|---|---|---|---|---|
| one answer, before | 1,249 | 0 | 407 | 0.45 |
| one answer, stripped | 1,207 | 0 | 201 | 0.22 |
| crew of 6, before | 20,370 | 0 | 2,935 | 5.54 |
| crew of 6, stripped | 6,709 | 13,475 | 1,255 | 2.10 |

The single call saves mostly because it no longer thinks. The app's call already had no tools, so there was little else to cut.
The fully plain program (not what the app did) reads about 43,000 tokens (`workers by role\PRICES.md`).

## The night's workflow again (`run_in_app_2.py`, Sonnet with the skill, no film; `runs\c2`)
| credits | before (row c) | now |
|---|---|---|
| leader | 74 | 113 (two calls: the plan, then one question from a worker) |
| reader | 1 | 12 (about 50 calls) |
| timer, dresser, placer | 4 | 21 (about 60 calls) |
| motion, layout, colour, shapes | 3 | 7 |
| six reviewers | 7 | 13 |
| all | 90 | 165 |

- One run, but it broke twice on my side and was resumed (finished moments kept): a Haiku answered a colour as a small record
  instead of a name, and the night's `n_check` and `n_build` crashed on it. Both repaired in `flow_tools_night.py`.
- Stripped, per-moment workers also answered loosely in places (that record, stray keys). Which of the two causes it: not tested.
- A reviewer's remark on one moment goes to both jobs of that crew; one could not do it and asked the leader (about 39 credits).
- A worker called per moment does not see the other moments: colour and volume lose the view of the whole.
- One-call variant (lean, not per moment) was not run. It is what would show the saving on this workflow.

## Checks
- `check_all.py flow`: `test_flow.py` 290 passed, 1 skipped (no voice takes; 26 new cases); `test_flowpages.mjs` 340 passed.
- The old red one ("only the two models are offered"): the CHECK was wrong (Haiku has been a third model since 23 December). Check repaired.
- RED: `test_flowpages.mjs 8799 --count` stops at its ceiling part ("nothing to click: Go without"). It passed once with this work
  and three times before it, but also failed on the untouched committed code (1 of 2 further runs the same way, the other elsewhere).
  A check that depends on timing. Not repaired. It failed more often with this work (7 of 9) than without; the cause is not found.
- `test_phone.py` 106, `test_phone_page.mjs` 61, `test_away_page.mjs` 37, all passed. The real folders: nothing changed.

## Not built
The job's instructions are not moved into the cached part for per-moment calls. No grouping of small moments into one call.
The other limits (handover, a note finding its worker, asking a stronger model mid-answer) were not touched.
