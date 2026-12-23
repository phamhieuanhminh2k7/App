# The routes of the desktop places (`engine/desk.py`)
JSON, on the app's own server with its key. A refusal is code 400 with one plain sentence as text: show it as it is.
`video` is the short id everywhere here (`count_3`); the routes `/flow/video/...` and `open` want `"projects/" + video`.
Times are `2026-12-23T14:05:09.120Z`. Event of the server: `{type: "desk", what: "notifications" | "trash" | "projects"}` = ask again;
the events `flow` (a run moved) and `flow_skill` (projects or videos changed) come as before.

How a video stands (`state`, what waits, whether Stop is offered) is worked out only in `engine/standing.py`: `run.now` `{state, at_work, can_stop, waits: [{id, kind, on}]}` in
`/flow/video` and in every event `flow`, `waits` (a number) beside `state` in `/flow/skills`, `counts` on every item here. A page never works it out itself.

**GET /desk/notifications** `{waiting, waits, items, videos, agents}`. `waiting` = the number beside the bell (`waits` is the same number).
`items` = the phone's inbox, same items, same order (open ones first): `{id, video, agent, kind, title, text, at, open, cost?, body?, choices?,
guess?, waits?, needs?, resource?, answer?, aside?}`; kind: approve, question, give, permission (an agent stopped), credits, told (news).
`videos` `{id: {title, project, name, state}}`, `agents` `{"count_3/writer": "Script writer"}`: the names for the ids.
**POST /desk/notifications** `{id, do: "approve" | "answer" | "not_yet", choice?, text?}` -> `{ok, waiting}`. News is put away with `answer`.
`not_yet` with `text` on an approval = a note to the agent that made it, for this video. An open `give` also has `needs_kind`, and `file: true` when only a file will do: the video's page. A change instead of a yes: `POST /flow/video/note`.
Example: `{"id": "i3f…", "do": "answer", "choice": "Keep it far"}`

**GET /desk/activity?since=&before=&video=&kind=** `{items, more, problems}`, newest first, about 200 at a time (`more`: there are older ones; `since` = the `at` of the newest you have,
`before` = the `at` of the oldest you have: the page before it). `kind`: one, several with commas, or `stops` (failed, file_failed, stuck, stopped, parked).
Item: `{id, at, video, title, project, agent, agent_name, kind, text, what_to_do, detail}`; `text` is the ONE sentence to show.
kind: app_started, made, started, finished (an agent), asked, answered, approved, gave, note, sent_back, failed, stopped, stuck, parked, ready,
credits, told, not_yet, left, file, file_failed, trashed, restored.
`what_to_do` is null or `{do, label, post?, body?, open?}`: `go_on` and `again` = send `POST /<post>` with `body`; `open` = go to
`{place: "video" | "project" | "settings" | "trash", id}` (settings: id is the group, `voice`). Only what is still so has one.
`detail` = the raw reason, only for a small "Details" (often technical). `problems`: videos that cannot run now, same form, no `at`.
Example: `{"kind": "failed", "text": "Filmer stopped: Claude gave no answer for ten minutes.", "what_to_do": {"do": "go_on", "label": "Try again",
"post": "flow/video/go_on", "body": {"video": "projects/count_3", "agent": "filmer"}}, "detail": "it did not answer for ten minutes", …}`

**GET /desk/usage?month=2026-12** (default: this month; `month=all`) `{month, credits, months: [{month, credits}], projects: [{project, credits}],
videos: [{video, title, project, credits, all_time, expected, trashed}], agents: [{project, agent, name, credits, all_time, expected}], missing: [sentence]}`.
`expected` is for a whole video, so compare it with `all_time`; null = not known yet. `missing` = what the numbers do not hold.

**GET /desk/search?q=** `{items}`, at most 30: `{kind: "project" | "video" | "agent" | "notification", id, name, project, video, state?, open?}`.
id: the project's name, the video, the agent's id, the notification's id. Every word must be a part of the name; capitals and accents do not matter.
**GET /desk/recent** `{items}`, at most 12: `{video, name, project, state, at, why: "opened" | "changed"}`.

**GET /desk/trash** `{items: [{id, what: "video" | "project", name, project, at, from, size, videos}]}` (`videos`: how many lie in it; `from`: the folder).
**POST /desk/trash** `{do: "put", what: "video" | "project", id}` (id: the video, or the project's name; a project takes its videos along) -> `{ok, id}` (for undo) ·
`{do: "restore", id}` -> `{ok, what, video?, project?}` · `{do: "empty", id}` -> `{ok}`: gone for good, ask before it.
The old `POST /bin {name}` goes to this trash too and answers `{ok, id}`.

**POST /desk/report** `{text}` -> `{ok, file, name, holds: [sentence]}`: one zip in the app's `logs` folder (`POST /logs` shows it).
In it, and nothing else: `report.txt` (his sentence, versions, free disk), `diary.jsonl` (three days: when, what, which video, step, model, credits; no texts),
`app.log` (the last 600 lines since the start; files by name only, keys, addresses and long quotes taken out), `runs.json` (each video's title, project,
and per step state, credits, seconds, error; per thing state and version), `settings.json` (no name, no folders, no key place).

**POST /desk/export** `{project, folder?}` or `{project, pick: true}` (Windows asks where) -> `{ok, file, name, holds, left_out}`; `{ok: false}` = nothing chosen.
**POST /desk/import_look** `{pick: true}` or `{file}` -> `{ok, file, project, agents}`: only a look, nothing is taken in. Ask him, then send `file` to import.
`POST /reveal {project_file: file}` shows a file exported since the start in its folder.
**POST /desk/trust_look** `{project}` -> `{ok, project, sign, agents, tools, code, say}`: for a project that came from a file and is not trusted yet (`outside: true` in `/flow/skills` and `/flow/skill`): what could run with his yes, in words (`say`). `code`: its tools run program code that its agents write.
**POST /desk/trust** `{project, sign}` -> `{ok, project}`: his yes, for exactly what `sign` was given for. Until then nothing of it runs: no video, no test, no chat.
**POST /desk/import** `{file, as?}` or `{pick: true, as?}` -> `{ok, project, lacks}` or `{ok: false, why, exists, as, file}`: the name is taken;
send again with `file` and `as` (a free name is proposed). `lacks`: tools and files this app does not have.

**GET /desk/profile** `{name, signed: false, email, plan: {value, state}, credits: {value, state}, pc, version, phone: {on, paired, phones: [{id, name, at, seen}]}}`;
state: `"not connected"`. The name is the setting `user_name`: `POST /settings {user_name}`. `account()` in `desk.py` is what the real accounts replace.
