# 3. The phone: door, link, relay, page (read 2026-12-24)

Read whole: `engine/phone_app.py`, `phone_link.py`, `phone_picture.py`, `relay/*`, `phone/api.js`, `phone/h/*` (not the pictures), `phone/BACKEND.md`, the four SPEC
files, `phone/android` (own files; not the Gradle wrapper), `tools/phone_single.py`, `tools/phone_copy.py`. Followed out of the area into `flow.py`, `flow_app.py`,
`flow_work.py`, `lead.py`, `desk.py`, `skills_ui.py`, `preview/video.ts`, `place_notifications.ts`, `settings.ts` (parts only). `phone/h/app.css` and designs a to g were not read,
only searched. No app, server or check was started.
Sure: READ = followed in the code, PROBE = ran a harmless piece, GUESS. Not repeated here: 4.1 to 4.6 of `BACKEND HANDOVER.md`.

## Findings, worst first

1. **"Choose the file" can fill the wrong thing.** HIGH. READ, PROBE (`flow.fits`).
   `phone/h/app.js`, `sendTo` (297): with a card it takes the video's FIRST missing thing (`filter(card || ...)[0]`), not the one the card asks for (`i.needs`).
   He sees: "The voice is missing", chooses voice.mp3, and it becomes "The script" if that is missing too and stands first. A text takes any file (`fits("text", "a.mp3")` is true).
   The other way round he reads "The recording needs a video or a picture". Needs a project with two missing things: `Among Us Short` has one before the start, so it hides there.
   No check sees it: `test_phone_page.mjs` has a video with two missing things, but sends the file while it makes the video (there the kind of file is looked at), never by the card. `test_phone.py` names `need` by hand.
   Fix: `n = card ? by(v.needs, item(card).needs) : ...`, and one page check that presses "Choose the file" with two missing things.

2. **A file that has arrived whole can stay unused, and the phone says it is sent.** HIGH at home (not through the relay, which passes whole pieces only). PROBE.
   `phone_app.Upload.take` / `whole`: `whole()` does nothing while another connection is `busy`. When the first line hangs (Wi-Fi change) and a second one brings the last bytes within the
   60 seconds, `whole()` returns; when the hung line ends, nobody calls it again. Probe with made-up bytes: the answer was `{have: 10}` of 10, then busy 0, no material, not done.
   He sees: the bar full, the thing still "missing". It repairs itself only if the same file is sent again; after 7 days `watch()` deletes it.
   Fix: in `take`'s `finally`, call `whole()` when `busy` falls to 0 and all is there; and `watch()` finishes full uploads.

3. **While a video waits for one yes, the phone cannot stop it and says nothing works.** HIGH (it spends). READ.
   `flow.FlowRun.status` says "waits" as soon as one thing waits, also while other agents work. `app.js` `videoParts` shows Stop only for `state === "working"`; `live()` (68), "Working now" /
   "Nothing is working" (221), the project strip and `lead.now` ("Nothing is at work" / "1 thing waits for you") use the same word. The PC's page shows Stop whenever the run is `running`.
   The phone's Profile counts by agents (`Phone.state`, `pc.working`): "On, 1 working" beside "Nothing is working".
   Fix: the door also gives `running: true` (run state) and `at_work`; Stop and the counts use those.

4. **The text he approves is not the text that was written, when it holds a dollar sum.** HIGH for scripts about money. PROBE.
   `skills_ui.nomoney_deep` runs over the whole of `Phone.state()`, `Phone.resource()` and `Desk.items()`. "I gave him $100 to stop." became "I gave him 100,000 credits to stop.", in the approval, in his
   materials and in his own notes. The rule "nothing says dollars" is meant for costs, not for content.
   A choice is changed too: "$20" becomes "20,000 credits", the page sends that back, `Phone.answer` does not find it in `choices` and passes it on as free text, so the agent gets another answer than it offered.
   Fix: leave out `body`, `choices`, `guess`, `answer`, `chats` and the text of a resource; clean only `cost` and the engine's own lines. Send the choice by its number.

5. **An upload gives up after one short break, and an unfinished one is never shown.** MEDIUM to high for big recordings. READ.
   `api.js` `upload` (106): a failed piece waits 3 s and asks once how much is there; if that fails too, the whole upload ends ("The PC cannot be reached."). A dark screen or a lift is enough. The bytes stay on
   the PC, but `state.uploads` is used nowhere in `app.js`: he does not learn that 2 of 3 GB lie there and that choosing the same file goes on. They hold their disk space for 7 days, also when the video is in the trash.
   The other way round: when the PC refuses each piece but still answers the question (disk full: 500), it asks for ever, every 3 s, without a word.
   Fix: try again with growing pauses while the answer is "no line"; stop at an answer 4xx/5xx and show it; a row "2.1 of 3 GB, choose it again to go on" from `state.uploads`.

6. **What goes wrong after a file arrived is lost.** MEDIUM. READ.
   (a) `Upload.take` answers `problem` ("needs a sound" ...), `api.js` reads only `have`: he is told nothing. (b) `Upload.whole` saves `done` BEFORE `fl.add()` and `give`: an error or a crash there leaves a file in
   `files/` that no list knows, and the next question (`GET upload/<id>`) says all is there, so the phone shows success. (c) A crash between `os.replace` and `save()` sends the file a second time.
   Fix: `done` last, `whole()` able to run twice; the page shows `problem`.

7. **A cut line makes things happen twice.** MEDIUM. READ.
   `relay.carry` answers 503 "The line to the PC was cut. Try again." also after the PC has carried it out; at home a lost answer looks the same. Approve and answers are safe (their id is used up). `new_video`, `note` and
   `say` are not: a second video, a second round of paid work. Fix: the page puts one random id into each of these three; the door remembers the last 200 and gives the same answer again.

8. **What he wrote to Lead while the PC sleeps is shown as sent, and Lead seems to answer.** MEDIUM. READ.
   `app.js` `say` (290): only "no answer at all" (code 0) puts the words back into the field. Through the relay a sleeping PC is a 503, so the talk shows his line and under it, as Lead's: "The PC is not connected now. It may be
   off or asleep." The words were never sent and are gone at the next loading. Fix: treat 503, 500 and 429 like 0.

9. **"Not yet" with words can go to another thing than the one that waits.** MEDIUM. READ; no real project has it now (in `Among Us Short` the gated thing is the first its agent gives).
   The page and `Desk.settle` send only the agent; `FlowRun.note` takes the FIRST thing this agent has made. If it makes a plan and then a script with a gate, a note on the script changes the plan. The script still waits, but the
   phone hides it (`told`) until the page is loaded again. Fix: the note carries the item's `resource`; `Phone.act("note")` uses it as `on`.

10. **After he gives something, it appears a second time and rings.** MEDIUM. READ.
    `Phone.inbox`: an open "give" has the id `(give, thing, request)`, the settled one `(give, line of the talk)`. So "All" holds both "The recording is needed: Given: clip.mp4" and "The recording was needed" without an answer.
    `app.js` `arrived` (201) does not look at `open`, so a banner says "The recording was needed" right after he sent it. Fix: one id for both; `arrived` only for open ones.

11. **The last missing thing starts the video on the PC, not on the phone.** MEDIUM. READ.
    `preview/video.ts` `give` runs the video when nothing is missing any more. The phone waits for Start (`test_phone_page.mjs` presses Start after the last thing was given). The phone's own made-up text says "The video starts when it arrives."
    Ask the owner which one he wants; then do it in one place (the engine).

12. **An agent that waits for him can be shown as "Working".** MEDIUM. READ. `app.js` `stateOf` (65): when nothing of this agent waits any more in the page's sense, "asked" becomes "working". That is so for a question he put aside
    (possible through Lead: `do: "not_now"`). Fix: keep "asked".

13. **News is never "seen" and grows without end.** MEDIUM over months. READ. `told` items ("The video is ready") stay `open: true` until somebody sends `answer`; the phone's page has no such touch, nor has the PC's Notifications. `Phone.sorted`
    cuts only closed ones (60), so every video ever finished since the first pairing stays in each `state`. Fix: opening "All" or the video marks them, or close them after a few days.

14. **The whole picture is built anew for each phone every 2 seconds.** MEDIUM with many videos. READ (how slow: GUESS). `Phone.state()` opens and keeps every video's run (`Flows.run`, never let go), makes a full `view()` of each, reads each waiting text from
    disk, and asks the disk about each preview. `phone_link.look` does it once more every 8 s, and `Phone.item()` for each answer. Each run's lock is held meanwhile, and `Flows.add` holds the same lock during ffprobe (up to 60 s). Above 15 s the page says
    "The PC cannot be reached." for ever. Fix: keep each video's part until its `flow.json` or `project.json` changes (`Lead.look` already works like that); answer "nothing new" to a known `v`.

15. **Another address at home means pairing again.** MEDIUM. READ (how often: GUESS). `Phone.address` is this PC's number on the network plus the first free port. When the router gives another number, or a second Windows account has the app open and the port moves on, the
    saved page is dead and its token belongs to the old address. The old phone stays in the list for 30 days. Fix: a fixed port kept in `phone.json`, and the PC's name (`pcname.local`) beside the number.

16. **With the PC off or asleep the phone app does not open.** MEDIUM. READ. `sw.js` keeps nothing, so from the home screen comes the browser's error page, or through the relay one line of plain text. `EMPTY`, `pc.state` "off" and "seen 3 min" help only a page that is open already;
    "asleep" (SPEC) is never said. Fix: the service worker keeps the page's own files (never data). It works only behind https, so only through the relay.

17. **A notification that failed is never tried again.** MEDIUM once push is on. READ. `Link.tell`: the relay answers 200 with `bad: ["not sent (Timeout)"]`; the link still writes it down as told. `relay.once` was made for a second try that never comes. The relay also
    takes only 20 phones (`to[:20]`) without saying so. Fix: `skip` only when nothing is in `bad`, or after three tries.

18. **The first choice for a note is always refused for an agent that has not worked yet.** LOW to medium. READ. The agent sheet stands on "This video"; `Phone.act("note")` then answers "X has made nothing in this video yet, so there is nothing to change" in a banner of 5 s. Fix: start on
    "This kind" and hide "This video" for such an agent; no note field for a tool.

19. **The same stop has two texts.** LOW to medium. READ. Lead makes one plain sentence of an error (`lead.human`); the item "X stopped", on phone and PC, shows the raw `error` of the step, a program's words too. Fix: `human()` in `Phone.inbox` and `Phone.agent`.

20. **The usual credits can be a part only.** LOW. READ. `flow_learn.expected` says `unknown` = steps without a number; `Phone.video` drops it. After an agent was added, "of 500 credits" is too low and the bar turns to "too much". Fix: send 0 when `unknown` is not 0, or "at least".

21. **Smaller.** All READ.
    - `app.js` `pickVideo` for a sent file offers five videos that are not done; the sixth cannot be reached, and with none the sheet is an empty title.
    - The PC lets him write "Another answer" to a question; the phone has only the choices. A thing asked for in the middle that is a file can be answered in words by the door, on neither page.
    - A file sent from the talk goes to the video only; Lead is not told (no `say`), though the talk shows "Sent ... for ...".
    - The badge counts missing things of videos that have not begun, `Lead.now` ("2 things wait for you") does not: 3 against 2.
    - `Posters.make` starts Python and ffmpeg without the "one heavy job" lock that `Copies.make` takes.
    - Tickets are renewed after about 8 minutes: every picture's address changes, so all pictures load again.
    - `Phone.act("approve")` checks the version, then the engine approves "the thing", not the version. Two actions within the same moment could approve a newer text. Hand the version to `FlowRun.approve`.
    - `Sign out` keeps the token: any e-mail typed afterwards is in again (accounts are a stand-in).

### Looked at and found right
- **Two phones answer the same thing:** the second gets "This is answered already." or "This is not asked any more.", its block comes back and shows the first answer. An old text cannot be approved by its old id.
- **The relay line drops:** dead lines are noticed (50 s), opened again with growing pauses; a request is sent a second time only before the PC took it. A film goes on by Range.
- **The PC slept:** signatures with another clock are repaired once by the page (`clock N`). An agent cut off is "stopped", and nothing starts by itself.
- **Credits:** one number (sum of the steps) in the door, in `flow.view` and in `Phone.bare`. The ceiling is the raised one when there is one. The assistant's own credits are in no video.
- **`single.html` is NOT stale:** built again in memory, it is the same letter for letter. PROBE.

## Papers, old and unused things
- **`phone/BACKEND.md`** fits the code, but: `cache/phone/link.json` is missing from "what is kept"; "Whether an approval closed on the PC was a yes or a note: its `answer` is empty" is now true only for the video's page, no longer for the PC's Notifications.
- **`phone/h/NOTES.md`**, last lines, is old: "nobody answers for the assistant yet; what it says ... stays on this phone". Only refusals stay there now. With an assistant, "Change something" could go to it as in the demo (`fix/`): the live page still asks "Which agent should change it?".
- **`phone/a` to `phone/g`** (about 20 MB with pictures): used only by Settings, Phone, "Design" (`Phone.pages`, any folder with an `index.html`). None loads `away.js`, so all are refused through a relay. No check opens them. Take them out of `pages()` first, then keep one picture sheet each.
- **SPEC files:** `SPEC.md` is still named as THE contract by `api.js`, but knows nothing of `lead`, `aside`, `not_yet`, `say`, `tickets`, `watch`. `SPEC3.md` is named by `design/DESKTOP ROUND.md`. `SPEC2.md` and `SPEC4.md` are named only by other SPECs.
- **Given by the door, used by no line of design H:** `uploads`, `materials`, `account.bills`, `account.per_dollar`, `pc.version`, `pc.disk_free_gb`, `projects[].branch`, `chats[].at`. `PhoneAPI.preview` and `poster` are not called by H either.
- **`phone/android`:** `www/` is an old copy (no `away.js`, `manifest.json`, `icon.png`; other `app.js`, `api.js`). It is not in git; `node build.mjs` makes it again. The app would always show made-up data (no `boot.js`, no field for an address).
- **Made-up data that promises more than the app does** (demo and `single.html`): a stop that "goes on by itself at 09:00", a guess "in 10 minutes", an answer that changes the video at once.

### Checks that prove less than they say
- `test_phone_page.mjs`: never "Choose the file" on a card (1), never a stop while something waits (3), no broken upload. It proves the page on one project of three agents.
- `test_phone.py` sends pieces one after another; two lines at once (2) are not tried.
- `CLAUDE.md` "an answer on one is an answer on both" holds for Notifications (one code). The video's page answers past the phone's log, so there the phone shows no answer.

## WORDS (file:line, exact text)

| Meant | Said |
|---|---|
| a video waits for him | `app.js:22` "Waits for you"; `:141,146` badge "1 waits" / "2 wait"; `:60` "<agent> asks you"; `list.ts:11` "waits for you"; `lead.py now()` "2 things wait for you"; `lead.py block()` "waits for him" |
| an agent waits for him | `app.js:23` "Asks you"; `phone_app.agent` "<thing> waits for your approval", "Waits for an answer"; an agent that merely waits: "Waiting" |
| put off | `app.js:97,103,117,171,181` "Not yet"; `:60` "You said not yet"; `:226` "Leave it for later"; `phone_app.inbox` (go_on) and `video.ts:160` "Not now"; `lead.py news` "rests."; `lead.py block` "put aside"; `list.ts:11` "parked"; `video.ts:53` "Parked"; `video.ts:52` "Take it up again" |
| finished | video: `app.js:22` "Ready", `phone_app.inbox` "The video is ready", `list.ts:11` "finished", `video.ts:53` "Finished"; agent: `app.js:23` "Done"; `:162` "3 of 9 done" |
| stopped by a fault | video: phone "Stopped" (`STATES` folds failed and parked into it), PC "stopped by a problem"; agent: `app.js:23` "Failed" and "Stopped"; item: "<agent> stopped"; `app.js:62` "<agent> failed" |
| set it going | `app.js:160` "Start" / "Go on"; PC `video.ts:52` "Run"; the action is `run` |
| the thing he gives | `phone_app.inbox` "<x> is missing" / "is needed" / "was needed"; buttons "Choose the file", "Write it", "Go without"; `:220` "Add files" |
| cost | "credits", "cr" (`app.js:165`); "Ceiling" (`:159`), "ceiling" (`:107`); `flow.dear` "your sum for a video"; "usually takes about" / "expected" (item title) / "of N credits" |
| the ceiling's choices | "Go on" / "Leave the rest"; the warning's: "Go on" / "Stop this video" |
| approve | phone and PC page "Approve the script?" / "Approve the new script?"; the notification `phone_link.words` always "Approve the script v2?" |
| reach of a note | phone "This video / This kind / Always"; `BACKEND.md` "videos like this"; the engine `video, when, fits, always`: "fits" also shows as "This kind" |
| project | phone "Projects", "No projects on the PC yet"; code and SPEC3 "skill", "folder"; `flow.py` says "skill" in texts he reads ("this skill has no agents yet", "The skill has grown since this video was finished") and "workflow" ("not in the workflow any more") |
| rules | `app.js:144` "3 rules learnt" |
| the app's name | page title and assistant "Lead"; `index.html` "Projects"; `manifest.json` "Videos" (the door puts "Video app"); Android "Lead" |
| no line | `api.js` "The PC cannot be reached." (+ " Trying again."); relay "The PC is not connected now. It may be off or asleep."; link "The app on the PC does not answer."; relay "The line to the PC was cut. Try again."; door "The phone door is closed." |
| not let in | door "This phone is not paired with the PC."; `take` the same; `may_see` "This address is too old. Open the video again."; link "This phone needs the key that the PC shows in its settings."; page prompt "The key your PC shows in Settings, Phone" |

Rest of the phone's screens. Sign in: "Sign in", "Email", "Continue". Pair: "Type the code your PC shows". Profile: "Profile", "credits left", "Used this month", "<plan> plan", "Renews <day>", "On, N working", "Off, seen N min", "5 hours", "Week",
"Notifications on this phone", "On" / "Off", "Pair another PC" (it removes this phone at once, without asking), "Sign out". Talk: "Message Lead", "Nothing has happened yet", "Settled", "Which video is it for?", "Working now", "Nothing is working". Notifications:
"Waiting", "All", "Nothing waits", "Earlier", "Read the script", "its guess", "Approve". Project: "New video", "Name", "Create", "No videos yet". Video: "No preview yet", "Agents", "Watch", "Stop", "Change something", "Which agent should change it?",
"What should change?", "Write to <agent>", "Write it here", "Write a note", "Why (optional)", "Send". Agent: "Crew", "Tool".
Small letters: `low()` turns only the first letter, so a thing called "TikTok text" reads "Approve tikTok text?". The engine's refusals begin small ("this is not asked any more"), the door's with a capital.

## JOINS

**Page to door** (`PhoneAPI.do` -> `Phone.act`; every refusal is plain text with a code, except uploads: JSON `{error, have}`)

| Sent by `app.js` / `api.js` | Taken | Given | Fits |
|---|---|---|---|
| `pair {code}` | `code` | `{ok, token}` | yes |
| `signin {email}`, `signout` | nothing | `{ok}` | answered on the phone by `boot.js`, never reaches the PC |
| `unpair` | - | `{ok}` | yes |
| `approve {id}` | `id` | `{ok}` | yes |
| `answer {id, choice}` or `{id, text}` | `id, choice, text`; `choice` is the TEXT of the choice | `{ok}` | no, when the choice holds a `$` sum (4) |
| `not_yet {id}` | `id` | `{ok}` | yes |
| `note {video, agent, text, reach, reason}` | the same; reach `video, kind, always` -> `video, when, always` | `{ok}` | has no `resource` (9) |
| `run {video}`, `stop {video}` | `video` | `{ok}` | yes |
| `new_video {project, title}` | project = slug | `{ok, video}` | yes |
| `say {text, video}` | also `file` (id or name of an own upload) | `{ok}` | the page never sends `file` |
| `tickets {videos, want}` | the same | `{ok, tickets: {id: {ticket, seconds, ready, say}}}` | yes |
| `push {subscription}` / `{off: true}` | only by `phone_link.want`; at the door 404 | `{ok}` | yes, away only |
| `upload/start {video, name, size, need}` | the same | `{id, have}` | yes |
| `PUT upload/<id>?at=` | bytes | `{have, problem?}`; 409, 400 `{error, have}` | `problem` not read (6) |
| `GET upload/<id>` | - | `{have}` | does not say done or not (2, 6) |
| `GET resource?video=&id=` | - | `{text, kind, v}` | yes |

**State** `GET /phone/state`: `{v, signed, paired, account{name, email, plan, credits, per_dollar, renews, spent_month, bills}, pc{name, state: "on", seen, working, version, limits{five_hours, week}, disk_free_gb}, projects[{id: slug, name, kind: "", agents, branch: "main", learnt, cover}],
videos[...], inbox[...], chats{"video/agent": [{who, text, at, reach?, reason?}]}, uploads[{id, video, name, size, need, have, at}], lead{...}}`. `v` is the time, so it always changes.
- **video:** `{id: folder name, project: slug, title, state, credits, expected, ceiling, seconds, updated, preview: null | {url, poster, seconds}, agents[{id, name, kind: model | crew | tool, model, state, share, credits, work}], materials[{id, name, kind, size, from, v, state?}], needs[{id, name, kind}]}`
- **video state:** engine `new, working, waits, finished, stopped, failed, parked` -> phone `new, working, waiting, done, stopped, stopped, stopped`.
- **agent state:** `working, failed, asked, stopped, waiting, done`. The PC's `graph.ts stateOf`: `failed, asked, held, working, ask, waits, check, ...`: "held" = phone "stopped", "ask" = phone "waiting".
- **inbox item:** `{id, video, agent, kind: approve | give | question | permission | credits | told, title, text, at, open, body?, resource?, needs?, choices?, guess?, waits?, cost?, answer?, aside?}`. `credits` is two things: the warning ("Go on", "Stop this video", `waits: false`) and the ceiling ("Go on", "Leave the rest").
  The desk adds `needs_kind` and `file`. Hidden `_do`: `(approve, thing) (give, thing, request) (question, id) (go_on, agent) (ceiling) (warned) (told)`; it is taken out before it leaves.
- **lead:** `{name, state: idle | working, now, lines[{who: you | lead, text, at, card?, video?, file?, choices?}]}`. `app.js now()` still looks for "Watching ...", which only the demo says.

**Door to engine:** `Flows.post("video/<do>")` with `approve {resource}`, `note {on: agent, text, reach, reason}`, `run`, `stop`, `go_on {agent?}`, `leave`, `park {text}`, `give {resource, material: id | {text} | null}`, `answer {id, choice: number | text}`; `FlowRun.teach`; `Flows.new_video({skill, title}, show=False)`; `Flows.add(run, [path])`;
`Flows.get("video/resource", {name, id})`. It reads from `FlowRun.view()`: `state, credits, parked, hold, expected, requests, questions, steps`; from the run: `R, S, Q, A, maker_of, r["says" | "notes" | "asleep" | "limit"], numbers`. From `says`: `ask{kind: approve | give | go_on | ceiling | question}`, `done`, and for the phone `to, note, news: credits | finished | stuck | told`.
**Who else uses the door's code:** `lead.py` (`run, inbox, agent, act, missing, d["lead"], ups`), `desk.py` (`run, item, act, sorted, view, copies.now, ups`), `library.py` (`cache/phone/poster.json`).
**Events it sends to the PC's page:** `settings {settings}`, `desk {what: "notifications"}` (only for "Not yet"), `flow_skill {name}` (after an upload).
**PC settings:** `POST /phone {do: on | off | code | remove{id} | page{page} | lead{name} | relay{relay} | renew}` -> `{ok, phone: view()}`; `view()` = `{on, address, code, until, page, pages, lead, problem, link{relay, on, connected, since, problem, address, key, open, notify, notices}, phones[{id, name, at, seen}]}`.
**Relay:** line `GET /relay/line` (X-Relay-Id, X-Relay-Secret) -> 101; relay `{"ping":1}`, PC `{"pong":1}`; request `{method, path, headers, length}` + body, `{"got":1}`, answer `{status, headers, length}` + body. `POST /relay/notify {to[20], title, body, tag, open}` -> `{sent, gone[], bad[]}`; `open` = `notifications/<id>`, as `sw.js` expects.
Largest body 8 MB on both sides, the page's piece 4 MB. Signature: `method \n path with ? \n time \n once \n sha256(body)`, the same in `away.js signed` and `phone_link.sign`.
**Files:** `cache/phone.json {on, page, lead, phones[{id, name, hash, at, seen}], since}`; `cache/phone/answers.json` (300), `aside.json` (300), `link.json {relay, secret, key, push[], told[5000]}`, `uploads/<id>.json` + `.part`; in each video `cache/phone/ready.json`, `poster.json`. All JSON is written through `safe.write_json`.
