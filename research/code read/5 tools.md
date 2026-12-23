# 5. Tools (read 24 December 2026)

Read whole: `flow_tools*.py` (7 files), `crew.py`, `crew_slots.py`, `workflow.py`, `skills.py`, `skills_ui.py`, `voice.py`, `voice_pace.py`, `sound.py`, `skill_sound.py`, `render.py`, `media.py`, `cutout.py`, `draw.py`, `animkit.py`, `stickers.py`, `script_check.py`, `find.py`, `finder.py`, `measure.py`, `analysis.py`.
Followed only where the tools call out: `safe.py`, `resources.py`, `flow.py`, `flow_work.py`, `flow_app.py`, `app.py`, and the programs of the kinds (`film.mjs`, `map.mjs`, `kinetic.py`, `make_voice.py`, `timing.py`, `mc_film.py`). `story.py` and its neighbours: searched, not read whole.
READ = followed in the code. PROBE = a small script in Windows' temp folder, deleted since (own `APP_NOTE`, own `HEAVY_LOCK`): `runs_code` for every tool, and the big lock with made-up holders. GUESS = not proved.
`flow_tools_explainer.py` and `flow_tools_words.py` were still being written; line numbers are those of about noon.

## Findings, worst first

| # | Where | What is wrong | What the user sees | Sure | Bad | Smallest fix |
|---|---|---|---|---|---|---|
| 1 | `safe.heavy.__enter__`, `__exit__` | The PC's one lock for heavy work counts as dead after 20 minutes, also while its owner works. Allowed to hold it longer: `ex_film` 60 min, `data_film` 50, `ws_film` 40, `map_film` 25, the footage analysis 10 min + 3 s per second of game. When the first one ends it then deletes the lock of the second: `__exit__` only compares the process number, and all videos run in one process | Two or three films drawn at once, a PC that crawls or runs out of memory | PROBE: B entered in 0.0 s while A worked, A's end deleted B's lock, C entered too | high | Ask whether the process lives (`safe.alive`), not how old the file is; write a random mark per holder and delete only that one; inside the process a normal thread lock |
| 2 | the same | The opposite case: a lock left by a program that died is respected for 20 minutes, although its process number is in the file | Every other film "works" for up to 20 minutes and does nothing (happened: Minecraft run, CO2 run) | PROBE: a dead number was waited for | high | the same fix |
| 3 | `safe.heavy` | The wait asks nobody: no `job.check()`, no message | Stop does not end a waiting step; the page says "Draws the film" while it waits | READ | high | `heavy(what, job=None)`: in the loop `job.check()` and `job.tell("Waits for another film on this PC")` |
| 4 | `app.App._make` (Export), against `phone_app` and all tools | Export starts `render.py` without the big lock. The phone copy takes it | Export beside a film of a kind = two renders. Export and phone copy of one video also write the same `cache/mix.wav` (`render.video`) | READ; that the sound gets mixed up: GUESS | high | take the lock in `_make`; give `mix.wav` the name of its output |
| 5 | `flow_tools_mc.mc_finish` -> `research/minecraft film/remake/timing.py finish` | Subtitles and length (45.1 s, 1353 pictures) are written into that program: always the words of "Minecraft Recipes Are Broken". The script of the video is never given to it | Every other Minecraft video gets the wrong subtitles and is cut at 45.1 s | READ | high | give `finish` the words that the job already has (`words_of(job)`) |
| 6 | `flow_tools_explainer.node`, `flow_tools_words.ws_film`, `flow_tools_mc.compiled` and `mc_finish`, `flow_tools_talk.talk_cut`, `flow_tools.pictures` | The child process is not put into `job.procs`, so Stop cannot kill it. `map` and `data` do it right (`run()` with `taskkill /T`) | After Stop the film is drawn on, up to 60 minutes, and holds the big lock | READ | high | one shared `run(job, cmd, seconds)`, the one of `flow_tools_map.py` |
| 7 | `flow_tools_explainer.node` | At the time limit only node is killed. Its Chrome and the profile folder `film-...` in Windows' temp stay. The error is no `Broke`, so the step is tried once more: another 60 minutes, and the raw command line is the reason | Chrome processes left behind; a wait of two hours; an unreadable message | READ (left Chrome: GUESS) | high | the same shared `run` |
| 8 | `mc_places`, `middle()`, `built.json` | All videos build their places on the same spots of the same world, but what is built is noted per video. `FILMING` guards one tool call, not a whole video | Video B builds over A; A then says "as it was" and films in B's scenery | READ | high as soon as two Minecraft videos exist | keep the note in the game's folder (spot -> mark), or give each video its own spots |
| 9 | `ws_voice`, `ex_voice` | No `job.room()` before the paid call and no `job.spend()` after it. `ex_voice` also names no video, so the limit "credits per video" of `resources.allow` never applies. `voice_maker`, `map_voice`, `data_voice` do all of it | The voice is missing in the video's credits and in Usage, and the ceiling does not see it. `ex_voice` even writes "12 credits" into its text | READ | medium (small sums) | copy the three lines of `map_voice` |
| 10 | `map_voice`, `data_voice`: `no voice.json` | Any refusal is remembered for these words, also "no network" and "busy" and "daily limit" | One minute without internet: the film is silent, and "Go on" keeps it silent. Only "run this agent again" (`job.again`) asks anew | READ | medium | remember only `refused` |
| 11 | the five voice tools | Three ways of answering the same refusal: `voice_maker` and `ws_voice` stop and say why; `map_voice`, `data_voice`, `ex_voice` go on with a silent film. `voice_maker` waits when the service is busy, the others do not | The same daily limit stops one video and quietly makes another one silent, with paid work on top | READ | medium, ask the owner which he wants | one function `one_take(job, text, voice, style)` |
| 12 | `flow_app.get("video/resource")` | It gives only the text of a resource, never its files | The finished film of talk, map, data, words, explainer or Minecraft cannot be seen on the PC's video page | READ | high for these kinds | a route for the files of a resource (the phone door has one for films) |
| 13 | `flow_tools.runs_code` with `flow_tools_data.py` | The word `importlib` (the kit's own `said.py`) makes all five data tools count as "runs what an agent wrote". Its head says the opposite, and the opposite is right | Importing a data story project shows the warning "its agents write code" for nothing. A warning that is wrong is not read any more | PROBE | medium | import `said.py` in the child process, or let an explicit `RUNS_CODE = False` win when the file sets it |
| 14 | `flow_tools.check` | An error inside a check is printed and counts as "nothing wrong" | A broken check looks like a passed one: `data_story` that runs into its limit lets the story through | READ | medium | return one line "this could not be checked: ..." and show it, without sending it back |
| 15 | the last lines of `flow_tools.py` | Six plain imports. One typing mistake in one kind's file, or a missing library, and `flow_tools` does not load | The whole app does not start because of a kind he may not use. Today's risk: two files are being written in the running folder | READ | medium | load each in `try`; a kind that fails gives "the app has no tool ..." |
| 16 | `ws_film` | `r.returncode` is ignored and the log is written whenever the mp4 exists. If the program breaks after the mp4 (sheet, measuring), the next try skips the making and dies at the missing `... sheet.png`, for ever | A step that breaks the same way at every "Go on" | READ | medium | write the log only at code 0 |
| 17 | `ex_voice` | One file `voice.wav` for all versions; a failed new take deletes it. `map`, `data`, `words` name it by its content | An older version of the seconds points to another voice; picture and voice do not fit | READ | medium | name it by its content |
| 18 | `tools/mc_film.run` | Waits up to 15 minutes per shot without asking the job; after that the order stays in the game's line | Stop does not stop the game; a late order films into a later video's folder | READ (late order: GUESS) | medium | ask `job.check` in the loop, delete the order's file when leaving |
| 19 | `flow_tools_mc.frames_of`, `RAW` | The pictures' folder is named only by the video's folder name, the stills' folder is one for all. `mc_draft` reads the stills after it let go of `FILMING` | A test copy with a video of the same name, or two videos at once, mix pictures | READ | medium | add a mark of the full path (as `map`'s `folder()`), lay the sheet inside `with FILMING` |
| 20 | `crew.GAME` = `D:\Claude\Among us (2)` | The tools of the footage analysis, the voice reactions, maps and rules lie there | On this PC (PROBE: not there) the analysis breaks at "reading the room names" with a Python path as reason; reactions are "left out"; rules arrive empty, in silence | READ | high for anybody else's PC | a setting, checked before anything starts; the tools belong into the app |
| 21 | no time limit at all | `find.frame`, `find.frames`, `media.ff`, `measure.probe`, `measure.word_times`, `sound.read/faster/lufs`, `voice.at_speed`, `voice_pace.bring`, `script_check.length`, `render.video`, `app._make` | One damaged file: a step or an export that never ends | READ | medium | `timeout=` everywhere, `safe.SAFE_IN` with it |
| 22 | things that only grow | `~/mc-film/out` 8.5 GB, `~/kinds-work` about 1.1 GB, `cache/voices` 37 MB, `cache/find`, `<project>/cache/frames`, `flow/bench/lay N`, `bench.log.jsonl`, the ledgers. Nothing in `engine/` ever empties one. Films of map and data stories exist twice (WORK and the project) | A full disk; the trash does not take these files along | READ, sizes measured today | medium | a list of folders with an age or size, cleaned at the start; the work folder goes with the video |
| 23 | `flow_tools_data.WORK`, `flow_tools_map.WORK` | Part of a video lies outside its folder. The data story's `words` point to a voice there | A copied or moved project loses its voice ("not there any more") | READ | medium | keep the voice in the project, only scratch outside |
| 24 | `voice.DEFAULT_KEY_FILE` | `C:\Users\FPT\...`: the first PC's user | Without the setting: "no key" on every other PC | READ | low, one setting mends it | no default; ask |
| 25 | `map.mjs`, `film.mjs` | Chrome's place is written in (`film.mjs` also knows Edge, `map.mjs` does not) | A PC without Chrome: map stories say "Chrome did not start" | READ | low | one function that finds the browser |
| 26 | `skills._locked` | Lets all threads of the app in at once. `flow_skill._locked` mends it for `.flow`; the old `.skill` keeps the hole | Two changes at once to an old skill: one is lost | READ | low (old file) | goes away with the old skill |
| 27 | `safe.heavy.__enter__` | `os.open` can raise PermissionError while Windows removes the file; `safe.Lock.take` handles it, `heavy` does not | A step breaks once, rarely | GUESS | low | catch it, wait |
| 28 | `crew_slots.code_setup_short` | Asks `find.texts` for `words` and `at`; it gives `text` and `first` | (old flow) what is typed in side clips is never told | READ | low, dead code | goes with it |
| 29 | `ex_film` | The result of `node("sheet")` is not looked at | No sheets, and the last judge sees nothing | READ | low | check it |

## How the tool files are registered

`@tool(id, about, notes=False)` fills `TOOLS`; `CHECKS[id] = fn`; the file is imported at the end of `flow_tools.py`. `runs_code(id)` reads the file in which the function stands.

| File | Tools | Checks | Says `RUNS_CODE` | `runs_code` (PROBE) | Right? |
|---|---|---|---|---|---|
| `flow_tools.py` | among_us_analysis, voice_maker, cut_video | script_lists, voice_words, slots | False | False | yes |
| `_talk` | talk_ears, talk_piece, talk_cut | talk_plan | nothing | False | yes |
| `_mc` | mc_places, mc_draft, mc_shoot, mc_finish | mc_plan, mc_sets | True | True | yes |
| `_map` | map_words, map_voice, map_draft, map_film | map_script, map_plan | nothing | False | yes: JSON only. `map.mjs` turns every `<` into `\u003c`; the refusal of `<` in `film_of` can be walked round with `\u003c`, but is not needed any more |
| `_data` | data_voice, data_draft, data_film | data_script, data_story | nothing | **True** | **no**, finding 13 |
| `_words` (new) | ws_voice, ws_look, ws_film | ws_script, ws_score | False | False | yes: `put()` refuses `"code"`, the only door of `kinetic.py` to a file of code |
| `_explainer` (new) | ex_voice, ex_cast, ex_draft, ex_film | ex_script, ex_plan, ex_parts | True | True | yes. The word filter `forbidden` can be climbed (PROBE: `x.constructor(...)` passes); the fence is Chrome itself, started without names of hosts. That fence was not tried |

**Do the two new ones follow the rules?** Registration, `RUNS_CODE` and data against code: yes. Not: money (9), Stop (6), time limit (7), the return code (16), the voice file (17), and `ex_*` writes `times.json`, `parts.js`, `video.js` with plain `open`, not whole-or-nothing. The head names a check `ex_shots` that does not exist: a shot's code is first tried in `ex_draft`, not when the agent answers. A project that names `ex_shots` stops with "the app does not have the check".
**No check covers them:** `tools/` names no tool of map, data, words or explainer (only `test_security.py` and `test_lead.py` name a few of mc and talk). The 263 checks say nothing about these kinds.

## Copied between the kinds
| What | Copies | Where they differ |
|---|---|---|
| run a program with limit, Stop, taskkill | map, data (good); explainer, words, mc, talk (without Stop) | finding 6 |
| one take of the voice, with refusal | map, data, words, explainer, `voice_maker` | findings 9 to 11 |
| the seconds of the words | `measure.word_times` (map, explainer, voice_maker), `listen.py` (data), `make_voice.true_times` (words) | three truths; the app's own loses numbers |
| code between fences `fenced` | mc, explainer | the same text |
| JSON out of an answer | map `film_of`, data `json_of`, words `score_of`, `crew.issues`, `skills.json_in` | `score_of` gives the bare JSON error |
| `lines_of` / `spoken` (the script's lines) | map, data, explainer | what counts as a heading differs |
| `shots_of`, `read_of`, `font`, `hashed`/`mark`, `folder`, `own` | mc, explainer, map, words | hashes of 8 or 10 letters |
| the work folder | map, data outside the project; words, explainer, mc, talk inside | finding 23 |
Smallest useful step: a file `flow_tools_kit.py` with `run`, `one_take`, `fenced`, `json_of`, `font`, `mark`.

## Who still needs the older engine

Three things need it: (a) the new engine, (b) the chat's tool `crew` (flow `analyze`), (c) the old `.skill` run. No page calls (c): `settings.ts` sends only `voice_key` and `voice_key_default` to POST `/skill`. What reaches it is a chat of a video with a `skill.json` (none in `projects/` here) and `/skill/...` by hand. One old file is left: `skills/Among Us Short.skill`.

**Must stay (a, b):**
| Function | Needed by |
|---|---|
| `crew.Worker` | `flow_app.Flows.worker` (every agent), `skills.ask` |
| `crew.load, own, keep_own, agents, agent, flows, guess, wrong` | the analysis; `App.crew_start` |
| `crew.Run`: `__init__, job, out, keep, tell, edit, plan, planned, fresh, shots, sheets, now_items, message, heard, stronger, ask, issues, repair, work, keeps, ready, go, _go, one, release, stop, running` | `flow_tools.AnalysisRun` and `Bench` |
| `Run.code_prepare, code_game_state`, all of `Game`, `game, kill, hms, at, tag, clean, known, who_made, screen_meetings, clock, num` | the analysis; `game` also `Bench.ready_for` |
| `Run.code_measure, rescue, holes, speeds, rewinds` | `code_fit`. In a Bench `rescue` finds no parts |
| `crew.Setup` (`go, lay, take, empty, divide, edit, say`) | `flow_tools.lay_voice` when there is a recording |
| `crew.items_of` | `Run.now_items` |
| `Gives.look, files, lines, state, measure, sheet, rules, part, frames, map, players, play, events, placed, moments` (+ `span`) | the project "Among Us Short" (`gets`) and `analyze.json` |
| `crew_slots`: `read_slots, read_pauses, words, cuts, cut_list, slots, audio, log, logged, anchor, regions, found, cutout, code_place, code_captions, boxes, owner_of, read_back, code_fit, code_finish_rules, short_id, num`, the wrapped `init` | `flow_tools` (cut_video, captions, music, fit check) |
| `workflow.spoken_only, story_title`, `attach` (`skeld, sticker_choices`) | `flow_tools.VIEWS`, `lay_voice`, `gets` |
| `skills.SkillError, clean_name, clean_branch, slug, now, MAIN, _sig, _key, _body, trusted, _locked, SKILLS, KEEP_HISTORY, EFFORTS` | `flow_skill`, `desk`: the signature of every project lies here |
| `skills.ask, json_in` | `finder` (the chat's tool `fetch`), `voice.write_file` |
| `skills_ui.nomoney, nomoney_deep, key_state` (`cwords, dwords` below them) | app, desk, lead, phone |
| `script_check.parse, state, check, length`, `rules_full, game_full` | `flow_tools`; `gets` |
| `stickers.load, prepare, choose, Video, Rules, feelings, place, blocked, overlap, usage` | `sticker_choices` |

**Could go now** (nothing in `engine/` reaches it):
| What | Lines | Only used by |
|---|---|---|
| `crew.py` from "plans made on the fly" to `kinds_text`: `PlanRun`, `expand`, `look_over`, `checked`, `who`, `pick`, `plateau`, `card`, `recipes`, `chosen`, `promised`, `broken`, `stretches`, `fixed`, `likely`, `drawn_plan`... | about 560 | `tools/crew_check.py`. First move `items_of`, `copied`. `names, asked, on_screen, the_cut, meant, kept` go with `code_notes` |
| `crew.Task`, `write_agent`, `write_flow`, `drawn`, `change/_change` | about 65 | nobody |
| `Run.code_setup, code_notes, changed, astray, code_read_game, code_read_script, code_save, code_show_script`; `Gives.asked, changed, draft, example, script, shots, notes` | about 170 | flows that are not there any more (`crew/flows/` holds only `analyze.json`) |
| `crew_slots.code_setup_short` (by `workflow` only), `code_record`, `attach_tests`, `focused`, `lay_stickers`, both empty `work` wraps | about 150 | old run |
| `script_check.attach`: `card, models, code_check_script, code_side_footage` | about 45 | old run |
| `stickers.for_lines, ask_pick, as_text, commit, finish` | about 45 | `lay_stickers`, tests |
| `skill_sound.py`, all | 203 | `tools/test_sound.py` |
| `voice.make_file, voice_of, words_per_minute, write_file, plain_file` | about 65 | `skill_sound`, `workflow.code_voice` |
| `skills_ui.alive` | 7 | nobody; `safe.alive` is the good one |
| `crew/kinds.json, capability.json, effects.md, library/`, `short_script_card.md`, `short_models.json` | | the above |

**Can go once he agrees to drop the old `.skill`:** `workflow.SkillRun` and the rest of `workflow.py` (about 440 of 493 lines), `skill_chat.SkillChat` where `FlowChat` does not build on it, `App.skill_*`, `project_*`, GET `/skills`, `/skill`, `/project/workflow`, POST `/skill/...` except the key, the tools `workflow` (its `.skill` half), `my_skill`, `run_my_step`, and in `skills.py` `validate, order, read, write, change, agents, agent, agent_set, branch_*, new, blank, rename, delete, view, listing`. `desk` needs `skills.path` for his old file in the trash.
**Take care:** `workflow.STAND_IN` shares its idea with `flow_work`; `crew_slots.attach` and `script_check.attach` change the classes at import, so the order of imports matters.

## Open faults of the real runs

| Run | Fault | State | Shown by |
|---|---|---|---|
| Minecraft | one word ("both") sends a remark to the whole crew | **still there** | `flow_work.Maker.about`: `all\|every\|each\|others?\|whole\|both\|rest` gives None = everybody |
| Minecraft | places are always shown at noon | **still there** | `mc_places`: `time set 6000`, the look shot names no light |
| Minecraft | a harmless line of the game shown as a complaint | repaired, not seen in a run | `SILENT` in `flow_tools_mc.py` |
| Minecraft | a stopped copy leaves the lock | **still there** | findings 1, 2 |
| Minecraft | only a crew gets pictures | **still there** | `pictures(u[2])` is called only in `Maker.crew` |
| Minecraft | code cannot check one crew member's answer | **still there** | `T.check` after all pieces, result only told |
| Minecraft | who gets a remark is guessed from words | **still there** | `about` |
| Minecraft | Haiku cannot be chosen | **still there** | `flow_skill.MODELS = ("opus", "sonnet")` |
| Minecraft | only four work at once | repaired | `Semaphore(8)` in `Maker.crew` |
| Minecraft | the page's preview stays empty | **still there** | finding 12 |
| Data | a tool that never ends | repaired for data (120 to 3000 s) and map; **still there** for what finding 21 lists | `flow_tools_data.run` |
| Data | the scale; "0.1%" as words; the hero's colour | the colour: repaired (`story.py check`, `hero`); the other two: in the kit according to the report, not confirmed by me | |
| Data | no unit, no year in a picture; small line chart | not confirmed | |
| Data, words | a step that waits for the lock looks like work | **still there** | finding 3 |
| Data | the app's word times lose numbers | **still there** in `measure.word_times`; data goes round it, map and explainer do not | `kit/listen.py` |
| Words | the new word lay over the old ones | repaired, filmed again | the report; `kinetic.py`, not measured by me |
| Words | a silence that is not set is told to nobody | repaired | `ws_script` and `MISSED` in `ws_voice` ("NOT SET") |
| Words | false alarm about a word that flies on | repaired | `kinetic.measured` skips `t.carried` |
| Words | the whole score again for one line | partly: after a sending back it may answer with blocks (`flow_work.patched`) | that the Composer does so: not confirmed |
| Words | the voice is not in the video's credits | **still there** | finding 9 |
| Animation | a plate cannot touch the edge | repaired | `over_edge` in `draw.text` |
| Animation | a project cannot say its shape | repaired | `flow_skill` "shape", `flow_app.new_video` |
| Animation | `edit` points to a file nobody can read | repaired | `tools.py` `{"do": "how"}` |
| Animation | closing words cut at 400 letters | **still there** | `said[:400]` in `flow.finish` and `Maker.crew` |
| Animation | more than 15 things become one line | repaired | `by_name_and_time` |
| Animation | `how` and looks leave no trace | **still there** | `tools.edited` answers `how` itself |
| Animation | refused edits not kept | repaired | `st["refused"]` in `Maker.edit` |
| Animation | no code looks at the picture | partly: words, map, data and explainer measure theirs; an animation in the app's own project: **still there** | `CHECKS` has none for it |
| Animation | shapes, groups, carrying a scene on | **still there** | no such call in `edit.py`, `draw.py` |
| Talk | Ears cannot hear by itself | **still there** | `talk_ears`: "cannot hear by itself yet" |
| Talk | cuts into the neighbour's word; edges in running speech | repaired | `into`, `out_of`, `~`, `talk_plan` |
| Talk | what code finds is checked only once | **still there** | `understood`: `if out and k == 0`; no second check after the correction |
| Talk | the film cannot be seen on the page | **still there** | finding 12 |
| Talk | captions do not show who speaks | **still there** | `talk_cut` |
| Talk | a reviewer undoes his note; fresh only once | repaired | `stands`, `flow_work.anew`/`fresh` |

## CLAUDE.md, where this area is not true (any more)
- "`crew.py`, `crew_slots.py`, `workflow.py`, `skills.py`: the older engine, still used by the tools above": true, but `skills.py` also holds the signature of every new project.
- `python tools\crew_check.py` stands among the free checks. More than half of what it checks is `PlanRun`, which nothing runs.
- The table "Where things are" does not name `flow_tools_talk, _mc, _map, _data, _words, _explainer`.
- "One heavy job at a time on this PC" is what the code means to do and does not (1, 4).
- `BACKEND HANDOVER.md` 4.5: "one with `exec` or `eval` in it is found by itself": also one that only names `importlib` (13).

## WORDS
| Same thing | Said as |
|---|---|
| the finished thing | "film": `flow_tools_map.py:82,239,242`, `_data:139,142`, `_words:133,135`, `_explainer:211`; "video": `flow_tools_mc.py:515`, `_talk:193`, `flow_tools.py:375` |
| it is finished | "The film is made" `_data:144`, "the film is made" `_words:140`, "version 2" `_mc:516`, "2:41 of film" style `_map:252` |
| no voice | "NO VOICE: ... The film stays silent." `_data:92`, `_map:96`; "NO VOICE (...). The seconds are estimated, the film will be silent." `_explainer:174`; "there is no score, or no voice" `_words:104` |
| who speaks | "The narrator speaks" `_map:101`, `_data:77`; "Records the voice" `_explainer:165` (nobody records); "The voice is made" `_words:62`; "Line 3 of 20" `flow_tools.py:261`; "Make the voice with Google's voice?" `workflow.py:337` |
| the voice's limit | "the voice service's daily limit was reached" `flow_tools.py:271`; "waiting for the voice service's daily limit" `voice.py:20` (it does not wait) |
| the money's limit | "the ceiling is reached" `flow_tools.py:177`; "the skill's allowance for the voice is used up" `flow_tools.py:271`; "over the allowance" `voice.py:21` |
| left out | "(Left out: ...)" `flow_tools.py:175,287`; "you left the rest" `:273`; "Left out." `crew.py:575` |
| project | "skill" in `flow_tools.py:271`, `workflow.py` everywhere, `resources.py` ("the skill allows ..."); the pages say project |
| the old crew | "The crew is still at work" `app.py:275`, "The crew stopped" `crew.py:546` |
| not for him | "see the skill minecraft-film" `_mc:371`; "words.json beside it" `_talk:37`; "story.json: ..." `_data:121`; "crew/flows/analyze.json" `flow_tools.py:173` |
| dollars | `crew.finish` writes "$0.123" into `jobs.tsv`; `crew.go` "more than $8 worth of tokens" (`nomoney` mends it only on some ways) |

## JOINS
**A tool:** `fn(job, maker) -> {resource id: content, "said": str}`, or it raises `Broke(why, final)`, `Paused`, `Stopped`, `safe.LimitReached`. Anything else is tried once more.
**content:** `{"text": str, "files": [paths with /], "data": dict or list or None, "none": bool}` (`flow.content(text, files, data, none=)`).
**A check:** `fn(job, {resource id: text}) -> [str]`. **before:** `fn(job) -> str`. **view:** `fn(text) -> str`.
**The job gives:** `run, agent, step, n, mode, reads, used, gives, notes, problems, requests, decided, answers, again, resume, leave, procs, check(), tell(now, progress), room(dollars, by), spend(dollars, by), read(id), earlier(id)`.
**The host gives (flow_app.Flows):** `address, key, program(), worker(who, agent, heard), show(run), edit(run, calls, who) -> (ok, text, {item: added|changed|removed})`.
**Resource ids that tools find by name:** Among Us: `script, cutouts, side_ask, assign, voice_time, voice_ins`; map: `script, film`; data: `script, numbers, seconds, story`. By a mark in the text: mc `## Shot`, `def place_`, `def shot_`, `word@picture`; explainer `Line 1, `, `## Shot`, `function show_`, `function shot_`; words `## Words`, `"screens"`. A renamed resource keeps its id, so this holds; a new project with other ids breaks.
**data handed on between tools:** talk `{"talk": path}`, `{"piece": true}`, `{"joins": [...]}`; map `{"map_words": {length, estimated, words: [{word, start, end}]}, "voice": path}`, `{"faults": [...]}`, `{"wrong": true}`; data `{"words": {lines, end, from, lost}, "voice": path or ""}`; words `{"times": path}`, `{"score": path}`; explainer `{"voice": path or ""}`, `{"cast": mark}`, `{"shots": {n: mark}}`, `{"film": path}`; mc `{"places": {name: mark}}`, `{"shots": {...}}`, `{"frames": folder}`.
**Three forms of a word's time:** `{w, s, e, guessed}` (`measure`), `{word, start, end}` (map, talk), `word@second` (text).
**Written into the run:** `run.d["game"] = {recording, resource}`, `run.d["voice"] = {over, keys}`, `run.d["touched"]`, `run.d["edits"]`; files `flow/{analysis,bench,takes,talk,map,data,words,mc,explainer}/`.
**GET `/flow/tools`** -> `{"tools": [{"id", "about"}]}`. **GET `/flow/video/resource`** -> `{"kind", "v", "text"}`: no files.
**`flow_tools.runs_code(id)`** -> used by `desk.would_run`. **Reasons a step stops** are read by `desk.WHY` with patterns: the new kinds' reasons ("the drawing did not finish in", "the map tool did not finish in", "Command '[...]' timed out") have to be compared with it.
**`V.make(...)`** -> `{file, length, chars, dollars, credits, paid, model, voice, style, speed, text}` and with `words=True` `{words, not_heard}`; raises `VoiceStopped(state)`: `daily_limit, no_network, no_key, bad_key, refused, over, busy`.
**The big lock:** `cache/heavy.lock`, text "what pid"; `safe.Lock` files are JSON `{pid, at, since, what}`. Two forms.
