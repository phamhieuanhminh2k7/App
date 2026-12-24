# The whole code read once (24 December 2026)

Six helpers read one area each; I read their notes and the joins. No code was changed, no check or app was run. Faults already in `BACKEND HANDOVER.md` 4 are not repeated.
Details, line numbers and smaller findings: `1 engine.md`, `2 server.md`, `3 phone.md`, `4 desktop.md`, `5 tools.md`, `6 checks.md` beside this page (about 100 findings).
**Sure:** READ = followed in the code; PROBE = also tried with made-up values; GUESS. **\*** = I read the deciding lines again myself; the rest stands on one helper's reading.

## A. Findings, ranked

### High
| # | Where | What is wrong | Sure | Smallest fix |
|---|---|---|---|---|
| 1 | `safe.heavy` | The "one heavy job" lock counts as dead after 20 minutes although films may take 60; the first job then deletes the second one's lock, so several films draw at once. A lock left by a dead program blocks everybody for 20 minutes. Waiting ignores Stop. Export (`App._make`) never takes the lock | PROBE * | Ask whether the process lives; a mark per holder; `job.check()` while waiting; lock in `_make` |
| 2 | `flow.put_back`, `flow.work`, `flow_work.message` | An agent that was stopped or broke in the middle starts as if the video were empty; its half-done edits stay and nobody tells it. Things can be laid twice | READ * | If it has touched the video, start it with `again` |
| 3 | `crew.Worker.ask`; `flow.Job.spend`; `flow_work.crew` | What a stopped, stuck or killed agent used counts as 0: the cost comes only with the end of an answer. A crash also loses finished crew pieces since the last save (largest step so far: 5,944 credits) | READ * (first part) | Count tokens of each message; save after each piece |
| 4 | `skills_ui.nomoney` | A "$" sum in a script becomes credits: "$3 billion" reads "3,000 credits billion" in Notifications, on the phone, and in what agents get back from the tools `edit` and `look`, so it may enter the video | PROBE * | Clean only cost lines, never content |
| 5 | `App.new`, `App.open` | On a new PC no video can be made: "the start page asks for it", but it does not. Only Settings, General sets the folder | READ * | A default folder |
| 6 | `post()` in `app.ts`, `ops()` in `skill.ts` | After one lost connection the builder silently saves nothing more until reload; the assistant's box and the answer buttons stick, a chat message is lost | PROBE * | `post()` catches, says so, returns null |
| 7 | `sendTo` in `phone/h/app.js`; `Upload.take`/`whole` | "Choose the file" fills the video's FIRST missing thing, not the one asked for. Separately, a file that arrived whole can stay unused and is deleted after 7 days | PROBE * | Use the card's own `needs`; call `whole()` when the last line ends |
| 8 | `flow.status`, `Flows.state_of`, `list.ts run()`, `Phone.STATES` | Four rules for one video's state (table B1). Because "waits" wins over "working", the phone hides Stop while agents still spend | PROBE * | One function; send its word with every event, plus "at work" |
| 9 | `app.running`, `main` | "Is the app open?" asks `/videos`, which walks every file, and waits 3 s. If slow, a second server starts on the same videos; "Go on" there pays twice | READ *; how often: GUESS | A lock on the state folder; a light route |
| 10 | `flow_tools_mc.mc_finish` | Every Minecraft video gets the subtitles and 45.1 s of "Minecraft Recipes Are Broken" | READ * | Hand over this video's words |
| 11 | `flow_tools_explainer`, `_words`, `_mc`, `_talk` | Stop cannot end their programs: a film draws on for up to an hour and holds the lock. Map and data do it right | READ | One shared `run()` |
| 12 | `Flows.get` "video/resource", `video.ts` | A film made by a tool (talk, map, data, words, explainer, Minecraft) cannot be seen on the PC's video page; the phone shows it | READ * | A route for a resource's files |
| 13 | `mc_places` | Two Minecraft videos build on the same spots, but what stands there is noted per video | READ | Keep the note in the game's folder |

### Medium
| # | Where | What is wrong | Sure | Smallest fix |
|---|---|---|---|---|
| 14 | `video.ts give()` | The last missing material starts the run (and spends) on this page only; Notifications, phone and assistant do not | READ * | **Ask the owner**, then one rule in the engine |
| 15 | `flow.refresh` | Deleting an agent takes its credits out of old videos and their ceiling; Usage keeps them | READ | Keep a sum "gone" |
| 16 | `Flows.add` | ffprobe, up to 60 s a file, runs inside the run's lock: page, Stop, phone and assistant wait | READ * | Measure before locking |
| 17 | `flow.work`, `finish` | An error while the next steps start is swallowed; the video says "working" for ever | READ; how often: GUESS | Stop the run and say so |
| 18 | `video.ts noted()` | A note loses its picture, the drawn box and the file | READ | Put the place into the text; refuse files openly |
| 19 | `Lead.do_settle` | "Put aside; nothing of it moved" is said although, for a broken agent, the whole video rests | READ * | Another sentence |
| 20 | `Phone.inbox`, `Lead.news`, `desk.WHY` | Raw program errors reach Notifications and the phone. All 27 stop reasons tried from the newer tools have no plain words in Activity | READ, PROBE | One `plain()`; collect reasons from the code |
| 21 | `flow_skill.diff` | On a branch, "off after" and an agent's questions cannot be cleared: they come back | PROBE | Write the empty value too |
| 22 | `ws_voice`, `ex_voice` | The voice's credits are not booked and the ceiling is not asked | READ | As in `map_voice` |
| 23 | `map_voice`, `data_voice` | One "no network" is remembered: the film stays silent after "Go on" | READ | Remember only real refusals |
| 24 | `flow_tools.runs_code` | Data stories count as "runs code" because of the word `importlib`: a false warning at Trust | PROBE | Import it another way |
| 25 | `Edit.run`, `History.save` | A change can stay while the answer says nothing changed | PROBE | `safe.write_text` |
| 26 | `take()` in `app.ts`, `skill.ts files()`, `video.ts dropped()` | After a restart an old window looks alive but is not; late answers land in whatever is open by then | READ | Reload on return; compare names |
| 27 | `lead.ts send()` | The PC never tells the assistant which video is open; the phone does | READ | Send `video` |
| 28 | `api.js`, relay | A cut line can repeat a paid note or a new video; an upload gives up after one short break | READ | One id per act; keep retrying |

## B. Where the parts disagree
**B1. State**
| Case | Engine | List before the video is loaded | PC list after an event | Phone |
|---|---|---|---|---|
| an agent broke | failed | failed | waits | Stopped |
| stopped by him, approval open | stopped | stopped | waits | Stopped |
| only a question or the ceiling waits | waits | stopped | waits | Waits for you |

**B2. "What waits"** is counted five ways: the bell (`Desk.waiting`), the assistant (`Lead.now`: without things missing in videos not begun), the video's page (`graph.ts waiting`: without guesses, with things put aside), project rows (`list.ts`: counts videos), the assistant's own list. He can see 3, 2 and 1 at once.
**B3. Credits:** video = steps that are left; Usage = steps plus diary (15, 3); two voices in neither (22).
**B4. Run:** on the phone it also retries broken agents, on the PC it does not.
**B5. Search:** the page's own search does not ignore accents; the better `/desk/search` is called by no page.
**B6.** No helper found a request that the server cannot read; I did not compare every route again myself.

## C. Words
The usual words; every place with its line is in the WORDS part of each helper's page.
| Thing | PC list / video page | Notifications, Activity | Phone | Assistant | Take |
|---|---|---|---|---|---|
| video finished | finished / Finished | is ready | Ready | ready | Finished |
| an agent broke, the video | stopped by a problem / Waits for you | stopped | Stopped | stopped by a problem | Stopped by a problem |
| an agent broke, the agent | broke | stopped | Failed | - | Stopped |
| video rests | parked / Parked, "Take it up again" | "You put ... aside", Go on | Stopped | rests, put aside | Resting |
| one thing later | - | Not yet, Leave it for later | Not yet, Leave it for later | put aside | Not yet |
| whole video later | Not now | Not now | Not now | (19) | Rest this video |
| start | Run | Go on, Try again | Start, Go on | started | Start / Go on |
| project | "Open the skill" (`list.ts`, `video.ts`) | Open the project | Projects | project | project |
| the limit | Ceiling, "Video at most" | your sum for a video | Ceiling | ceiling | ceiling |

"Skill" and "workflow" also remain in refusals he reads (`flow.py`, `flow_app.py`, `flow_skill.py`).

## D. Checks and claims
- 21 of the 24 code tools have no check of what they do; stand-in runs replace them (READ).
- On this PC the real voice, cut, captions, PC upload and notification-locking cases are skipped, and `check_all.py` still prints "ok" (READ).
- `test_sound.py`, the only check that no code makes sound and that the voice key never leaks, is in no list (READ).
- `check_all.py` with a mistyped name runs nothing and ends green. It misses a video made and deleted again in `projects\`, and changes in `phone\` and `design\`.
- Cannot fail: `test_cutouts.py`, `test_preview.mjs`, `stress_flow.py`, `stress_cases.py`, `test_animkit.py` here, three cases of `stress_faults.py`.
- **Not true in `CLAUDE.md`:** checks "delete nothing outside" their folder (`test_phone_page`, `test_away_page` and `test_place_notifications` rewrite pictures in git); the assistant "never shows a program's own error" (20); build 2 is both run and "not proven" with real models; 66 and 70 cases for one check.
- Good: every row marked "Closed" in the handover has real cases.
- Nothing checks: findings 2 and 3, export, the chat beside a video, a path with accents.

## E. The older engine
- **Must stay:** `crew.Worker` (runs every agent), `crew.Run`, `Game`, `Setup`, most of `crew_slots.py`, and the signature in `skills.py`, which signs every new project.
- **Can go now**, about 1,300 lines: `PlanRun` and its helpers, `skill_sound.py`, `code_setup_short`; some with their checks.
- **Can go if the owner drops the old `.skill`:** `workflow.SkillRun`, `App.skill_*`, about fifteen routes no page calls.
- `phone/a` to `phone/g` (229 files in git) serve only the "Design" choice in Settings and cannot work through the relay.

## F. Real use
- **Grows without end:** `logs\` (and all days in memory), `trash\`, `cache\frames`, `cache\tmp`, old chats; outside the app `~/mc-film/out` (8.5 GB) and `~/kinds-work` (1.1 GB).
- **Other PC:** the footage analysis needs `D:\Claude\Among us (2)`, which is not here. The default voice key path names the first PC's user.
- **Second Windows account:** no fault found with its own copy of the app.
- **Accents:** no fault found in the code. But the Write tool again wrote into the twin folder; other helpers' files may lie there.
- **One typing mistake in any kind's tool file** stops the whole app from starting (`flow_tools.py`, last lines).

## G. Open faults of the real runs
**Repaired:** the seven in `ENGINE REPAIRS.md` and most small ones.
**Still there:** closing words cut at 400 letters; a corrected answer is not checked again by code; his yes comes before the reviewer has read, and covers the whole thing; the question after a note does not say what was done; the whole talk is paid again for each correction; a note's cost is added to the first round in the warning; a new video is 1 second long; "finished" is said by the last box; `fresh` and `shape` have no switch; only crews get pictures; "both" sends a remark to the whole crew; places shown only at noon; `talk_ears` cannot hear; word times lose numbers; the lock (1).
Full tables: `1 engine.md` C, `5 tools.md`.

## The ten to fix first
1. The heavy-work lock, and Stop for every tool's program (1, 11).
2. A restarted agent must know its half-done edits (2).
3. Count what stopped agents used; save crew pieces at once (3).
4. Leave "$" in content alone (4).
5. A default work folder, so a new PC can make a video (5).
6. `post()` that survives a lost connection (6).
7. The phone's file goes to the thing asked for and is always used (7).
8. One state and one count of what waits, everywhere; Stop while anything works (8, B2).
9. Never two servers on the same videos (9).
10. `check_all.py` shows skips, runs `test_sound.py`, and each kind's tools get one real case (D).

Next: the Minecraft subtitles (10) and films on the PC page (12). One question for the owner: should giving the last material start the video everywhere, or nowhere (14)?
