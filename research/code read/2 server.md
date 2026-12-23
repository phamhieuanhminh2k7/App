# Code read, area 2: the server, the chats, the assistant, the desk

Read whole: `app.py chat.py lead.py skill_chat.py tools.py desk.py places.py diary.py credits.py claude_info.py library.py memory.py safe.py
pick.py changes.py edit.py plan.py preview.py resources.py`, `DESK ROUTES.md`, `flow_app.py`, `skills_ui.py`.
Followed outside: parts of `flow.py`, `phone_app.py`, `flow_learn.py`, `crew.py`, and the pages that call these routes.
Line numbers are of 24 December, while others were changing files: trust the function's name first.
READ = followed in the code. PROBE = a harmless call in a temp folder. GUESS = not proven.

## Findings, worst first

### 1. Every "$" amount in a video's own words is turned into credits (high, PROBE)
- Where: `skills_ui.nomoney`, `nomoney_deep` (12-23). Used by `App.tell` (all events), `App.tool` (what EVERY agent gets back), `Desk.items`, `Desk.activity`, `Lead.state`, `Phone.state`, `Phone.resource`.
- Wrong: it cannot tell the app's own costs from the content. `"Apple paid $3 billion"` -> `"Apple paid 3,000 credits billion"`; `"$1,000 bills"` -> `"1,000,000 credits bills"`.
- He sees: a script that waits for his yes in Notifications and on the phone says "3,000 credits billion". The same script on the video's page is right, because `GET /flow/video/resource` does not pass there. A run's lines on that page are right when it opens (`GET /flow/video`) and wrong after the next event `flow`.
- Worse: an agent that looks with `edit show` reads the changed text and may write it into the video. A data story is the likeliest victim.
- The exception for his own words looks for `kind: "you"`; the assistant's and the runs' lines have `who: "you"`, so his own "$5" is changed too (PROBE).
- Smallest fix: say costs in credits where the app writes them, and take `nomoney` off resource texts, tool answers, `says`, `body`, and lines with `who: "you"`.

### 2. A stranger cannot make his first video (high, READ)
- Where: `App.new` (169), `App.open` (82), reached from `Flows.new_video`, also from the phone and the assistant.
- Wrong: both refuse while no work folder is set, and nothing sets one. The text says "the start page asks for it"; `place_start.ts` never does, and the chat's folder button is `hidden` in `index.html`. The only place is Settings, Folders.
- He sees: first run, New project, New video: "Choose the folder Claude works in first: the start page asks for it."
- Fix: use a default folder when none is chosen; the workflows do not need the choice.

### 3. The same video has two states, by which way the page learnt it (high, READ)
- Where: `FlowRun.status` (flow.py 205), `Flows.state_of` (flow_app.py 77), `list.ts run()` (33-34), `Phone.STATES`.

| Case | `status()` | `state_of()` (run not loaded yet) | `list.ts` after an event | phone |
|---|---|---|---|---|
| an agent failed | failed | failed | **waits** | stopped, "Stopped" |
| stopped by him, an approval is open | stopped | stopped | **waits** | stopped |
| running, only a question or the ceiling waits | waits | **stopped** (or failed) | waits | waiting |

- He sees: "stopped by a problem" becomes "waits for you" at the next event, and turns back after a reload.
- Fix: put `status()` into the event `flow` and the view; the page shows it and computes nothing.

### 4. Five counts of "what waits for you" (high, READ)
- `Desk.waiting` (161, the bell): open, not news, not put aside. Counts a missing thing of a video NOT STARTED, a question that went on with its guess, "Above the expected credits", and approvals in stopped videos.
- `Lead.now` (185): the same without the missing things of videos not started. So the bell says 3 and the assistant "2 things wait for you".
- `graph.ts waiting()` (63, the video's page and the tiles): no guess questions, no credit news, and it does not know "put aside".
- `list.ts` (63): counts videos, not things: those in "waits" or "failed".
- `Lead.block`: lists the put-aside ones too, marked "(he put it aside)".
- Fix: one function over the inbox gives the number for all, also per video.

### 5. Two servers can run on the same videos, and nothing guards the data (high when it happens, READ; how often: GUESS)
- Where: `app.running` (725), `main` (742), `FlowRun.__init__`.
- Wrong: whether the app is open is asked with `GET /videos`, three seconds of patience. That route walks every file of every video (`library.projects` -> `size`). With many videos, or OneDrive slow, it takes longer: `running()` says None, port 8770 is taken, and a second server starts on 8771. `--no-open` never looks at all.
- Then: the second reads `flow.json` while agents work, takes the working steps for "closed in the middle", and shows the video as stopped. "Go on" there starts the same agents again: paid twice, and the last writer of `flow.json` wins. `cache/app.json` points to the second only.
- Fix: a `safe.Lock` on the state folder, held while the server lives; and a light route for "are you there".

### 6. A change can be kept while the answer says "Nothing was changed by this call" (medium, PROBE)
- Where: `Edit.run` (`self.save(); h.push(...)`), `History.save` (changes.py), `App.tool`.
- Wrong: `project.json` is written first; `steps.json` is then replaced with ONE `os.replace` without a second try. When OneDrive or a scanner holds it, a PermissionError goes up and the tool says nothing was changed. PROBE: with that one replace refused, the call raised and the new marker was in the project on disk.
- He sees: Claude does the same change twice, and the first has no step of its own to undo.
- After it `History.save` deletes old `.gz` files, also with one try and no guard: the same false answer.
- The same single try: `library.save` (settings), `Info.keep` (`claude.json`). `edit.save`, `Chat._keep` and `safe.write_text` do try again.
- Fix: `safe.write_text` in all three.

### 7. Notifications and the assistant do show a program's raw error (medium, READ)
- `Phone.inbox` puts `text = r.S[k]["error"]` into the item "X stopped"; `Desk.items` passes it on. Activity shows the plain sentence for the same stop (`desk.plain`), Notifications and the phone the raw one.
- `Phone.answer` "Not now" parks the video with `"{title}: {raw error}"` as his reason. `Lead.news` (169) says `"... rests. {why}"` without `human()`; the video's page says "Parked: ...".
- `CLAUDE.md` says of the assistant "It never shows a program's own error". That is wrong for this line.
- Fix: `plain()` in `Phone.inbox`, the raw text in a field `detail`.

### 8. "Put aside; nothing of it moved" can rest the whole video (medium, READ)
- Where: `Lead.do_settle` (361) -> `Phone.put_aside` (372) -> `answer` -> `park`.
- Wrong: for an agent that stopped, "not now" parks the video: nothing new starts, also beside it. The assistant is told only that nothing moved, and tells him so.
- Fix: another sentence for `kind == "permission"`.

### 9. Usage and Activity lean on the day a folder was made on THIS disk (medium, READ)
- Where: `Desk.of_video` (155), `happened` (194), `activity`, `cost` (298), `recent`: all use `os.path.getctime(folder)`.
- Wrong: after a copy to another PC, or when OneDrive or a backup brings the folder back, that day is new. Every older line of the diary is dropped, all events are pushed up to the new day (`max(at, born)`), and the credits lose their dates and fall into the month of the last file.
- Fix: write the day into `flow.json` when the video is made, and use the folder's only when it is missing.

### 10. What a deleted agent cost is gone from the video but stays in Usage (medium, READ)
- `FlowRun.refresh` deletes the steps of an agent that is not drawn any more, with their credits. The video's page, the phone and the CEILING count only what is left; `Desk.cost` adds the diary's lines and still has it.
- He sees: two totals for one video, and a ceiling that allows more than he set.
- Fix: keep a sum "gone" in the run and add it everywhere.

### 11. Things that grow without end (medium, READ; sizes measured on this PC)
| What | Where | Ends? |
|---|---|---|
| `logs/<day>.jsonl` | `diary.note` | never. 2 MB and 7,224 lines on 23 December. The text side is row 16 of the handover; new here: `Desk.lines` keeps the used lines of ALL days in memory and goes through them at each question, and Activity asks up to every 1.5 seconds while a run moves |
| `trash/` | `Desk.put` | never by itself, one by one only; its videos keep their `cache` |
| `<video>/cache/frames` | `media.py` | nothing deletes them. 37 MB in each of two short animations |
| `<video>/chats/*.json` | `Chat.put_away` | never. All of them are read for the versions list (`App.steps`) and `/chats` |
| `cache/tmp` | `safe.tmpdir` | most callers clean up; a kill leaves them (20 lie there), and `sound.py` 225 makes a folder for one file. Nothing sweeps at the start |
| `cache/measured` | `Edit.measured` | never; small |
| `logs/report *.zip` | `Desk.report` | never |
| `Chat.log`, `LeadChat.turns`, `Flows.runs` in memory | | until the app closes |
- Bounded, so no fault: `chat.json` (400 lines for each work folder, but the whole file is written again at every line), a run's `says` (300), the versions (300), the phone's `answers.json` (300).
- Fix: at the start sweep `cache/tmp`; offer to empty the trash after 30 days; delete frames of recordings a video no longer uses.

### 12. A question about an allowance goes where nobody looks (medium, READ)
- `resources.ask_owner` writes `questions.jsonl`; only `tools/test_sound.py` reads it. The tool `fetch` tells the agent "a question went to the skill's waiting list".
- `allowance()` looks for `skills/among_us_short.skill` (PROBE), but the file is `Among Us Short.skill`: what stands in it is never read. No page can set an allowance; `set_allowance` is called only by the checks.
- He sees: "the credits this project may use for its voice are used up", and "Open the project", where nothing can be changed.
- Fix: put the question into the inbox, and the number into the project's numbers.

### 13. The credits of one thing are computed in several ways (low, READ)
- `credits.credits()` with the owner's table `skills/credits.json`; `LeadChat.write_down` with a fixed 1000; `App.choices` sends `PER_DOLLAR` and not the table; the phone's `per_dollar` is 1000; `diary.worth` has a price table of its own (History), agents use `total_cost_usd`. They agree only while nobody writes that table.
- The assistant's own cost is counted in `LeadChat.turns` and shown nowhere. Usage says honestly that talks are missing.
- Fix: one function; drop the table until it is needed.

### 14. A copy of a video takes its whole run along (low today, PROBE)
- `library.copy` says "no chat, no history", but `flow.json`, `flow/` and `chats/` come along: the copy counted 500 credits again. No page calls `/copy` today. Fix: remove the route, or leave these three out.

### 15. Smaller (low, READ unless said)
- `App.remember` writes `cache/app.json` in one go: a crash in the middle loses the work folder (then finding 2). Fix: `safe.write_json`.
- `App._make` (the finished file) does not take the lock for heavy jobs; the phone's small copy and the tools do. So an export runs beside another render.
- `memory.notes` tells the assistant to search a file with Grep and to use `edit`: it has neither.
- `desk.plain`: the pattern `network` hits any reason with that word. "network of roads missing" -> "the internet could not be reached." (PROBE)
- `diary.told` (Settings, History) knows nothing of workflow runs: a day of only workflows looks empty there and full in Activity.
- `History.keep` writes the `.gz` in place: a crash leaves a broken one that is taken for good later.

## Dead or doubled (READ)
- No page calls: `GET /skills /skill /skill/agent /project/workflow /desk/search /desk/recent`; `POST /skill/branch /skill/run /skill/stop /skill/answer /skill/pick /skill/chat /new /copy /bin /crew`. Of `POST /skill` only `voice_key` and `voice_key_default` are used. `/skill/agent` is used by `tools/skill_text.py`, `/bin` by a check.
- With them only an agent's tools can still reach `App.skill_*`, `project_*`, `skill_chat.SkillChat` by itself (`FlowChat` is its child: the class must stay) and `workflow.SkillRun`. Who still needs the older engine: the tool `crew` (the analysis), the tool `workflow` for videos with an old `skill.json`, and `crew.Worker` for every run.
- `library.bin` (the Windows recycle bin): no caller. `pick.py`: `pile`, `skill`, `saveskill`: no caller. `App.panel_key` is set only by `/skill/chat`, so all of its branches are asleep.
- Search is made twice: `Desk.search` ignores accents and finds agents and notifications; the field in the page (`place_search.ts`) does neither, so "tai lieu" does not find "Tài liệu".
- Recent is made twice: `Desk.recent`, and the page's own list in `localStorage`.
- `safe.alive` and `skills_ui.alive` are the same function.

## Looked at and found sound
- A second Windows account with its own copy of the app: another key and state; port 8770 is taken, so it goes to 8771 (READ). A folder SHARED by two accounts would share `cache/app.json`, so one would get the other's window (GUESS).
- `DESK ROUTES.md` against `desk.py`: routes, keys, kinds and event names agree. The table in `BACKEND HANDOVER.md` lacks `import_look` and `before`, `kind` of activity.
- Accents: paths are kept as Windows gives them, files are UTF-8. The trash only renames, and puts back what was moved when one part fails.
- Questions always have 2 to 4 choices (`flow_work`), so none is counted by the bell without being answerable.
- `CLAUDE.md`: nine tools of the assistant is right; its number of checks for `test_lead.py` stands as 66 and as 70 in the same file.

## WORDS

**Leaving something for later: seven ways**
| Where | Text |
|---|---|
| `place_notifications.ts` 53, 76 | "Not yet"; the button inside it: "Leave it for later" |
| `desk.py happened` | "You said not yet to {thing}." |
| `phone_app.py inbox`, `answer` | "Not now" (choice when an agent stopped), "The answer is Go on, or Not now." |
| `video.ts later()` | "Not now", which parks the whole video |
| `lead.py` 361; PROMPT | "Put aside; nothing of it moved. He can still answer it."; "approve, answer or put aside" |
| `lead.py block`, `item` | "put aside", "(he put it aside)" |
| `chat.ts waitsFor` | "Not now" / "Don't" (the plan's limit) |

"Not yet" on an approval touches one thing; "Not now" on a stopped agent rests the video. The words do not tell the difference.

**A video that rests**
| Where | Text |
|---|---|
| `list.ts SAYS`; `video.ts` 52, 53 | "parked"; "Parked", button "▶ Take it up again" |
| `desk.py happened` | "You put {t} aside.", button "Go on" |
| `lead.py news` 169 | "{t} rests. {why}" |
| `flow_app.py chat_tool` | "The video rests. Everything made is kept." and "Not now: {why}." |
| phone (`STATES`) | "Stopped" |

**A finished video**
| Where | Text |
|---|---|
| `list.ts SAYS`; `video.ts` 53 | "finished"; "Finished" |
| `desk.py`; `lead.py news` | "{t} is ready." |
| `lead.py block`; `do_overview` | "ready"; the raw "finished" |
| phone `app.js` 22; inbox | "Ready"; "The video is ready" |
| `app.py _make` | "The video is ready: {file}" (here it means the FILE) |
| `desk.py` | "The file of {t} is ready: {file}" |
| `graph.ts`; `video.ts` 53 | "ready" for a thing; "Ready to run" for a video not begun |

**At work, and broken**
| Where | Text |
|---|---|
| `list.ts` / `lead.py block` / `video.ts` | "working" / "being made" / "Running", "Working: ..." |
| `lead.py now` | "1 video at work", "Nothing is at work", "Thinks" |
| `list.ts` / `graph.ts` (agent) / phone / `desk.py` | "stopped by a problem" / "broke" / "Stopped" / "{agent} stopped: ..." |
| `app.py crew_run`, `skill_ran` | "did not get through", "was stopped" |

**Going on:** "Go on", "Try again", "Go on past the ceiling" (`desk.py`); "▶ Run", "▶ Take it up again" (`video.ts`); "It is started ... Nothing is made yet." (`lead.py do_run_video`).

**Project, skill, workflow for one thing.** Screens say "project", but:
- `flow_app.py`: "this video was not made with a skill", "there is no agent '{aid}' in this skill", "a test needs a finished video of this skill", "there is no such resource in this workflow".
- `flow_app.py` WHOLE and AGENT, `skill_chat.py` WORKFLOW and AGENT: "the skill", "the workflow". The agents talk to him in these words.
- `flow.py refresh`: "The skill has grown since this video was finished". `list.ts` 193: button "Open the skill".
- `app.py`: "there is no project here: {path}" and "the project is still being opened" mean a VIDEO.
- `lead.py`: always "project". Good.

**Who he is:** "you" (`desk.py`, inbox); "the owner" in refusals that can reach a page: `flow_app.py` "more than one thing waits: the owner clicks the one he means", "the owner names his skills himself"; "he" only inside the assistant's tools.

**Refusals:** most of `app.py` and `flow_app.py` begin small and without a full stop ("open a video first", "it is still answering"); `desk.py` and `phone_app.py` write whole sentences. `app.py` has both "Open a video first." and "open a video first". Some are for programs, yet a page would show them: "do is new, up or delete", "to is fixed or examples", "what is video or project".

**Claude or the assistant:** "Claude", "Claude Code", "Claude Code stopped. {raw error}" in the video's chat; "Lead" or his name for it elsewhere; "the crew" and "the crew's flow" stay in `app.py` and `chat.in_words`.

## JOINS

**Events of `GET /events`** (`type`, then keys)
- `state` {version, problem, sound, left, changed[], who, project: "projects/x"|null, undo, redo, format: null, skill: null}
- `settings` {settings: {all of `Settings.RULES`, out, credits_per_dollar, voice_key {path, there, default}, phone_door {...}}}
- `chat` {entry}, `chat_all` {log, busy, behind, others, live, resume, model, effort, mode, context, shorten}, `busy` {busy}, `live` {text}, `behind` {others, behind}, `resume` {at}, `choice` {model, effort, mode, context, shorten}
- `folder` {work, recent[], elsewhere[]}, `claude` {models[], usual, limits[], at, plan}, `making` {busy, text, share, file, project, format?}
- `crew` {run} and `skill` {name}: sent; `app.ts` listens to neither
- `flow` {video: "projects/x", run: FlowRun.view()}: NO `status()` in it (finding 3)
- `flow_skill` {name, was?}, `flow_chat` {name, agent, who, text, branch}
- `lead` {name, state: idle|working, now, lines[], busy}, `lead_open` {video: "projects/x"}, `desk` {what: notifications|trash|projects}

**A video's id:** "projects/x" in `/videos`, `/flow/...`, events, `/bin`, `making.project`; "x" in `/desk/...`, the phone and the assistant's lines. A run's `materials` hold full paths.

**A video's state:** `/flow/skills` and `/desk/*`: new|working|waits|stopped|failed|finished|parked. View and event `flow`: `run.state` = new|running|stopped|finished|parked. Phone: new|working|waiting|stopped|done.

**A line of the assistant:** {who: you|lead, text, at: ISO with thousandths, card?, video?: "x", file?: name, choices?[]}; the last 80; choices only on the newest.

**An inbox item** (`Phone.inbox` -> desk, phone, assistant): {id, video, agent, kind: approve|question|give|permission|credits|told, title, text, at, open, cost?, body?, choices?, guess?, waits?, needs?, resource?, answer?, aside?}; the desk adds needs_kind, file. The assistant and the desk cut the TITLES apart (" waits for your approval", " is needed", "The video is ready", "The work cannot go on"): whoever changes such a title breaks `Lead.news`, `Lead.do_settle` and `place_notifications.ts made()`.

**POST /lead** {do: say, text, files[full paths chosen in the window], video?} | {do: stop} | {do: pick} -> {files[]}. The page (`lead.ts`) never sends `video`, although `Lead.say` and its instructions count on "the video he was looking at": on the PC that help is asleep (READ).

**The diary's lines the desk needs:** `flow` {video, do, on}, `flow job` {video, step, model, worth}, `flow video`, `video` {opened}, `app starts` {address, copy}, `export` {video}, `export done` {ok, file, why}: without the video, matched by order, `trash` {do, thing, title, project, copy}. Each also has `t` (seconds). Lines `do: "teach"` are written by the phone door and shown by nobody.

**POST /tool** {name, args, who}: who = "" | "Lead" | "Flow [video, agent]" | "FlowSkill [skill, branch, agent]" | "Skill [skill, branch, agent]" | "Crew <run>:<job>" -> {content[], isError?}. Every text in it passes `nomoney` (finding 1).

**What the area takes from the engine:** `FlowRun`: r, R, S, Q, A, d, N, maker_of, wrong, lock, view(), status(), at_work(), usually(), content_file(), load_content(), rest(). `Phone`: act(), item(), inbox(), run(), agent(), missing(), sorted(), ups, copies.now, link.d.
