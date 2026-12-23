# 1. The engine (24 December 2026, read only)

Read whole: `flow.py`, `flow_skill.py`, `flow_work.py`, `flow_learn.py`, `flow_app.py`; beside them `safe.py`, `credits.py`, `crew.Worker`, and the
places in `phone_app.py`, `desk.py`, `lead.py`, `flow_tools.py`, `preview/` where the five are used. No code changed, no model, app or check started.
Lines are those of 24 December; go by the function names. READ = followed in the code. PROBE = a pure function called with made-up values. GUESS = not followed to the end.
What `BACKEND HANDOVER.md` 4.1 to 4.6 says is not repeated.

## A. Findings, worst first

### 1. An agent that is stopped or breaks in the middle of its edits starts again without knowing that its half-done work is still in the video
- **Where:** `flow.py` `work` (704, second try at 722), `put_back` (263), `stop` (248), `begin` (655); `flow_work.py` `message` (149, 167), `one` (415).
- **Wrong:** nothing takes the edits back, and nobody tells the agent. "Its things are still in the video: take out what you replace" is said only after "Run again from here" (`job.again`). After a break, a Stop or a closed app the first work begins with mode "" and a new conversation: the message is that of an empty video.
- **He would see:** scenes or texts laid twice, or an agent that pays again to fight names that exist already. The work after it is built on that.
- **Looked for a guard:** no undo and no saved point anywhere in `flow*.py`. An agent that is given the live state by a "gets" could notice it; one without cannot, unless it looks by itself.
- **READ. High.**
- **Smallest fix:** when a step is put back or tried again and `run.d["touched"][agent]` is not empty, set `pend["again"]` (second try: `job.again = True`).

### 2. What a stopped, killed or stuck agent has used is counted nowhere
- **Where:** `crew.Worker.ask` (`worth` is set only from the "result" at the end of an answer), `Worker._watch` (kills after ten silent minutes), `flow.halt_job`, `flow_work.talk` (`job.spend(w.worth - before)` is then 0).
- **Wrong:** a whole work is often ONE answer. The Animator of the first real run took 1,432 credits in its first work. Stopped after four of its five minutes it shows 0. The diary gets 0 too, so the page Usage is wrong as well.
- **He would see:** fewer credits than were used, after every Stop, every ten-minute break and every closing in the middle. The ceiling counts too little by the same amount.
- **READ. High** (money). How much Claude bills for a killed answer: not known.
- **Smallest fix:** add up the tokens that each "assistant" message carries, price them with the table in `diary`, and use that sum when no "result" came.

### 3. A crash loses what was paid since the last save: the credits, the finished pieces of a crew, and the list of what an agent changed
- **Where:** `flow.Job.spend` (77), `flow_work.crew` (549, `kept[k] = ...`), `flow_work.keep` (338, `touched`, `edits`). None of them saves; `flow.json` is written only by `changed()`, when some step begins, ends or he does something.
- **Wrong:** in a long step nothing is written. The real Minecraft run had one crew step of 5,944 credits in seven minutes: a power cut near its end loses every piece, and all is paid again. After a crash the log of an agent also lacks what it laid before.
- **He would see:** the same work paid twice, and a video that says fewer credits than the page Usage (the diary is written at once: two truths for one sum).
- **Not touched by this:** Stop and closing the app the normal way save (`stop` calls `changed`).
- **READ. High** for crews.
- **Smallest fix:** save after each finished piece and each payment, at most every few seconds.

### 4. On a branch, a number or the questions of an agent cannot be taken away
- **Where:** `flow_skill.py` `diff` (242) and `laid` (254), with `bare` (92).
- **Wrong:** a branch keeps fields that differ. `off_after` and `questions` are taken out of the item when they are empty, and a missing field is not a difference. `fresh` had the same trouble and got its own way out.
- **PROBE:** main has "off after 5 videos" and one kind of question; both were cleared as on a branch; the difference came out empty; read back: 5 and the question again.
- **He would see:** he clears it on a branch, the app says yes, and it is back. "Take it back" of a proposal on a branch fails the same way.
- **Medium.** **Fix:** in `diff`, also write each field that main has and the item lacks, as None (or [] for questions); `tidy`/`bare` drop it again after laying.

### 5. A file is measured while the whole run is locked
- **Where:** `flow_app.py` `Flows.add` (106): `ffprobe`, up to 60 seconds for each file, inside `with r.lock`.
- **Wrong:** everything that asks this run waits: its page, its agents' edits and progress, Stop. `Phone.state` goes through all videos and takes each lock (`Phone.video`), and so does the assistant (`lead.py`), so one slow file (OneDrive still fetching it, a sleeping disk) holds up the phone's whole picture.
- **READ** (the lock), **GUESS** (how often it is slow). **Medium.** **Fix:** measure first, then take the lock only to append.

### 6. An error while the next steps are being started is swallowed, and the video says "working" for ever
- **Where:** `flow.finish` (735) ends with `pump()`; `work` (719 to 721) catches any error and calls `fail`, which does nothing because the step is "done" already (`mine` is false).
- **When:** a full disk or a file held by OneDrive in `store` or `save`; any error other than `SkillError`, `OSError`, `TimeoutError` out of `flow_learn.record` (`flow.record` catches only these three), which would keep a finished video from ever being "finished".
- **He would see:** nothing works, nothing is asked, and `status()` answers "working" (PROBE: running, one step done, one to do gives "working").
- **READ** for the way, **GUESS** for how often. **Medium.** **Fix:** in `work`, when `fail` had nothing to fail, say it as "Video" and set the state to stopped; in `record` catch every error.

### 7. A video that waits for an answer or stands at the ceiling is called "stopped" after the app was restarted
- **Where:** `flow_app.Flows.state_of` (77) against `flow.FlowRun.status` (205): two copies of one rule; the first does not know questions and the ceiling.
- **PROBE, the same data through both:** open question: "stopped" / "waits". Ceiling: "stopped" / "waits".
- **He would see:** the list says "stopped", with no "waits for you", until somebody opens the video (the phone or the assistant opening it is enough).
- **Medium.** **Fix:** one function for both.

### 8. The PC's list has a third rule for the same word, and it disagrees with the engine
- **Where:** `preview/list.ts` `run` (32 to 34) against `flow.status`.
- **Wrong:** at each event the page works the word out by itself: a broken step gives "waits for you", the engine says "failed"; a video he STOPPED with an open approval gives "waits for you", the engine says "stopped". Asking the server again turns it back.
- **READ. Medium.** **Fix:** put `status` into `view()` and let every page use it.

### 9. Taking an agent or a resource out of a project takes its credits and versions out of the existing videos
- **Where:** `flow.refresh` (137, 143), called when a video is only opened (`Flows.video`, `Phone.run`) and for every loaded video at each change of the project (`Flows.told`). The sum of a video is the sum of the steps that are left (`view`, 185).
- **Wrong:** also for finished videos. What is taken out is forgotten at the next save. If a thing with the same id comes back it begins at version 0, and version 1 is then written over the old file (`store`).
- **He would see:** a finished video that costs less than yesterday; the page Usage still counts the old sum (it reads the diary too).
- **READ. Medium.** **Fix:** put the credits of a removed step into `run["gone_credits"]` and count them; leave finished videos as they are.

### 10. Steps are known by their place, so a work put in front moves everybody's state by one
- **Where:** the key `<agent>.<number>` in `flow.refresh`, `FS.needs`, `flow_learn.expected`, `kept` of a crew.
- **PROBE:** works a, b are steps 0, 1; with c in front, step 0 is c. The state "done" of a now stands at c, b's stands at a, and b is new.
- **He would see:** after such a change in a running video: a step that never ran counts as done (it is asked only for what is missing), wrong "usual" credits, and the ceiling reckoned from another step's price.
- **READ and PROBE. Medium**, only when he changes the order of works. **Fix:** give each step an id of its own.

### 11. "Run" does not start a broken agent on the PC, but does on the phone
- **Where:** PC: `video.ts` (188) posts `video/run`, `flow.start` leaves failed steps alone. Phone: `Phone.act("run")` also sends `go_on` for each.
- **He would see:** Stop, then Run on the PC: "running", and nothing moves until he finds "Go on". After the limit of the Claude plan each broken agent needs its own "Go on".
- **READ. Medium to low.** **Fix:** move the phone's loop into `flow.start`.

### 12. A crew that is tried again after "Run again" or for a new resource does all its finished pieces once more
- **Where:** `flow_work.crew` (520 to 526): the pieces done before the break (`half`) are used only when `job.resume`; with `job.again` or `job.missing` every piece is redone at the second try. A note to the whole crew: the same.
- **He would see:** one subagent of forty breaks, forty are paid twice. **READ. Medium.** **Fix:** use `half` also when `job.attempt > 1`, and after a "Go on".

### 13. A project file can grow until the app refuses to read it
- **Where:** `flow_skill.write` does not look at the size, `read` refuses more than 4 MB (272). In it lie the learner's data: up to 120 proposals, each trial with up to 20,000 letters per thing before AND after (`Flows.try_it`), 40 records of up to 9,000 letters, 60 lines of history, some with the whole state before.
- **He would see:** "the file is too large to be a skill": the project and all its videos stop. About a hundred trials of one thing would do it, fewer when an agent gives several.
- **READ**, not reached yet. **Low likelihood, high harm.** **Fix:** refuse in `write`; keep the texts of trials beside the skill, not in it.

### 14. The project file is not written as safely as everything else
- **Where:** `flow_skill.write` (295) has its own copy of `safe.write_text`, without the flush to disk (`fsync`) and without the plain words for a full disk; a failed write leaves a `.new` file behind. The older `skills.write` does the same.
- **He would see:** after a power cut possibly an empty or broken project; no copy is kept. **READ** (the difference), **GUESS** (that it happens). **Medium to low.** **Fix:** call `safe.write_text`.

### 15. Slow writing under the lock
- **Where:** `flow.save` writes the whole `flow.json` with `fsync` under the run's lock at each change; it waits up to 9.5 seconds when OneDrive holds the file (`safe.write_text`). `keep_rule` and `record` wait up to 60 seconds for the project's lock while they hold the run's. `usually()` reads the `flow.json` of ALL videos under it at the first look after a start (`flow_learn.beside`).
- **Grows:** the pieces of every crew stay in `flow.json` as full text. The largest here: 144 KB, 118 of them such pieces. `flow/asked/` and old versions are never cleaned (a talk of 96,000 letters is written again for each correction).
- **I looked for two locks taken in opposite order and found none** (always run, then `Flows.guard`, then the project's lock).
- **READ. Low today.** **Fix:** keep the crews' pieces in files of their own.

### 16. Smaller
| What | Where | Sure | Bad |
|---|---|---|---|
| An approval names the thing, not the version. The phone is safe (its item belongs to one question); the PC's page sends only `resource`. The handover (part 6) says a yes belongs to one version | `flow.approve`, `video/approve` | READ | low |
| A note while the maker is busy or held: its question is marked answered, but the thing still stands at "approval", so the phone goes on asking | `flow.note` (352) | READ | low |
| `r["limit"]` stays after "Go on": a sum he later raises or lowers in the project does not hold for that video, though the text names the new one | `flow.dear` (443, 447) | READ | low |
| The first videos of a project have no ceiling for a step (nothing is "usual" yet), and the sum for a video is empty by default. A single agent is only counted after its answer, so no ceiling stops it in the middle | `flow.dear`, `flow_skill.NUMBERS` | READ | medium for customers |
| If `rouse` breaks in a test of one agent, the test stays "being tested" until a restart (it stands before the `try`) | `flow_app.tested` (186) | READ | low |
| App closed during a trial: the branch "try ..." stays in the project | `flow_app.try_it` | READ | low |
| The learner's answer is paid but not counted when it breaks | `Learner.ask` | READ | low |
| A project that cannot be read for a moment stops the run until the next event; only the page shows why | `flow.refresh`, `pump`, `settle` | READ | low |
| A video whose `flow.json` is broken vanishes from the list without a word | `Flows.videos` (72) | READ | low |
| After "cannot go on" the state is "stopped" without `halted`, all other stops have it | `flow.settle` (885) | READ | low |

## B. Checks and claims
- `tools/test_flow.py` 119, "the app was closed in the middle of paid work", writes the word "working" into the file by hand. It proves the state, not that credits, crew pieces or edits survive. Nothing covers findings 1, 2, 3.
- No check stops an agent and looks at the credits. The stand-in counts its cent BEFORE it works (`StandIn.ask`), so it could not show finding 2 either.
- `CLAUDE.md`: "a restart in the middle of a run" is proven for the state only. "Build 2 ... Not proven: any of it with a real model" contradicts the line above it on the first real runs.
- No function of the five files is without a caller (counted by name).
- The older engine is still needed: `flow_app.worker` (`crew.Worker`), `flow_tools` (`crew`, `crew_slots`, `workflow`), `flow_skill` (name, lock and key from `skills`), `FlowChat` (`skill_chat`), and the routes for old projects in `app.py`.
- Doubled: writing a file (14), a video's word (7, 8), Run (11).

## C. The open faults of the real runs
| Fault | Now | Shown by |
|---|---|---|
| A reviewer undoes what was approved after a note | repaired | `flow.approve` (`stands`), `not_his`, `routes`; `flow_work.standing` |
| Fresh eyes are fresh only once | repaired | `flow_work.anew`, `message`, `one` (closes the talk) |
| More than 15 things in one line | repaired | `flow_work.log`, `by_name_and_time` |
| "edit" sends agents to a file they cannot open | repaired | `tools.how`, `HOW` |
| A project cannot say the shape of its videos | repaired | `flow_skill.set_shape`, `flow_app.new_video` |
| `fresh` and `shape` have no switch on the page | **still there** | no such field in `preview/skill.ts` |
| A plate cannot touch the edge | repaired (`over_edge`) | outside my area; its check is in `test_flow.py` 392 |
| Closing words and refused edits are lost | repaired | `flow.finish` (`said`), `flow_work.edit`, `closing` |
| Closing words are cut at 400 letters, from the front | **still there** | `flow.finish` (739) `[:400]`; for a crew `flow_work.crew` (573) |
| The reviewer is not told the maker's doubt | **partly:** told when the maker also gives a "log" (the words are added in full); not when it gives only a "change" | `flow_work.by_code` (372) |
| `how` and looks leave no trace | **still there** | `tools.edited` answers `how` itself; `Flows.tool` "look" notes nothing |
| What code finds is checked only once | **still there** | `flow_work.understood` (456 `k == 0`, 464 `break`) |
| A video made by a tool is not seen on the video's page | **still there on the PC**, text only; the phone shows it | `Flows.get` "video/resource"; `phone_app` `Copies.source` |
| The whole talk is read and paid again for each correction | **still there** | `flow_work.one` (434) closes an agent with one step |
| The warning adds a note's round to the first | **still there**, and the "usual" is made from such sums too | `flow.dear` (444), `flow_learn.steps_of` |
| He says yes before a reviewer has read the new version | **still there** | `flow.finish` (759 to 765): mode "note" goes to approval at once |
| The yes protects the whole thing, not what the note touched | **still there** | `flow.approve` (331) |
| The question after a note does not say what was done | **still there:** `said` is used only when nothing changed | `flow.finish` (765) |
| "The video is finished" is said by the last box | **still there** | `flow.settle` (881) |
| A new video is 1 second long | **still there** | `edit.py` (52) `"end": 1.0` |
| No code looks at the picture before a model | **partly:** newer kinds have checks of their own, nothing general | `CHECKS` in `flow_tools_*.py` |
| Ears does not hear by itself | **still there** | `flow_tools_talk.talk_ears` |
| A thing approved without a note, changed by a reviewer, does not wait again | still there, on purpose | `flow.mended` (859) |
| Another agent changes an approved thing that has no stop | still there, on purpose | `flow.finish` (772) asks `stops(g)` |

## D. WORDS
**The state of a video** (one state, up to five words)
| Engine | PC list `list.ts:11` | PC video page `video.ts:52-53` | Phone `phone/h/app.js:22` | Assistant `lead.py:208` |
|---|---|---|---|---|
| new | not started | Ready to run | New | not started |
| working | working | Working: ... / Running | Working | being made |
| waits | waits for you | Waits for you: n | Waits for you | waits for him |
| stopped | stopped | Stopped | Stopped | stopped |
| failed | stopped by a problem | Waits for you: n | Stopped (`phone_app.py:19` maps failed to stopped) | stopped by a problem |
| finished | finished | Finished | Ready | ready |
| parked | parked | Parked | Stopped | put aside |

**Finished:** "The video is finished." `flow.py:881`; "The video ends here, as you chose." `flow.py:881`; "The video is ready" `phone_app.py` (`inbox`); "... is ready." `desk.py` (`happened`).
**Not now, two different acts:** the whole video rests: "Not now" `video.ts:160`, `phone_app.py` (go_on), agents' choices `flow_work.py:77`. Only this question waits: "Not yet" `place_notifications.ts:29,53,76`, `phone/h/app.js:97,103,117,171`.
**Its result:** "Parked" `video.ts:53`; "The video rests. Everything made is kept." `flow_app.py:300`; "... rests." `lead.py:169`; "You put ... aside." `desk.py:214,254`; but "Put aside; nothing of it moved." `lead.py:361` means "Not yet".
**Going on:** "Take it up again" `video.ts:52`; "Go on" `desk.py:214`; "Run"; "Go on" / "Try again" for one act, `desk.py:35-70`.
**An agent that stopped:** "broke" `graph.ts:50` (AGENT_SAYS); "I stopped: ..." `flow.py:734`; "Failed" `app.js:23`; "... stopped" `phone_app.py`, `desk.py`.
**Project, skill, workflow:** "this skill has no agents yet" `flow.py:246`; "The skill has grown" `flow.py:152`; "there is no such agent in this workflow" `flow.py:361,401`; "Change the drawing of the skill, then press Run." `flow.py:885`; "there is no skill '...'" `flow_skill.py:271`; "The project ... came from a file" and "the file of the skill ... was changed", both `flow_skill.py:283`; "Open the skill" `video.ts:123`; "Open the project" `desk.py`.
**The money limit:** "The ceiling is reached", "your sum for a video is ..." `flow.py:447`; "Ceiling" `video.ts` (`ceiling`); "sum for a whole video" `flow_learn.py:144`; "Above the expected credits" `phone_app.py`.
**What he writes:** "note" (engine), button "Give feedback" `video.ts` (`answers`, 132).
**Going without:** "Go without" on buttons; "(gone without: the owner has none)" `flow.py:293` can be read on the page.

## E. JOINS
**Events** (`App.tell`, to `/events`)
- `{type:"flow", video:"projects/<folder>", run:VIEW}`, about three a second at most. A test or trial sends the same with `video:"test/<id>"`.
- `{type:"flow_skill", name, was?}` (was = the old name). `{type:"flow_chat", name, agent, who, text, branch}`.

**VIEW** (`FlowRun.view`)
`state` new|running|stopped|parked|finished; `credits`; `parked` null|{why, at}; `word`; `off` [key]; `expected` {credits|null, seconds|null, unknown}; `hold` null|{why:"step"|"video", step|null, limit, credits, done[], missing[]}; `back` agent|null; `wrong`? text
- `requests` [{id, step, on, to:"you"|step, kind:"more"|"change", text, offer, state:"open"|"done"|"no", answer, v, at}]
- `questions` [{id, step, name, text, choices[], guess|null, state:"open"|"guess"|"answered"|"dropped", answer, at}]
- `resources` {id: {state:"empty"|"give"|"making"|"approval"|"check"|"ready", v, notes[]}}
- `steps` {"<agent>.<n>": {state:"todo"|"working"|"waits"|"done"|"check"|"failed"|"left", mode:""|"note"|"adjust"|"request", now, progress, error, credits, seconds, waits:null|{for:"request"|"question"|"hold", id}, over:""|"warn"|"stop", expected:null|{credits, seconds}, said?, refused?}}
- `notes` [{id, on, at, text, open, reach, when, done?}]; `says` [{id, who, text, ask:null|{kind:"approve"|"give"|"go_on"|"question"|"ceiling", resource?, request?, agent?, question?}, done, at}]
- **Not in it:** the word of `status()`, `halted`, `asleep`, `limit`, and `to`, `note`, `news` of a line. Phone and desk take these from the run itself.
- **Differs:** every `at` is a number (seconds since 1970; in a note: the second of the video). `graph.ts` types `at` of requests, questions and parked, and `skill.ts` that of proposals, as text.

**Word of a video** (`status()`, lists): new|working|waits|stopped|failed|finished|parked. "working" also when nothing works (6).

**GET /flow/...**
| Route | Asks | Gives |
|---|---|---|
| skills | - | {skills:[{name, branches[], videos:[{name, title, state, branch}], proposals, problem?, outside?}]} |
| skill | name, branch | {skill:SKILL} |
| project | name | {project:{name, proposals:[{id, at, branch, about, kind, text, videos, change:[{what, was, now}], state, can:{yes, try}, trial}], history:[{at, did}], learner:{state:"works"\|"rests", credits}}} |
| tools | - | {tools:[{id, about}]} |
| skill/chat | name, branch, agent | {lines:[{who, text, at}]} |
| video | name | {video:{name, title, skill, branch}, skill:SKILL, run:VIEW, materials:MAT} |
| video/resource | name, id, v? | {kind, v, text}; no files |

SKILL = {name, branch, format:2, numbers:{asks, warn, stop, video}, shape, resources, agents, back:[{from, to}], branches, trusted, outside?}. MAT = {variable:[{id, name, length, given}], fixed:[{name, agent, count}]}.

**POST /flow/...** (a refusal is `check.Refused`; only `skill` answers {ok:false, why})
| Route | Body | Gives |
|---|---|---|
| skill | name, branch, ops | {ok, skill} or {ok:false, why} |
| skill/new | name | {ok, name} |
| branch | name, do:new\|up\|delete, branch, from | {ok, branches} |
| proposal | name, id, do:yes\|no\|try\|back | {ok, project} |
| skill/chat | name, branch, agent, text | {ok} |
| skill/pick | name, branch, id, to:fixed\|examples | {ok, skill} |
| skill/test | name, branch, agent, video | {ok} |
| video/new | skill, branch, title | {ok, video} |
| video/pick; video/add | video; + files[], paths[] | {materials} |
| video/give | resource, material: id \| [ids] \| {text} \| null, add? | {ok} |
| video/approve | resource (no version) | {ok} |
| video/note | on (thing or agent), text, at, reach:video\|when\|fits\|always, when, reason | {ok} |
| video/answer | id (question or request), choice (number) or text | {ok} |
| video/again; go_on; park; word | agent; agent or nothing (= the ceiling); text; text | {ok} |
| video/run; stop; leave | - | {ok} |

`video` or `name` names the video. The phone's reach is video|kind|always (`Phone.act` turns kind into when, always without the case, so the rule says "in videos like <title>").

**Files:** `flow.json` = {skill, branch, materials[], run{...}, touched, edits, crews, half, game?, testing?, old?}; `flow/<resource>/v<n>.json` = {text, files[], data?, none?}; `flow/asked/<step> <nnn>[ mode].txt`; `skills/<Name>.flow` (signed; `learn` inside).
**Diary lines others read:** `flow job` {video, skill, branch, step, mode, model, worth, tokens}; `flow` {video, do, on, text, moment, reach, choice}.
