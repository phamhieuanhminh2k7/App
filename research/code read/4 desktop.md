# 4 Desktop pages (`preview/`)

Read on 24 December 2026, from a copy made at 00:38 (at the end the pages and the six server files I followed were still the same as that copy).
Read whole: every `.ts`, `index.html`, `engine/app.py`, `flow_app.py`, `desk.py`, `lead.py`. Read in part: `phone_app.py` (view, inbox, answers), `flow.py` (view, states, his hands),
`library.py`, `chat.py`. The three css files: a script looked for names that no page uses; I did not read every rule.
Nothing was started. Line numbers are of that day; many lines are very long, so the function name is the surer guide.
Sureness: READ = followed in code. PROBE = a small copy of the logic run with made-up values in Windows' temp folder. GUESS.

## FINDINGS, worst first

### High

**1. On a new PC no video can be opened or made, and the message points to a page that is gone.**
`app.py` `App.open` (82), `App.new` (169); `place_start.ts`.
- Wrong: `self.work` starts empty and nothing sets it but the folder choosers. The refusal says "Choose the folder Claude works in first: the start page asks for it." The start page asks for no folder; it is in Settings, General, "Claude works in".
- He sees: New project works, New video is refused with a wrong direction. The phone's and the assistant's "new video" go through the same `App.new`.
- READ. Smallest fix: use a default folder when `work` is empty (`Info` already falls back to `APP`), or at least name Settings in the sentence.

**2. After one lost connection, edits of a project are no longer sent, without a word.**
`skill.ts` `ops()` (34); `app.ts` `post()` (29).
- Wrong: `post()` throws when the server does not answer. `ops()` hangs every edit on one chain of promises; once one link throws, no later one runs, and `waits` never goes back to 0, so `news()` stops too.
- He sees: he goes on typing instructions and moving boxes, the drawing follows, nothing is saved. It lasts until the window is loaded again (another project does not help: the chain is one for all).
- PROBE: first post fails, two more edits: 1 of 3 posts sent, `waits` stuck at 3.
- Smallest fix: `post()` catches and returns null (and says "The app does not answer"). That one change also repairs 3 and most of 12.

**3. Text and files are lost when the app does not answer.** Same cause as 2.
- `chat.ts` `send` (234): the box is emptied first; `restore` runs only when `post` returns null, not when it throws. The message is gone (Ctrl+Z may bring it back). The comment there says "nothing written is ever lost".
- `lead.ts` `send` (15): `sending` stays true, so the assistant takes no message any more until reload; the files chosen are lost, the text stays. PROBE: the second try is ignored.
- `skill.ts` `send` (220): the text of the agent's chat is emptied and not put back.
- `place_notifications.ts` `send` (89): `sending` stays set, all answer buttons stay grey until the place is opened again.
- READ. Fix: as in 2.

**4. A note loses the picture that belongs to it.**
`video.ts` `noted()` (77), called by `app.ts` `talk()` (132).
- Wrong: when something of the workflow is chosen, the message becomes a note and only its text goes to `flow/video/note`. A pasted or added file, the picture of a box he drew on the preview, and the exact description of the place (`about`) are dropped. Only the label stays ("part of the picture", "photo.png (3f2a...)") and the second.
- He sees: he draws a box, writes "this is too big"; the chip looks sent; the agent reads "part of the picture this is too big".
- READ (the route takes on, text, at, reach, when, reason; nothing else). Smallest fix: put `about` into the note's text; refuse files with a sentence until notes can carry them.

**5. Giving the last missing material starts the run and spends credits, but only on this page.**
`video.ts` `give()` (100): when the video is new and nothing else is missing it sends `run`.
- The engine says the opposite in `flow.py` `give()`: "the first thing given does not start the run: Run does". The same act in Notifications, on the phone and by the assistant does not start it (the assistant even says "it has not been started: he starts it when he wants").
- Worse: the check comes after an `await` and uses the video that is open THEN. If he moved to another new video that lacks nothing, that one is started (rare).
- READ. Fix: one rule for all four places; ask the owner which. If it stays, do it in the engine, for the named video.

**6. After the app is started again, an old window looks alive and is not.**
`app.ts` `take()` (51), `state()` (50), `connect()` (125); `app.py` `App.__init__` (new key at each start), `events()`.
- The window tries again by itself. If it gets in (the new window shares its cookie), the server has no video open: `take()` returns before it writes the status line, so "The app does not answer" stays there on every page although it answers. The video page keeps the old video with "Opening the video..." over the picture; chat, undo and export are refused with "Open a video first."
- If it asks before the new cookie is there it gets 403 and never tries again (which of the two happens is a matter of a second or so: GUESS).
- The page never asks again for the list, the open skill or the run after a break, so what changed meanwhile is missing until the next event.
- READ for the rest. Fix: clear the status line at the first message after an error; when `project` differs from the page's address run `route()` again; load the list again.

### Medium

**7. A video has different states on the page and on the server.**
`list.ts` `run()` (32) against `flow.py` `status()` (205) and `flow_app.py` `state_of()` (77). PROBE:

| The run | Page, after a live event | Server, after loading the list |
|---|---|---|
| he pressed Stop while an approval is open | waits for you | stopped |
| one agent broke, nothing works | waits for you | stopped by a problem |
| one agent broke, another works | waits for you | working |

`state_of` (runs not read since the start) knows neither the ceiling nor an open question: it says "stopped" for both.
He sees: the word and colour of a video change when nothing happened. So "stopped by a problem" is hardly ever seen while he watches.
Fix: send `status()` with every `flow` event (`run.word` is taken, so e.g. `status`), delete the page's own rule, let `state_of` use the same function.

**8. "How much waits" is counted in four ways.**

| Where | Counts | Leaves out |
|---|---|---|
| bar number, `desk.py` `waiting()` | approvals, missing things (also of a video not begun), open questions, guesses that can still be changed, broken agents, ceiling, "above the expected credits" | what he put aside |
| the video's "Waits for you: n", badge of a tile, `graph.ts` `waiting()` | approvals, asked things, open questions, broken agents, ceiling | guesses, warnings, missing things of a new video; put-aside ones ARE counted |
| the assistant's line, `lead.py` `now()` | as the bar | also missing things of a new video |
| "n waits for you" of a project in rows, `list.ts` `project()` (63) | videos, not things | |

He sees 3 in the bar, 1 on the video, 2 in the assistant. READ. Fix: the server gives the number per video (it has it in `items()`), pages only show it.

**9. An answer that comes late lands in what he opened meanwhile.** READ.
- `skill.ts` `files()` (193): the file window can stand open for minutes; if he opened another project, `take()` draws the first one there, and edits then go to the first.
- `skill.ts` `news()` (43): the same with a short window (no check of the name after the `await`).
- `video.ts` `bring()` (97): puts video A's materials into video B's list; giving one is then refused ("this is not in the video's materials").
- `video.ts` `dropped()` (93): a long recording is copied into A's folder, then `act("add")` uses the name of the video open at that moment: B gets a file that lies in A.
- `lead.ts` `open()` (32): an older answer of GET `/lead` can cover a newer event (small).
Fix: remember the name before the `await`, compare after it; let `act()` take the video as an argument.

**10. A picture pasted or dropped anywhere goes into the hidden chat of a video.**
`chat.ts` `start()` (246 to 249): `paste` and `drop` listen on the whole window; the server keeps the last video open after he leaves its page.
He sees: he pastes a screenshot into the assistant's box; "Adding the file" happens on a hidden page, nothing appears, and the file is copied into that video's folder. With no video open: "Open a video first, then give Claude the file."
READ up to the hidden box; whether the chip ends up in it: GUESS. Fix: only when `data-page` is `video` and the target is not the assistant; later, files for the assistant.

**11. Text typed in Details is lost by one click.**
`video.ts` `details()` (114), `ofRes()` (134): the big box for a text he gives (a script) is kept only while the cursor is in it. A click on another box, or a live event after he clicked elsewhere, draws the panel again and empties it. READ. Fix: keep drafts by resource id, as Notifications does.

**12. Text and buttons that stay stuck after an error.** `place_activity.ts` `act()` (33): button stays grey. `settings.ts` `change()` (31): the switch stays where he put it though nothing was saved. `player.ts` `listen()` (533): one failed sound is never asked for again. `app.ts` `take()` (56): `version` is set before the picture is loaded, so a failed load is not tried again. READ.

**13. "In the trash" is never shown in Usage.** `place_usage.ts`: `lines()` writes `tag` (40), `row()` reads `utag` (51). A trashed video looks like any other, only without "Open". READ.
Why nobody saw it: the types are only stripped, never checked (no `tsc` in the tools), and there is no `tools/test_place_usage.mjs`. Fix: one word; and one type check in `check_all.py` would find this whole class.

**14. The PC's assistant does not know which video he looks at.** `lead.ts` `send()` posts `{do, text, files}`; `lead.py` `post()` takes `video` and tells the agent "He writes this while he looks at the video ...". The phone sends it, the PC never does. Beside an open video "make it shorter" ends in "Which video?". READ. Fix: add `video: video.shown()` when the page is `video`.

**15. Windows messages only come for the video opened last.** `app.ts` `connect()` (127): "Waits for you" needs `o.video === video.shown()`. With "Windows messages" on, another video that waits, breaks or is finished says nothing; a finished run says nothing at all. READ.

**16. The list is loaded far too often, and each time every folder is walked.** `app.ts` (127) loads the list at every `flow_skill`; every pause while typing in the builder makes one. `list.load()` asks `/videos`, and `library.projects()` adds up the size of all files of all videos (`size(d)`), which no page uses. In OneDrive with real footage this grows with every video. READ; not timed. Fix: leave `size` out; the page only needs the videos that have no project.

**17. The number in the bar can stand still while a run is busy.** `bar.ts` `waiting()` (18) starts its 0.7 s anew at every event; a run may tell three times a second. `place_notifications.ts` `news()` does it right. READ (how often a run really tells so fast: GUESS).

**18. Who gets a message is not always who stands there.** `video.ts` `target()` (65), `on()`, `noted()`: with an agent chosen that gives nothing, the head says its name and the box "Write to <agent>", but the message goes to Claude's chat of the video. With a variable resource chosen the head says that resource's name. READ.

**19. Delete in the builder asks nothing and cannot be undone.** `skill.ts` `remove()` (71), also the Delete key (239). An agent with its instructions, rules and examples is gone. Every smaller thing (a branch, a video, a project) asks or goes to the trash. The history keeps only a sentence. READ. Fix: a question, or "Undo" in the note.

**20. A project changed outside the app is a dead end on the page.** `skill.ts` `take()` (32): "Changed outside the app: it does not run", no button; only `python tools/trust_skill.py` helps. READ.

### Low

- **21.** Usage marks "Over" above twice the expected (`place_usage.ts` 52, fixed number); the project has its own "Warning above" (`numbers.warn`). Two truths as soon as he changes it. READ.
- **22.** `player.ts`: `pictures` is never emptied, `forget()` clears only the footage frames. Memory grows with every video opened in one sitting. READ.
- **23.** `player.ts` `tick()` / `ask()`: a missing frame is asked for again at once, up to 60 times a second, as long as it is missing (server gone, footage moved). READ.
- **24.** Each `flow` event carries the whole run (up to 300 lines of talk) to every window, for every video. READ.
- **25.** The PC's Run only wakes the run; Run on the phone also lets every broken agent try again (`phone_app.act`, "run"). Same word, two effects. READ.
- **26.** A pairing code stays on the settings page after its time is over, until something draws the page again (`settings.ts` `phone()`). READ.
- **27.** Profile says "Not signed in" when the app does not answer (`place_profile.ts` 17); the other places say "The app does not answer". READ.
- **28.** A renamed project: an open video of it keeps the old name in "Open the skill" (`video.changed` compares with the new name; the event's `was` is not used). READ.
- Checked and fine: places get a fresh box each time; the timer and key listener of Notifications end themselves; Graph, player and strip start once. I found no listeners that pile up. Chat, skill and video texts are set as text. `innerHTML` is written in two places (`list.ts` 161, `place_notifications.ts` 71), with fixed text or numbers only.

## Dead or doubled

| What | Where |
|---|---|
| `notes()`, `Note`, `NOT_FOR_CREW`, `midOf()`: notes for the old crew, called by nobody | `composer.ts` 108 to 127 |
| Ctrl+Enter "to the crew": does the same as Enter | `composer.ts` 205, `chat.ts` 238 |
| `leave: () => {}`, `perDollarNow`, `chat.put` / `composer.put`, `chat.changed` (no caller found) | `composer.ts`, `credits.ts`, `chat.ts` |
| `#toward` (a line for screen readers): never written | `index.html` 78 |
| `#sendto`, `.to-crew` | `style.css`. The other names my script did not find are built in code (`now-...`, `s-...`, `r-...`, `dot-...`, `k-...`) |
| `kind: "crew"` and `"work"` lines, the "Crew" tag in History: only old records | `chat.ts` 102, `history.ts` 15 |
| `format`, `skill` in the `state` event; `given` in materials; `working`, `size`, `length`, `made`, `width` in `/videos` | sent, never read |
| Import, twice, almost word for word | `list.ts` `bring()`, `place_start.ts` `bring()` |
| `kv`, `button`, `tag`, `when`, `size`, `many`, "today / yesterday" in five files or more | each its own copy |
| CSS in four homes: three files, and strings inside `list.ts`, `place_*.ts` | |

**Server routes no page asks for:** GET `/skills`, `/skill`, `/skill/agent`, `/project/workflow`, `/desk/search`, `/desk/recent`; POST `/skill/branch`, `/skill/agent`, `/skill/run`, `/skill/stop`, `/skill/answer`, `/skill/pick`, `/skill/chat`, `/skill` with new, rename, delete, `/new`, `/copy`, `/bin`, `/drop`, `/crew`. (`/real/<n>` only from `preview.check()`; `/leave` only from the program itself.)
Without POST `/skill/chat` `panel_key` stays empty, so the whole branch `talk` in `App.post`, `video_tell`, `skill_chat`, `panel` is asleep.
**The older engine is still needed by:** POST `/skill` with `voice_key` and `voice_key_default` (Settings), the tools `crew` and `workflow` of the chat beside a video, `SkillChat` as the parent of `FlowChat`.
The page's own search (`place_search.ts`) finds only projects and videos and does not fold accents; `/desk/search` finds agents and notifications too and folds them. Two searches, the better one unused.

## WORDS

**Put aside, stop, go on.** Three things share two words:

| Text | Where | What it does |
|---|---|---|
| "Not now" | `video.ts` 160 (`later()`) | parks the WHOLE video |
| "Not now" | `chat.ts` 126 | Claude does not go on after the limit |
| "Not now" | choice of a stopped agent, `phone_app.py` `inbox()` | parks the whole video |
| "Not yet" | `place_notifications.ts` 29, 53, 76 | puts one thing aside, the others work on |
| "Leave it for later" | `place_notifications.ts` 78 | the same as "Not yet" |
| "parked" | `list.ts` 11 | state |
| "Parked", "Parked: ..." | `video.ts` 53 | state |
| "You put ... aside." | `desk.py` 214, 254 | the same state |
| "... rests.", "put aside" | `lead.py` 169, 208 | the same state |
| "The video rests." | `flow_app.py` 300 | the same state |
| "Take it up again" | `video.ts` 52 | go on with a parked video |
| "Go on" | `desk.py` 213, 214 | the same |
| "Run" | `video.ts` 52 | the same for a stopped one |
| "Try again" / "Go on" | `desk.py` `WHY` | the same act for a broken agent; "Go on" in `video.ts` 123, 179 |

**States of a video**

| State | List, tiles (`list.ts` 11) | Video page (`video.ts` 53) | Activity (`desk.py`) | Assistant (`lead.py` 208) | Phone (`phone/h/app.js`, `WORD`) |
|---|---|---|---|---|---|
| new | not started | Ready to run / Needs ... | was made | not started | New ("Not started" in a line) |
| working | working | Working: ... / Running | started, went on | being made | Working |
| waits | waits for you | Waits for you: n | waits for your approval | waits for him | Waits for you |
| failed | stopped by a problem | Waits for you: n | ... stopped | stopped by a problem | Failed |
| finished | finished | Finished | is ready | ready | Ready |

"Ready" also means: a resource is approved or made (`graph.ts` 58), a video may start ("Ready to run").

**States of an agent** (`graph.ts` 50): waiting, working, waits for your approval, done, to adjust, broke, asks you, at the ceiling, waits for an answer, left out. "broke" is "Failed" on the phone and "stopped" in Activity and Notifications. "waiting" (its turn has not come) stands beside "waits for ..." (something is asked).

**Project, skill, workflow.** The app decided on "project". Still "skill" on screen: "Open the skill" (`list.ts` 67, 72, 193; `video.ts` 123). "Open the project" for the same page: `desk.py` `WHY`. In refusals the pages show as they are: `flow.py` 246 "this skill has no agents yet"; `flow_app.py` 63 "this video was not made with a skill", 148, 170, 172, 247; `flow_skill.py` 232, 271, 272, 283, 319, 329 ("there is a skill '...' already" when he makes a project). "Whole workflow" / "the whole workflow" (`skill.ts` 214). `app.py` 81 "there is no project here" means a video.

**Approve and change.** "Approve" everywhere. Asking for a change: "Give feedback" (`video.ts` 132, 177), "Your note on ..." (65), "Not yet" then "Send" (Notifications), "Note" (the button under the preview, which only sets a moment). Answer: "Answer" (`video.ts` 162), "Send" (Notifications, chat card). Own words: "In your own words", "Another answer", "Answer", "Something else...", "Write it".

**How far a note goes.** Video page: "This video", "Videos like this", "Where it fits", "Always". Builder: "Always", "Only when", "Where it fits". Phone: "This video", "This kind", "Always".

**Credits.** "1,300 credits" (`credits.ts`), "1,300 cr" (`graph.ts` 222), "exp. 1,300" (222), "expected ..." and "expected: unknown" (`video.ts` 54), "not known" and "Exp. per video" (`place_usage.ts` 53, 59), "free", "under 1". History gives % of the plan, partly worked out as twice the dollars (`history.ts` 18), and credits only for old crew lines.

**The app does not answer.** "The app does not answer" (`app.ts` 128, `video.ts` 26, three places), with a full stop in `place_start.ts` 30, 36, 51 and `place_profile.ts` 25, "Not signed in" (`place_profile.ts` 17), "The trash cannot be read." (`list.ts` 127), "History cannot be read" (`app.ts` 84), "This project cannot be read" (`skill.ts` 24).

**Nothing there.** "None", "none", "Nothing yet", "Nothing waits", "No project yet.", "No video yet.", "No agents", "No proposals", "No stops", "Nothing chosen", "Empty", "The trash is empty."

**The chat beside a video:** "Chat", "Video" (who), "Write to Claude", "Write to the video". **The assistant:** "Lead" by default, "Assistant" in Settings and Profile, "the assistant" in texts. **Its work:** "Thinks", "n videos at work", "Nothing is at work" (`lead.py` `now()`).
**Remove:** "Delete", "Delete for good", "Move to the trash", "Remove", "Throw it away". **Trust:** "Trust...", "Not trusted yet" (`list.ts` 192), "Not trusted yet: it does not run" (`skill.ts` 32).

## JOINS

Every request goes to the page's own address with the cookie `key<port>`. An error is status 400 or 500 with plain text, which `post()` shows as it is; null means refused. A server that is gone makes `post()` throw (finding 2).

**GET, and what the page reads of it**

| Route | Read |
|---|---|
| `/videos` | `[{name, title, example}]` |
| `/flow/skills` | `{skills: [{name, branches, videos: [{name, title, state, branch}], proposals, problem?, outside?}]}` |
| `/flow/skill?name&branch` | `{skill}`: name, branch, numbers {asks, warn, stop, video}, resources [{id, name, type, kind, gate, about, x, y, asked_by, off_after, off {since, at}, quiet}], agents [{id, name, kind, model, reads, waits, fixed [{name, count}], always, steps [{works, gives, after, reads}], crew {rule, size, jobs}, tool, breaks, finds, instructions, examples [name], checks, rules [{text, date, video, reach, when, reason}], questions [{name, about, off_after, off, quiet}], x, y, off_after, off, quiet}], back [{from, to}], trusted, outside |
| `/flow/project?name` | `{project: {name, proposals, history [{at, did}], learner {state: rests/works, credits}}}` |
| `/flow/skill/chat?name&branch&agent` | `{lines: [{who, text}]}`; agent "" = whole, `_learner` = learner |
| `/flow/tools` | `{tools: [{id}]}` |
| `/flow/video?name=projects/<id>` | `{video {name, title, skill, branch}, skill, run, materials {variable [{id, name, length}], fixed [{name, agent, count}]}}`. 400 = made without a project |
| `/flow/video/resource?name&id&v` | `{text}` |
| run | state (new, running, stopped, finished, parked), wrong?, credits, expected {credits, seconds, unknown}, parked {why}, word, off [key], hold {why, step, credits, limit, done, missing}, requests, questions, resources {id: {state, v, notes}}, steps {"agent.n": {state, mode, waits, expected, over, now, progress, credits, seconds, error}}, notes, back: the id of one agent, or null (in `skill` the same word is a list of {from, to}), says [{id, who, text, ask, done}] |
| `/desk/notifications` | `{waits, items, videos {id: {title, project, name, state}}, agents {"video/agent": name}}`; item: id, video, agent, kind, title, text, at, open, cost, body, choices, guess, answer, aside, file |
| `/desk/activity?video&kind=stops&before` | `{items, more, problems}`; item: id, at, video, title, project, agent, agent_name, kind, text, detail, what_to_do {do, label, post, body, open {place, id}} |
| `/desk/usage?month` | `{month, credits, months, projects, videos [{video, title, project, credits, all_time, expected, trashed}], agents, missing}`. The page looks for the words "is not known: made" in `missing` (`place_usage.ts` 62): a change of that sentence in `desk.py` breaks it quietly |
| `/desk/trash` | `{items: [{id, what, name, project, at, from, size, videos}]}` |
| `/desk/profile` | name, signed, email, plan and credits {value, state}, pc, version, phone {on, paired, phones [{name}]} |
| `/lead` and event `lead` | name, state, now, busy, lines [{who, text, at, video, file, choices}] |
| `/steps`, `/chats`, `/days`, `/day/<d>`, `/recordings`, `/cover?name&v`, `/plan`, `/frame/<v>/<res>/<n>`, `/picture/<f>`, `/sound/<v>`, `/mark/<f>` | as `app.py` gives them |

**POST**

| Route | Body |
|---|---|
| `flow/video/<do>` | always `video`; run, stop, leave, pick {}; go_on {agent?}; again {agent}; approve {resource}; give {resource, material: id, [ids], {text} or null}; note {on, at, text, reach: video/when/fits/always, when?, reason?}; answer {id, choice: number or null, text}; park {text}; word {text}; add {files: [upload id]} |
| `flow/video/new` | {skill, branch, title} gives {video} |
| `flow/skill` | {name, branch, ops}; ops: rename, move, numbers, agent.add, agent.set, agent.delete, resource.add, resource.set, resource.delete, rule.set, rule.delete. Gives {ok, skill} or {ok: false, why} |
| `flow/skill/new`, `/pick`, `/test`, `/chat` | {name}; {name, branch, id, to: fixed/examples}; {name, branch, agent, video}; {name, branch, agent or null, text} |
| `flow/branch`, `flow/proposal` | {name, do: new/up/delete, branch, from?}; {name, id, do: yes/no/try/back} |
| `desk/notifications` | {id, do: approve/answer/not_yet, choice?, text?} (choice is the TEXT here, a NUMBER in `flow/video/answer`) |
| `desk/trash`, `desk/export`, `desk/import_look`, `desk/import`, `desk/trust_look`, `desk/trust`, `desk/report` | {do, what, id}; {project, pick}; {pick}; {file, as?}; {project}; {project, sign}; {text} |
| `lead` | {do: say, text, files: [full path]}, {do: stop}, {do: pick}. No `video` (finding 14) |
| `phone` | {do: on/off/code/remove/page/lead/relay/renew, id, page, name, relay} gives {phone} |
| `settings` | one key at a time: theme, accent, text, guard, resume, small, awake, tell, phone, phone_days, lead_model, agent_model, user_name |
| `skill` | {do: voice_key or voice_key_default} gives {key} |
| the chat and the editor | open, rename {name, title}, edit {calls}, say {text, context, mentions, files}, answer {ask, yes, always?, answers?}, stop, stop_helper {id?}, fresh, chat_back {id}, choose {model, effort, mode}, go_on {yes}, shorten {yes}, usage, attach, folder {path}, pick, pick_out, picture {at}, version {n, sign}, export {name, folder, phone}, reveal {out, made or project_file}, logs |
| `/upload` | the bytes, header `X-Name`; gives {id, name, kind, size, path, thumb} |

**Events heard:** state, chat, chat_all, folder, choice, claude, live, busy, behind, resume, making, flow {video, run}, flow_skill {name}, flow_chat {name, branch, agent, who, text}, lead, lead_open {video}, settings, desk. **Sent and not heard:** `crew`, `skill`.
At the start of a connection come state, settings, chat_all, folder, claude, crew, making. No list, no run: the page has to ask for them itself after a break, and does not.

**`localStorage`:** look, bar, beside, wide, loud, guide, recent, mentioned, shown, projects_view, noaccount. **`sessionStorage`:** open, branches. **Addresses:** #home, #home/<project>, #home//trash, #skill/<name>, #video/<projects/id>, #settings/<part>, #history, #lead, #notifications, #activity, #usage, #profile, #start.

## Claims in `CLAUDE.md`
- "a video page = materials, preview, chat, ..." and the table of `preview\` do not name the left bar and its places, `lead.ts`, `bar.ts`, `place_*.ts`, `history.ts`, `menu.ts`, `composer.ts`, `marks.ts`, `credits.ts`.
- I found no check for Usage by its file name, and I did not read the other page checks, so I cannot say what they prove.
