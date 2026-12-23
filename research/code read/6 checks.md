# 6. The checks (read on 24 December 2026)
Read whole: every `tools/test_*`, `check_all.py`, `crew_check.py`, `check.py`, `phone_copy.py`, the stand-ins, `stress_*.py`; of the engine
`app.py`, `flow_app.py`, `desk.py`, `lead.py`, `tools.py`, and the parts of `flow*.py`, `phone_link.py`, `library.py`, `edit.py`, `claude_info.py` that the stand-ins imitate.
Of the older makers (`sticker_*`, `animkit_reel`, `fill_measured`, `crew_calibrate`, `mc_film`, `watch.mjs`, `tutorial_film.mjs`) only the head and who uses them.
**No check was run.** So "covers" below means: a case that would fail if this broke. It does not mean that it passes today.
Two probes (scripts in the temp folder, `APP_NOTE` set there): `desk.plain()` on 27 stop reasons of the newer tools (and one older), `flow_tools.runs_code()` on every tool.

What is sound: every check that `check_all.py` lists ends with code 1 when a case fails, and also when it breaks off in the middle.
Outside the stand-in walk of `test_flowpages`, the page checks run on the real server. Most cases compare values, not only "something came".

## Findings, worst first

**1. The six tool files behind the newest workflows have no check of what they do.** HIGH. READ.
Where: `engine/flow_tools_talk.py`, `_mc.py`, `_map.py`, `_words.py`, `_data.py`, `_explainer.py` (21 of the 24 tools). `flow_work.Maker.__call__` replaces every tool by
`fake()` when stand-ins are on, unless the answers name it under `real`. Only `among_us_analysis`, `voice_maker` and `cut_video` are ever named (and made-up `_up`, `_join`, `_cut`).
`test_security` 3k to 3m only ask whether a tool counts as running code. The word filters (`mc.guard`, `NEVER`/`forbidden` in explainer) have no case either.
He would see: all green, and a talk cut, map story or data story that breaks at its first real run, after the agents were paid.
Smallest fix: per file one case that calls each check hook with a good and a bad text, and one tool with small made-up material.

**2. The code that really makes a video is skipped on this PC, and `check_all.py` does not say so.** HIGH. READ.
Where: `test_flow.py` last part (`why = PS.ready()`), `test_skills.py` last part, `check_all.py` (`last = ...`).
`PS.ready()` needs `example/i_solved_it`; the folder `example` is not here. So the real voice step, pace, word times, cut, captions, music by rule, fit check, a dropped file (`POST /upload`),
the test of one agent on a finished video, and several routes are not run. The check prints `skip`, still ends with 0, and `check_all` prints `ok` and only the count.
The same for `NOT RUN` in `test_relay.py` and `test_away_page.mjs`: the package `cryptography` is missing here, so the locking of a notification (RFC 8291) is not checked.
He would see: "ok" beside a check of which the most important third did not run.
Smallest fix: `check_all.py` prints every line that begins with `skip`, `NOT RUN` or `note:` under the check, and counts them at the end.

**3. "Every check works in a folder of its own and deletes nothing outside it" (`CLAUDE.md`) is not true.** HIGH as a claim, medium as damage. READ.
Where: `test_phone_page.mjs` and `test_away_page.mjs` delete all pictures in `phone/h/shots-live` and `phone/h/shots-away` at their start and write new ones;
`test_place_notifications.mjs` (`shot`) always writes over `design/desktop round/notifications`. All three folders are in git. `check_all.py` does not look at `phone\` or `design\`.
He would see: when Chrome does not start, the design pictures are gone; after every run dozens of changed files in git.
Smallest fix: write them into the temp folder, and into the repository only with `--shots`, as the other page checks do.

**4. `check_all.py` can miss a change in the real folders.** MEDIUM. READ.
Where: `real()` and the comparison at the end. It compares size and time of each file before the FIRST and after the LAST check.
- It catches: a file left behind, changed or deleted in `projects`, `skills`, `logs`, `trash`, `cache`.
- It misses: a video made in the real `projects\` and deleted again (exactly what these checks did before 23 December), because a folder is only noted as "folder", without its time.
- It misses everything outside those five: `phone\`, `design\`, `preview\`, `engine\`, `research\`, the folder of finished videos.
- It cannot say which check did it, and it cries wolf when his app is open (it says so itself).
Smallest fix: note each folder's own time too, and compare after every check, not once.

**5. `check_all.py` with a wrong name says all is well.** MEDIUM. READ.
`python tools\check_all.py asistant` runs nothing, prints "ok the real projects ... nothing changed" and ends with 0. Fix: when nothing matched, say so and end with 1.

**6. Checks that are in no list, among them the only ones for two of his strict rules.** HIGH for the two rules. READ.
`check_all.py` leaves out `test_sound.py`. It alone checks that no code makes a sound ("no sound generator anywhere") and that the voice key never stands in an error, a log or a file. Both can break unseen.
Its search also leaves out `research\` (where the kits of the new kinds lie), `relay\` and `phone\`. Also: it writes into the real `cache\fetch_tmp` (`finder.TMP` does not follow `APP_NOTE`).

| Check | Can it fail? | On this PC |
|---|---|---|
| `test_sound.py` | yes | the paid-path cases need a real sound file (`cache\voices` has some) |
| `test_animkit.py` | **no, here**: "skip the pieces" returns before the line that ends with 1, so even a FAIL above it ends with 0 | the kit's pictures are not here |
| `test_cutouts.py` | **never**: it prints how many pass and compares with nothing | skipped, ends with 0 |
| `test_preview.mjs` | **no**: prints pictures a second, compares nothing; 1 only when it breaks. Uses his real open app | needs an open video |
| `stress_flow.py`, `stress_cases.py` | **never**: they print and write JSON | should run (the `workflow.json` files are here) |
| `test_check.py`, `test_changes.py`, `test_engine.py` | yes | cannot run: no `example\` |
| `test_script_check.py`, `test_stickers.py` | yes | should run |
| `test_flowpages.mjs --engine` | yes; without the material it ends with **1**, though `CLAUDE.md` says it "skips" | cannot run |

So move, cut, trim, undo, redo (`changes.py`) have no check that can run here, except a few calls in passing.
Fix: put `test_sound`, `test_script_check`, `test_stickers` into `ALL`; let `test_animkit` end with its real result; make a small example project that may lie in git.

**7. "Every reason the engine can stop with has its own words" is true only for a list typed by hand.** MEDIUM. PROBE.
Where: `test_desk.py`, `WHYS`; `desk.WHY`. The list was not made from the engine. The 27 reasons tried from the data, explainer, map and words tools have no plain words, none of them
("there is no script to speak", "the film could not be drawn", "the map tool did not finish in 600 seconds"...).
He would see: "Filmer stopped in the middle of "X". The app does not know the reason." although the engine knows it.
Fix: the check collects every `Broke("...` from `engine/*.py` itself; then add the missing words to `WHY`.

**8. The stand-in server is kinder than the real one.** MEDIUM. READ. The table is under JOINS. What matters:
- 18 routes answer `{ok: true}` whatever is sent (`choose`, `export`, `edit`, `version`, `reveal`, `answer`...). The settings part of `test_flowpages` checks what the page SENDS, not that it works. (The real settings file has its own check, `test_settings_page`; the folder buttons, History, Logs and the voice key buttons do not.)
- `settings` takes any key and any value; the real one drops unknown ones without a word.
- It never gives a broken or untrusted project, a run that cannot go (`wrong`), closing words (`said`) or refused edits (`refused`). It has no `flow/tools` (404), so the choice of a tool in the builder has no case.
- `engine/desk.py` returns five keys for `notifications`, the stand-in two, so the bar's count is checked against another shape (`bar.ts` reads only `waits`, which both have: fine today).

**9. Three stress cases can never fail, and about ten only prove that an old fault is not seen.** MEDIUM. READ.
Where: `stress_faults.py`: "(for comparison) code that should run BEFORE...", "(the campaign's question)...", "(model) an empty thing still stops at its gate" call `case(name, False, ...)`.
`test_flow.py` counts them as three passes. Cases such as `gated_review`, `endless`, `too_early`, `two_reviewers`, `not_mended`, `nothing_asked`, `all_without` print "fine" also when the run never moves: they look for the fault, not for the right end.
Fix: leave the three out of the count; add "and the run ended as it should" to the others.

**10. The assistant's and the chats' way to the real program is not checked.** MEDIUM. READ.
Where: `lead.LeadChat.tell_it` turns off to `stand_in()` before `hand_over`; `FlowChat.tell_it` the same. The stand-in calls `app.tool` directly.
Not covered: the message as it goes out (state block, picture, file), the start flags (`--tools ""`), resuming, a limit. For its nine tools only the NAMES are compared with `tools.py`, not their inputs (compared by hand today: they fit).
The chat beside a video (`chat.Chat`: permission questions, going on after a limit, light memory, subagents) has no case at all, although it may use files and the shell.
Fix: the small stub program `test_flow.py` already uses for an agent (`STUB`) can stand in for these two as well.

**11. Cases that pass too easily.** LOW to MEDIUM. READ.
| Where | Why |
|---|---|
| `test_desk.py` "expected against used, and what is missing is said" | `... if any(...) else True`: passes when the video is not in the list. It also checks only that `expected` is not empty |
| `test_desk.py` "a line of the diary about a run keeps its own time now" | `all(...)` over lines that may be none |
| `test_desk.py` "the app was closed in the middle" | the check writes the reason into the run itself; the closing is not tried |
| `test_phone.py` "its state says what is at work" | `A and B and C or D`: with D alone the name and state are not looked at |
| `test_flow.py` "go on: the same amount again, and no piece is paid twice" | only the limit is looked at; the count of asked pieces is taken and thrown away |
| `test_flow.py` "the preview's own code honours the same word" | looks for the letters `over_edge` in `player.ts` |
| `test_security.py` 2e, 2f | `c != 200`: a crash of the server (500) counts as a safe refusal |
| `test_security.py` last case "no other machine was called in the whole check" | `watch()` sees Python's own file calls in this process; a path handed to ffmpeg, Explorer or the relay's own process would not be seen |
| `test_relay.py` "without a ticket the PC refuses" | the 401 comes from the check's own `Fake` door; `phone_link.check` lets it through on purpose. The real door is checked in `test_phone.py` |

**12. "Checks may run side by side" is only partly so.** LOW. READ.
Same first port: 8960 (`place_notifications`, `place_profile`, `settings_page`), 8940 (`away_page`, `security`), 8900 (`desk`, `phone_page`). Most move to the next free port. Two do not:
`test_place_projects.mjs` binds exactly 8870, which is also the relay's usual port, so with his relay running it breaks off; `flow_standin.py` binds exactly its port.

**13. A video of his is part of a check.** LOW. READ. `phone_copy.picture()` takes `projects\animation_test_1` when it is there, else one drawn word, and nobody is told which. If he throws that video away, the phone checks quietly test less.

**14. "Asks Claude Code nothing" does not hold for the copies that start the whole app.** LOW. READ.
`test_flowpages --count` and `test_place_activity` start `engine/app.py` itself (`flow_engine_count.py`); `App.__init__` calls `Info.ask()`, which starts the real `claude` for a few seconds. The others switch that off. Nothing is paid as far as I read.

**15. Small things.** LOW. READ.
- `test_place_projects.mjs` calls `app.flows.close()`; the function is called `end()`. The error is swallowed into a log nobody sees, so the runs of that copy are not ended properly.
- `test_place_profile.mjs`: the part that puts lines into a copy of `app.ts` (`LINES`) is dead: `app.ts` has them.
- First lines that are no longer true: "under cache\" (`test_flow`, `test_skills`, `stress_flow`), "the videos it makes in projects\ are deleted" (`test_lead`, `test_phone`, `test_desk`).
- `test_flow.py` has no last resort: when it breaks off it ends with 1, but its folder stays.
- PROBE, for the engine's reader: `runs_code()` says True for all `data_*` tools because of the word `importlib` in a helper. I saw nothing there that runs an agent's code. The Trust question would then warn that such a project can delete his files. False alarm, as far as I read.

## Claims, and the case that covers them
### `BACKEND HANDOVER.md` 4.1
| Row | Says | Covered by | My reading |
|---|---|---|---|
| 2 | closed | 1a to 1e; 1f, 1g | yes, on the real door and app |
| 4 | closed | 2a, 2b; 2c to 2e | yes. 2e, 2f also take a crash for a refusal |
| 5 | closed | 3a to 3c | yes, in every field and branch |
| 6 | closed | 3d to 3j | yes. Its ceilings and the file tools of the chats: open, as it says |
| 7 | closed | 4a to 4e | yes, 31 ways, and against the PC's side alone |
| 10 | closed | 2g, 2h, 6a to 6c | yes |
| 14 | closed (codes, bodies, connections of one place) | 5h to 5n, 6d, 6e | yes; 6e calls the counting code with made-up connections, no real ones |
| 11, 12 | partly | 6h; 5a to 5g | as it says |
| 9 | open, limits better | 4h | "the first two have no case": right |
| 1, 3, 8, 13, 15 to 17 | open | 2k for the key files; else nothing | as it says. 17 ("don't start it yet") has no case |

### `CLAUDE.md`
| Claim | Covered by |
|---|---|
| One whole video with real models ("I Guarded a Dead Button") | nothing here: a run of the past, not on this PC |
| The stop at the voice service's daily limit and going on | with a typed sentence: `test_flow`. The real voice code: only the part skipped here, and `test_sound` (in no list) |
| A restart in the middle of a run | `test_flow` ("closed in the middle of paid work", "a new start of the app finds the same") |
| Thirteen stress faults repaired but one | `stress_faults.py` inside `test_flow`; see finding 9 |
| Seven faults of the first real runs repaired | `test_flow`, its section "what the first runs with real models showed", 1 to 7 |
| What the assistant may not do stands in the code | `test_lead`: yes, note, reach, reason, start, file, choice. "don't start it": nothing |
| It never shows a program's own error | `test_lead` ("a program's own error never stands in the talk" and three more) |
| An answer on the PC is an answer on the phone | `test_desk`, `test_place_notifications` |
| "Not yet" asks what should change, or leaves it | `test_place_notifications` |
| First run, import asks first, Trust | `test_place_profile`, `test_place_projects`, `test_security` 3d to 3m |
| The product's name stands in one place | the phone's manifest (`test_phone`), the sign-in page (`test_place_profile`). Windows' messages: nothing |
| Nothing runs from a file before Trust | `test_security` 3e to 3i |
| A new file of tools that runs code says so | by hand for the tools of 23 December (3l). Nothing goes through all tools |
| Trash: only renamed, byte for byte back | `test_desk` |
| Build 2 (two moments, asking back, not now, ceiling, off, learner, reach) | `test_flow`, `test_flowpages --count` |
| The relay and the phone from outside | `test_relay`, `test_away_page`; the real sending: nothing, as it says |
| The app refuses to start when `APP_NOTE` is set too late | nothing |
| A check deletes nothing outside its folder | nothing, and it is wrong (finding 3) |
| `check_all` says whether the real folders changed | nothing; see finding 4 |
| No code makes a sound; the key is never shown | `test_sound`, which nobody runs (finding 6) |
| Recordings never leave the PC | nothing |

Numbers and sentences in `CLAUDE.md` that contradict each other: the assistant's check has 66 cases in one place and 70 in another;
"Build 2 ran with real models for the first time" and further down "Not proven: any of it with a real model".
Its "Skipped on the second PC" is right for `test_flow` and `test_skills`, wrong for `--engine` (that one fails).

## Important behaviour with no check that can run here
1. The tools of talk cut, Minecraft, map, words, data, explainer (finding 1), and the voice, cut and captions of Among Us (finding 2).
2. The finished file: `export`, `_make`, `small_copy`, `picture`, never writing over a file. Only `--engine` made one.
3. A recording dropped on the PC page (`POST /upload`, `take_in`, `drop`). The phone's upload is well covered.
4. The chat beside a video, and going back to a version (`steps`, `version_back`, `chat_back`).
5. An agent's process in trouble: ten minutes without an answer, the plan's limit read from the real message, a dead program. The checks throw a ready-made sentence instead.
6. Playing: sound and picture together in the preview, jumping, a very long video.
7. A full disk or a locked file while a run saves (the trash has such a case, the run has none).
8. A second Windows account, a path with accents. Every check works in the temp folder, whose path has none; the real app lies in a folder with accents.
9. `/copy`, `/leave`, `flow/tools`, `flow/skill/pick`.

## Files in `tools\` that nobody uses
Searched `*.py, *.mjs, *.ts, *.js, *.md, *.cmd, *.json, *.yml` outside `cache\`.
| File | State |
|---|---|
| `skill_text.py`, `compare_videos.py`, `sticker_index.py`, `sticker_sheets.py`, `sticker_test.py` | found in no other file by the first search. `skill_text` serves only the older `.skill` files |
| `sticker_build.py` with `sticker_spec.py`; `sticker_sentences.py` | only each other and the row above |
| `crew_calibrate.py`, `fill_measured.py` | only in `REPORT.md`. Paths of the first PC (`fill_measured`), or paid (`crew_calibrate`) |
| `animkit_reel.py` | only `test_animkit.py` |
| `boxes_show.py`, `boxes_shots.mjs` | named in `CLAUDE.md`; for the paper workflows |
| `tutorial_film.mjs` | says it is called by `tools/tutorial.py`, which is not there (a tutorial skill appeared while I read: ask its maker) |
| `skill_build.py` | needed by the skipped part of `test_skills.py`: the older engine |
| `project_standin.py` | needed; `ANSWERS` and `work()` only by the older engine's part of `test_skills.py`. Its first lines name `test_pages.mjs`, which is not there |
| `crew_check.py`, `test_skills.py` | in `check_all`, but they check the older engine (`crew\`, `.skill`) |
The search broke off after `stress_server.py` (time limit). For `trust_skill.py`, `watch.mjs`, `what_happened.py` and the `test_*` files I only have a second, narrower search.

## WORDS
The same thing in other words. The left ones he can see in the real app, the right ones the checks accept or the stand-in says.
| Thing | Real app | Stand-in or check |
|---|---|---|
| dearer than usual | "usually it is about 25" (`flow.py`, seen in `test_flow`) | "... took N credits, N times the expected." (`flow_standin.py`, `Video.cost`) |
| switched off | "switched itself off" | "switched off: not needed in 3 videos in a row." The page check takes both |
| a yes to the learner | "Learner: He shortened..." | "Yes to: He shortened..." |
| a number for a stop | "after 5 videos" | "5 videos" |
| not waiting for a yes | "this does not wait for your approval" (`flow.py`) | "It does not wait for your approval" |
| answered already | "this is not asked any more" | "This is answered already"; the same words in `test_place_notifications` are made up by the check |
| nothing at the ceiling | "nothing waits at the ceiling" | "Nothing is at the ceiling" |
| a circle | "circle" in the refusal; the page check looks for "wait for each other" | "would wait for its own work" |
| put aside | "Not now" and "Parked: ..." (video page), "Not yet" (notifications, phone), "You put "X" aside." (activity), ""X" rests." (assistant), "parked" (list), "Not now: ..." (`chat_tool`) | the checks fix all of them, so they pass while the words differ |
| stopped by a fault | "stopped by a problem" (`list.ts`), "broke" (row of agents), "Filmer stopped" (notifications), "did not get through" (older engine) | the same |
| finished | "finished" (list), "Finished" (video), "is ready" (activity, assistant), "Ready" (phone), "done" (row of agents) | the same |
| project | "project"; "skill" where it is opened ("Open the skill"), "workflow" ("Test this agent", `WHOLE`) | `test_flowpages`: "a skill is named only where it is opened" |

## JOINS: the stand-in against the real server
Real = `flow_app.py`, `app.py`, `desk.py`, `lead.py`, `library.py`. Only what differs. Where nothing is said, the keys are the same.
| Route or event | Real | Stand-in (`flow_standin.py`) |
|---|---|---|
| GET `flow/skills` | may add `problem`, `outside: true` to a project | never |
| GET `flow/skill` | also `shape`, `branches`, `trusted`, `outside?`; agents also `back, tools, effort, fresh` | none of these. `back` only beside the agents |
| GET `flow/video`: run | `says[].at`; `wrong?`; steps may hold `said`, `refused` | no `at`, `wrong`, `said`, `refused` |
| GET `flow/video`: materials | variable: `{id, name, length, given}` | without `given`; one list for all videos |
| video's state | `failed` when an agent broke and nothing else waits | `waits` for that; `failed` is never given |
| GET `flow/video/resource` | `v: 0` and an empty text when not made; closing words added | always a text |
| GET `flow/tools` | `{tools: [{id, about}]}` | 404 |
| GET `flow/skill/chat` | lines also `at` | `{who, text}` |
| event `flow_chat` | also `branch` | without |
| event `flow_skill` | `was` after a rename | without |
| GET `desk/notifications` | `{waiting, waits, items, videos, agents}` | `{waits, items: []}`; `waits` counts videos, the real one counts things |
| other `desk/...` | there | 404 (the places have their own checks on the real server) |
| GET `videos` | also `path, made, working`; `length` may be null | without; 168 always |
| event `state` | also `format, skill` | without |
| POST `flow/video/run` on a finished video | `{ok: true}`, nothing happens | 400 "Everything is done" |
| POST `flow/video/stop` | only a running video becomes `stopped` | any video does, also a new or finished one |
| POST `flow/video/park` | refused for a new or finished video | always taken |
| POST `flow/video/new` without a title | "Video n" | an empty title |
| POST `flow/video/give` | also `add`; checks the kind of file, refuses another recording once used | takes anything |
| POST `flow/skill/test` | refused without a finished video of this project or without trust; ends with "done, N credits" | always one made-up line |
| POST `flow/proposal` `yes` twice, `back` without a yes, `try` while trying | refused | `yes` writes again; `back` breaks (500) |
| POST `bin` | `{ok, id}`, into the trash | `{ok}`, gone |
| POST `settings` | known keys with good values only | everything |
| POST `phone` | `on, off, code, remove, relay, renew, lead` (as the checks use them) | only `lead`; the rest 404 |
| POST `lead` `stop`, wrong `do` | stops; refused | `{ok: true}` |
| refusals | first letter small in the engine ("there is no such...") | capital |

`flow_engine_count.py` runs the stand-in's own drawing (`count_shorts`) in the real engine: that is what keeps the two together, and `X(stand-in, engine)` in
`test_flowpages.mjs` lists the places where they give different answers on purpose.
`test_phone.py` compares the phone's `state` with the made-up data of `phone/api.js` key by key: a good pattern. The PC's stand-in has nothing like it.
Smallest guard for the whole table: one case that asks both servers for the same six GET routes and compares the sets of keys.

What the checks expect from others: `copy.json` `{address, key, videos}` or `{skip}` (`flow_engine_count`), `{address, code, app, key, videos, picture}` (`phone_copy`);
`FLOW_STAND_IN` = a JSON file `{"[video/]agent.step[:note|:adjust|:again|:request]": text | list | {text, edit, fail, cost}, "real": [tools], "hooks": true, "_learner": {...}, "_lead": [{when, calls, text}]}`.
