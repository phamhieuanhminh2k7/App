# One kind of video, made inside the app by a user (lead 1). State of 25 December, 09:15: the plan's usage limit stopped all agents until 11:00

**What went in.** YouTube showed this PC none of the four named videos ("Sign in to confirm you're not a bot"), so there are NO pictures of the reference: the app got the shot table
somebody had written of Half Slab's "Life-Sized Minecraft Mobs" (30 shots, each word with its second) and a coarser one of his digging video. Nothing of Joaquin was seen.

**From the reference to a workflow: 48 seconds, 150 credits**, inside the app (route `skill/build`). Cheap readers fill a closed form, code turns it into agents, one strong model writes how
this kind does each job. The builder used to fold all into "Writer, Drawer"; now each sort of judgement is an agent, and the order follows from who cannot start without whom
(`engine/build_split.py`; the agents' orders: `engine/kinds/minecraft/*.md`):

    topic -> Writer -> (user's yes) -> Voice: its order, then the app's voice service -> the picture on which every word begins -> Planner -> Set builder -> [game builds]
      -> Animator (camera, action) -> [game films stills] -> Stills checker -> [game films all]
      -> Effects (reads the Animator's change log) -> Subtitles (reads both logs) ; Music chooser -> [cut]
      -> Final reviewer names moments -> watchers look picture by picture -> verdict -> each fault goes to the agent that owns it

**How they hand on.** Beside its work each picture agent gives a change log: `Shot 5 | 213-245 | cake (main) x20-70 y30-62 | he's face x15-35 y20-28 | label "62.5 cm" ...`. The agent says what
only it knows (the main thing, what nobody may cover); code measures the places from the shot's own code. Everyone begins with "Received: ..." and may refuse. What really happened in video 1:
- The Animator looked at the built places BEFORE working and refused them: towers, elephants and jets that must move were built in as fixed blocks. It said what it needed; the Set builder took them out. No human.
- The Stills checker sent back "the three elephants read as one grey building" and "the gold looks olive brown". Both were true (I had seen the same). The elephants came back as elephants;
  the dull gold was a fault of my film kit, repaired there.
- Effects wrote to those after it: "the pocket trick in shot 3 reads weakly, so a caption helps it, but the motion itself still needs the Animator."
- The final reviewer asked 7 exact questions; 7 Haiku watchers answered for 5 credits in all. One saw what no still, no code and no checker had shown: "the cube does not rise with him".

**Is the log worth it?** Six ways tried on the same work, 64 runs in the engine (`variants/logs.py`). Pictures in which a label, a face or a small thing is covered (middle of the runs, Sonnet):

| log measured and checked by code | the same, one agent for effects and subtitles | log, no check | stills instead | no log | log in the agent's own words |
|---|---|---|---|---|---|
| 0 (472 credits) | 0 (397) | 18 (355) | 34 (331) | 90 (150) | 201 (244) |

A log in words is worse than none: it gives false safety. Haiku with log and check: 8, for 49 credits instead of 472. Splitting those two jobs is not cleaner, only easier to change one alone.

**Time and money** (each video's table: `VIDEOS.md`)

| | Video 1: inventory | Video 2: rowing boat | Video 3: buckets |
|---|---|---|---|
| To the first cut | 3,298 credits, 67 minutes | 3,601 credits, being filmed | 1,000 so far, stills being filmed |
| Animator alone, first try | 793 | 969 | 656 |
| Animator, all rounds so far | 2,697 | 2,284 | 656 |
| Notes of the user | 1 | 0 | 0 (3 rules taught) |
| Matches the reference (Opus) | partly, 7 of 10 | not judged yet | - |
| Consistent with the earlier ones | first one | not measured yet | - |

So far it does NOT get cheaper by itself: the Animator is two thirds of the price, and it needed two rounds of correction in both videos. What was learnt went into rules and code, not into price.
The game is the slowest part (stills and film 54 of the 104 minutes of work in video 1); three videos shared one game.

**Broke, and repaired** (each with a check in `tools/test_short.py`, 25, or test_flow 267, test_runs 81)
- `flow_skill.py`, `flow_work.py` (`sees`, `seen_by`): one agent could not see pictures, only a crew could. `flow_tools.py` (`FINISH`): code's last hand on an answer, for the logs.
- `flow.py` (`note`): the app refused to teach an agent that had not worked yet. `crew.py`, `flow_work.py` (`few`): agents asked once paid double for keeping their text; 231 of the reviewer's 252 credits.
- `flow_tools_mc.py`: the figure in its own skin with moods; every video its own ground (two would have built on each other); evening light; one changed helper filmed all 22 shots again; `"film": "quick"`.
- `flow_tools_short.py`: the rule "subtitles stay on their row" undid twice what the reviewer asked; now it gives way when somebody asks.
- `watch_reference.py`: reads sheets of `tools/watch.mjs` (`by_sheets`, tried only on sheets laid from my own video) and a written shot table (`by_table`). `flow_app.py`: the route that builds from a reference.

**Not proven.** Nobody has watched a video move or heard one. No picture of the reference was ever compared: "7 of 10" is against a written table. `ROOM` (how far a number may lie and still feel
the same) is my own guess. Consistency has no number before video 2 is cut. The reviewer's four ways of looking (`variants/eyes.py`) are written, not run: the limit came.
**Going on after 11:00:** `python "research/inside the app/user/run.py" serve` (if it is not running), then `call flow/video/go_on` for the agents that stopped, `follow`.
