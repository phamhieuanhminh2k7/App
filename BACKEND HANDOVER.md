# Backend handover (2026-12-23)

For the developer who takes over the backend. Written from the code as it lay on the disk on branch `build-2`, with
uncommitted changes, while small fixes were still going in (`engine/places.py` appeared during the writing). Look
functions up by name, not by line. Nothing was run for this page except four harmless probes, named where they are used.
"Not confirmed" = I could not see it in the code. Sizes in part 5 are my rough guesses in working days of one person.

**Before anybody but the owner uses it: rows 1, 3 and 8 of 4.1 (what is closed since, and what is not, stands in the last
column there).** Until then keep the phone door off on networks you do not trust, and trust no project file of a stranger.

## 1. What exists

| Part | Where | What it is |
|---|---|---|
| PC app and its local server | `engine/app.py` (`App`, `Answer`), pages in `preview/` | Python standard-library server on 127.0.0.1:8770 (or the next free port to 8789). TypeScript pages, types stripped by Node when served. Opens in a Chrome or Edge window |
| Engine | `engine/flow.py` (a run), `flow_skill.py` (project files), `flow_work.py` (what an agent is told), `flow_tools*.py` (code tools), `flow_app.py` (routes `/flow/...`) | A project is a workflow of agents; each video runs it. Agents are `claude` processes |
| Assistant ("Lead") | `engine/lead.py` | One agent over all videos, one talk for PC and phone |
| Desktop places | `engine/desk.py`, `preview/place_*.ts`, `preview/bar.ts` | Notifications, activity, usage, search, trash, report, export and import, profile |
| Phone door | `engine/phone_app.py` (`Phone`, `Door`, `Answer`, `Upload`) | A second server on 0.0.0.0, the app's port + 1 or the next free one. Off by default |
| Phone page | `phone/h/`, `phone/api.js`, `phone/h/away.js`, `sw.js` | Plain JavaScript, served by the door |
| Relay | `relay/relay.py`, `relay/push.py`; the PC's side `engine/phone_link.py` | For use away from home. Has run only on this PC |
| Android shell | `phone/android/` | Capacitor project, not built. It would show made-up data: it is not joined to a PC yet |

State is files, no database: `projects/<video>/` (`project.json`, `flow.json`, `flow/`), `skills/*.flow`, `cache/`
(`app.json`, `settings.json`, `phone.json`, `phone/link.json`, `lead/chat.json`), `logs/<day>.jsonl`, `trash/`.
`engine/places.py` is becoming the one place that knows these folders.

```
 AT HOME   phone page --http, X-Phone: token-------------------------------+
           (api.js)                                                        v
 AWAY      phone page --https--> relay.py ==line the PC opened==> phone_link.Link.check()  -> phone door
           (away.js signs: X-Away)  (reads everything)            signature, age, not twice   phone_app.Answer
                                                                                                   |
                       Phone.act("approve" | "note" | "run" ...) -> flow_app.Flows.post("video/...")
                                                                                                   |
                       flow.FlowRun -> flow_work.Maker -> crew.Worker = one `claude` process
                                                             | its tools (engine/tools.py, MCP) POST /tool, X-Key
                                                             v
                       result: projects/<video>/flow/<thing>/v<n>.json -> App.tell() -> the PC's page (/events)
 BACK      the phone asks GET /phone/state again and again; phone_link.Link.tell() -> relay /relay/notify -> push
```

**Run it on one PC** (Windows, from the app's folder). Needs Python 3.13 with numpy, scipy and Pillow, Node, ffmpeg and
ffprobe on the PATH, Chrome, and the `claude` program signed in. There is no requirements file: write one first.

| What | Command |
|---|---|
| The app | `Open the app.cmd`, or `python engine/app.py`. With `--no-open` it prints its address with the key |
| Projects on a new PC | `python tools/trust_skill.py` once: signs `skills/*.flow` with this PC's key. Only files you trust |
| The phone | Settings, Phone, switch on, open the shown address, type the code |
| The relay | `python relay/relay.py`, then Settings, Phone, Relay: `127.0.0.1:8870` |

Free checks (no model, nothing paid, stand-in agents; run ONE at a time):

| Check | Covers |
|---|---|
| `python tools/test_flow.py`, `test_skills.py`, `test_lead.py`, `test_desk.py` | engine, project files, assistant, desk |
| `python tools/test_phone.py`, `test_relay.py` | phone door, relay |
| `python tools/test_security.py` | the holes of part 4, with hostile requests (3 minutes; its case numbers stand in 4.1) |
| `node tools/test_flowpages.mjs`; the same with `8799 --count` | pages on a stand-in; pages on the real engine |
| `node tools/test_phone_page.mjs`, `test_away_page.mjs`, `test_settings_page.mjs`, `test_place_*.mjs` | pages in a headless Chrome |

`tools/check_all.py` is meant to run them all. **It was not on the disk when this was written: not confirmed.**
Read next: `phone/BACKEND.md`, `relay/README.md`, `engine/DESK ROUTES.md`, `research/phone/making the real app.md`.

## 2. Every route

**Phone door** (`phone_app.Answer.handle_it`). "Phone" = header `X-Phone` with the token of a paired phone. Through the
relay every `/phone/...` request also needs the signature `X-Away`, except OPTIONS and films or posters with a ticket.

| Method, path | What it does | Who |
|---|---|---|
| GET `/`, `/<file>`, `/api.js`, `/boot.js` | the page | anybody |
| OPTIONS any | CORS answer | anybody |
| POST `/phone/do/pair` `{code}` | gives the token | who has the six digits |
| GET `/phone/state` | everything: videos, inbox, talks, uploads | phone |
| GET `/phone/resource?video=&id=` | the text of a material | phone |
| POST `/phone/do/approve` `{id}` | his yes | phone |
| POST `/phone/do/answer` `{id, choice, text}` | a question, a missing thing, the ceiling, "seen" | phone |
| POST `/phone/do/not_yet` `{id}` | puts a request aside | phone |
| POST `/phone/do/note` `{video, agent, text, reach, reason}` | a note to an agent | phone |
| POST `/phone/do/run`, `/stop` `{video}` | starts or stops a video. **Run spends credits** | phone |
| POST `/phone/do/new_video` `{project, title}` | a new video | phone |
| POST `/phone/do/say` `{text, video, file}` | a message to the assistant (see weakness 2) | phone |
| POST `/phone/do/tickets` `{videos, want}` | ten-minute tickets for films and posters | phone |
| POST `/phone/do/unpair` | this phone is out | phone |
| POST `/phone/do/signin`, `/signout` | nothing: stand-in | phone |
| POST `/phone/do/push` `{subscription}` or `{off}` | notifications. Answered by `phone_link`, only behind a relay | phone, signed |
| POST `/phone/upload/start` `{video, name, size, need}` | begins or resumes a file | phone |
| PUT `/phone/upload/<id>?at=`, GET `/phone/upload/<id>` | a piece; how much is there | the phone that began it |
| GET `/phone/preview?video=`, `/phone/poster?video=` | film (with Range), picture | ticket for that video, or phone |

**Relay** (`relay.Relay`). "PC" = headers `X-Relay-Id` and `X-Relay-Secret` that belong together, and the id stands in `allowed.txt` if that file exists.

| Method, path | What it does | Who |
|---|---|---|
| GET `/relay/line` | becomes a line that the PC keeps open | PC |
| POST `/relay/notify` `{to, title, body, tag, open}` | sends up to 20 notifications | PC |
| GET `/relay/push` | the public push key | anybody |
| GET `/relay/ok` | alive, and how many PCs | anybody |
| GET, POST, PUT, OPTIONS, any other path on `<id>.<domain>` | carried to that PC | anybody; the PC decides |

**Desk** (`desk.Desk`), on the local server. Who: the app's own window (cookie) or its own tools (`X-Key`), `Answer.mine()`.

| Method, path | What it does |
|---|---|
| GET, POST `/desk/notifications` | the inbox; approve, answer, not_yet |
| GET `/desk/activity?since=&video=` | what happened, and what to do about it |
| GET `/desk/usage?month=` | credits by month, project, video, agent |
| GET `/desk/search?q=`, `/desk/recent` | find; the last 12 videos |
| GET, POST `/desk/trash` | list; put, restore, empty |
| POST `/desk/report` `{text}` | writes a problem report zip into `logs/`. Sends nothing |
| POST `/desk/export`, `/desk/import` | a project as one file, out and in. What comes in is not trusted and does not run |
| POST `/desk/trust_look`, `/desk/trust` `{project, sign}` | what an imported project could run, in words; his yes to exactly that |
| GET `/desk/profile` | name, account seam, PC, phones |

Beside them on the local server, same rule: POST `/phone` (door, code, phones, relay), GET and POST `/lead`, `/flow/...`
(`Flows.get`, `Flows.post`), POST `/tool` (agents' tools), `/upload`, `/events`, and the older routes in `App.post`.

## 3. What is stand-in

| What | The seam | Today |
|---|---|---|
| Sign in, PC page | `signIn(email)` in `preview/place_start.ts`; the "Sign out" button in `place_profile.ts` | returns `signed: false`; sends nothing; the part before the @ becomes the name |
| Account | `account()` in `engine/desk.py`; keep its form | nobody signed in, plan and credits "not connected" |
| Sign in, phone | `signin`, `signout` in `Phone.act()`; `BOOT` in `phone_app.py` | only remembered in the phone's `localStorage` |
| Plan and credits on the phone | the key `account` in `Phone.state()` | only the Claude plan's name is real |
| Counting credits | `engine/credits.py` (`PER_DOLLAR` = 1000); `Worker.worth` in `crew.py`, from `total_cost_usd` | counted on the PC, so a customer could change it. Never bill from it |
| Product name | "Video app": `<title>` in `preview/index.html`, heading in `place_start.ts`. "Lead": `phone/android/capacitor.config.json`, id `app.lead.phone` (hard to change after a store release), the default in `phone_app.py`. Icon `phone/h/icon.png` | no name chosen: ask him |
| Notifications | `push.Push.send()`; `Link.tell()` on the PC | written, never sent one; needs `cryptography`. Web push only: store apps need Google's and Apple's services |
| Voice | `voice.Service` and its child `Google` in `engine/voice.py`; key file from the setting `voice_key_file` | the owner's own key |

**The model provider.** The `claude` program (found by `chat.program()`) is started in three places only:

| Where | Used for |
|---|---|
| `crew.Worker.__init__` | every agent of a run (through `Flows.worker`), the older crew and workflow, single questions (`skills.ask`) |
| `chat.Chat.start` | the chat beside a video; `LeadChat`, `SkillChat`, `FlowChat`, `LearnerChat` are its children |
| `claude_info.Info` | which models, plan and limits there are |

`Worker` is the interface to copy: `ask(text, pictures) -> answer`, `worth` (dollars), `use` (tokens), `heard(event)`,
`close()`. A provider with an API key can stand behind it if it runs the tool loop itself (only `edit` and `look`).
`Chat` is harder: resuming, permission questions and the event form are those of the `claude` program. Price tables
stand in `diary.PRICE` and `credits.py`; model names in `phone_app.MODELS`, `flow_skill.MODELS`, `skills.MODELS`.
**This blocks selling:** the research (`making the real app.md`) found that Anthropic does not let other products offer
claude.ai login or plan limits without approval. Customers need API keys. Read the current terms yourself.

## 4. Security, read as an attacker

### 4.1 Weaknesses, worst first

The last column: the state on 23 December 2026, after the first repairs. "Closed" names the case of `tools/test_security.py` that
proves it. The same check was run on the code from before: the cases of rows 2, 4, 5, 6 and of the token's end fail there, and for row 7
the pairing code was used up in the middle of 4a, which only a pairing does; the later cases of parts 2 to 6 could not run there (they use what is new). The other columns stand as they were written, before the repairs.

| # | Where | What could happen | How bad | Fix | State |
|---|---|---|---|---|---|
| 1 | `flow_tools_mc.guard()`, `compiled()`, `NAMES` | Python written by an agent is run with `exec` behind a word filter. The filter lets `gi_frame` through (probe: harmless code reached `sys` and the real `open`) and numpy's `tofile` (probe: allowed), which writes files. The check `mc_sets` runs such code without Minecraft. So **an imported project, or a prompt hidden in material, can run any program on the PC** once a video with these tools runs | Critical | Take `mc_*` out of `TOOLS` and `CHECKS` for customers now. Later: no `exec`; a small language of its own, or a real sandbox (another user or container, no network, no disk). A longer word list is not a fix | **Still open.** The filter can be climbed as before. New: an imported project cannot run it before his yes, and the question says so in plain words (3e, 3g, 3k to 3m). See 4.5 |
| 2 | `Phone.act("say")` -> `Lead.say()` | The phone may send `file` as a full path on the PC. The PC page's way checks it with `App.may()`; the phone's way does not. Then "attach that file to video X" makes it a material, and `GET /phone/resource` gives its text (txt, md, csv, json, srt under 2 MB): the voice key, `cache/app.json`, `cache/phone/link.json`. Pictures go to the model. A network path (`\\host\...`) makes Windows contact that host at once, usually with the user's login hash. The page itself never sends a path | Critical together with 3 | In `act("say")` take only the ids of finished uploads of this phone. Refuse every path | **Closed, proven by 1a to 1e.** Only the id or the name of its own upload, and only a name goes on. The PC's page: only files chosen in the window (1f, 1g) |
| 3 | `phone_app.Door`, all of it | Plain http on 0.0.0.0. Anybody on the same Wi-Fi who can listen in reads the code, the token, scripts and films. The token never runs out, so he is the phone from then on: approves, starts videos, and has 2. An active one changes the page | High | TLS (part 5, step 2). Until then sign requests at home too, bind to the home network's address only, let tokens run out | **Still open:** plain http, all networks. Better: a token ends after 30 days without use (5a to 5f) |
| 4 | `phone_app.Answer.page()` | No token needed: `GET /%5C%5Chost%5Cshare%5Ca.js`. `os.path.join` gives `\\host\share\a.js` (probe), and `os.path.isfile` touches it BEFORE `safe.inside` refuses. The PC contacts a stranger's file server and may give its login hash. Works through the relay as well: page files need no signature | High | Refuse any part with `\`, `:` or `..` before touching the disk. Better: a fixed list of files made at the start | **Closed, proven by 2a, 2b**; the app's own server by 2c to 2e |
| 5 | `Desk.bring()` | It checks `files` of an agent's own resources and `file` of its examples. But `flow_skill.named()` allows both names in both, and `flow_work.own_things()` reads both. So `fixed: [{name, file: "cache/phone/link.json"}]` comes in, and on a run the content is given to the agent. Showing the project already touches such paths (`flow_skill.count`), network paths too | High | Handle `file` and `files` in both lists; refuse every path that is not in the zip. Rebuild the project from known fields instead of keeping the raw one | **Closed, proven by 3a to 3c.** Rebuilt from known fields, for main and every branch |
| 6 | `Desk.bring()` -> `flow_skill.new()` | An imported project is signed as trusted at once. Its instructions are a stranger's prompts, its ceilings are the stranger's numbers, and nothing says so when it is run. `FlowChat` puts those instructions into a chat that may `Read`, `Glob` and `Grep` (`SkillChat.allowed`) with no limit on the folder (limit by the program: not confirmed) | High | Mark it "from outside" until the user looked at it; use the PC's own ceilings; take the file tools out of these chats, or hold them to one folder | **Closed, proven by 3d to 3j:** unsigned, does not run, no chat, no test, until he trusts what was shown. Still open: its ceilings are the stranger's numbers (the question names the one for a video), and the file tools of these chats after the yes |
| 7 | `phone_link.Link.check()` | A path that begins with `//phone/` is read as a page file, so no signature is asked. Python's server then turns `//` into `/` (seen in its source), and the door reads `/phone/...`. The link drops the token there, so what opens is **pairing without the relay key**: from the internet somebody can try codes, and a hijacked relay can use a code it sees passing | Medium | Refuse paths with `//`; read the path once and hand on exactly what was checked. Add a check to `test_relay.py` | **Closed, proven by 4a to 4e** (31 ways of writing the address) |
| 8 | the relay as a whole | Whoever runs or takes it reads scripts, notes, films, the code, the phone's token and the PC's secret. It serves the page, so a changed page steals the key. Answers of the PC are not signed: it can show "Approve the title" over the id of something else | High once it is public | The page from a store app; encrypt both ways between phone and PC with a key the relay never has; pin it when pairing | **Still open** |
| 9 | `relay.Relay` | Without `allowed.txt` anybody can make a secret and use it. No limits per address, per PC, in bytes or connections. Any such "PC" can send notifications through your push key to addresses it knows | High once it is public | Always need an account's token for a line; count and limit; a limit on `/relay/notify` | **Still open:** `allowed.txt` is not needed, no limit in bytes. Better: limits on connections, on waiting requests and on notifications (4h; the first two have no case) |
| 10 | `Phone.upload_start()`, `Upload` | No largest size and no largest number: a phone can fill the disk down to 2 GB and make any number of unfinished uploads. Any type is taken when `need` is empty (`.exe`, `.lnk`, `CLAUDE.md`). Nothing opens them, but they lie in the video's `files/`. Whether the video chat would read such a `CLAUDE.md` as instructions: not confirmed | Medium | A list of types; limits per file, phone and day; look at the content, not at the name | **Closed, proven by 2g, 2h, 6a to 6c.** Not looked at: the content of a file, only its name |
| 11 | `flow_app.add()`, `phone_app.Copies.length()`, `app.small_copy()` | ffmpeg and ffprobe open files from phones without limits. A "video" can be a playlist that names other files, and ffmpeg has had many holes. `finder.SAFE_IN` shows the careful way, but only `finder.py` uses it | Medium | `SAFE_IN` everywhere, a time limit everywhere, a process with few rights | **Partly.** Lengths, small copies, posters and thumbnails read plain media only (6h). Still open: `media.py`, `script_check.py`, `flow_tools.pictures()`, the footage analysis; no process with few rights |
| 12 | phone tokens (`Phone.pair`, `api.js`, `away.js`) | Token and relay key lie in `localStorage`, with no end and no lock. Who has the open phone has everything until it is removed on the PC (that works at once, tickets too). The Android project has `allowBackup="true"` | Medium | Tokens that renew; the phone's key store; fingerprint before a yes and before spending; `allowBackup="false"` | **Partly.** Tokens end and a removed phone is out at once (5a to 5g). Still open: `localStorage`, no fingerprint, `allowBackup` |
| 13 | `Phone.act("run")`, `"new_video"`, `"say"` | No limit on how often. A taken phone can start videos without end; a ceiling holds only if the project has one | Medium | A sum per day for the account, checked where the money is counted | **Still open** |
| 14 | `Door`, `relay.meet()`, `app.Answer.do_POST` | One thread per connection without a limit. Wrong codes hold one lock for up to 3 s, so somebody can keep the owner from pairing. The local server reads the whole body before it looks at the key: a web page can make it eat memory | Low to medium | Limits on connections and per address; look at the key first; a largest body | **Closed, proven by 5h to 5n, 6d, 6e** for codes, bodies and connections of one place. Still open: somebody can use up his codes, then he has to make a new one |
| 15 | secrets as plain files | `cache/app.json` (key), `phone/link.json` (relay key and secret), `skills/.machine`, the voice key file. The app lies in a OneDrive folder on this PC, so copies may be in the cloud (sync not confirmed). The local key also stands in the command line of each `claude` process | Medium | Windows' own store (DPAPI); app data outside OneDrive | **Still open.** Better: no page and no tool gets these files (2k) |
| 16 | `diary.note()`, `logs/` | Every message, note and answer in full, kept for ever | Medium for customers | Part 5, step 8 | **Still open** |
| 17 | `Lead.do_run_video()`, `do_stop_video()` | The guard looks for a word like "start" but not for a "not" before it: "don't start it yet" passes. Then only the model stands between him and spent credits | Low | The test with `NO`, as `do_settle` has it | **Still open** |

### 4.2 What the builders named, checked

| Said | Found |
|---|---|
| Plain http at home | True: 3 |
| The relay reads everything; a hijacked one can change the page | True: 8. Besides, the token it sees works at home, where no signature is asked |
| An imported project is signed as trusted | Was true. Since 23 December it is kept unsigned until he trusts it (3d to 3j) |
| The report zip can hold short pieces of raw errors | True. `Desk.scrub()` takes out paths, keys, mail addresses and long quotes, and cuts at 200 to 300 letters; a short name or sentence can stay. Video and project titles are in it whole. It is only written on the PC, sent nowhere |
| Six-digit code | Was: about 500 tries in its ten minutes. Now fifteen wrong ones in all for each code he makes, five from one place, then a wait of 1, 2, 4... minutes (5h to 5l): about 1 in 67,000. Use a QR code with a long secret, and "Allow this phone?" on the PC |
| Short tickets for previews | True and sound: ten minutes, one video, kept as a hash, gone with the phone. They do stand in addresses: keep them out of a proxy's log |

### 4.3 What a hidden prompt can do

Scripts, transcripts, file names and pictures are read by agents and by the assistant, and nothing marks them as "not orders".
- **Agents of a run:** started with `--tools ""`, so no files, shell or web, only `edit` and `look`
  (`flow_work.Maker.tools_of`). That is a good wall. Holes: 1, and `edit.bring_in`, which takes any path on this PC
  as a picture or sound for the video (one on another machine is refused since 23 December: 2l).
- **The assistant** reads titles, questions and scripts (`overview`). Its guards are in code (`hear`, `cut`, `among`,
  `do_settle`): a yes needs his own words from his latest message, a word of yes and the name of the thing. I found no
  way to approve without him. What is left: `ask` can show choices that mislead, and his touch then counts as his
  words; `attach` and `open_video` need no words of his; and 17.
- **The chat beside a video** is a full Claude Code with files and shell. It asks before acting, unless the user chose
  `acceptEdits` or `auto` (`chat.MODES`). Customers should perhaps not have it: ask the owner.

### 4.4 What looked sound, and why

- **Web pages in the user's browser against the local server:** `Answer.mine()` checks Host, Origin and a random key; the
  cookie is HttpOnly and SameSite=Strict; POST must be JSON. That stops foreign pages and DNS tricks. It listens on 127.0.0.1 only.
- **CORS `*` on the phone door** gives no access by itself: the token is a header that a foreign page does not have. It does
  let any page try pairing codes. Narrow it when the store app has a fixed origin.
- **Tokens:** 32 random bytes, only the hash kept, compared in constant time.
- **The signature through the relay:** HMAC over method, path, time, one-time number and body; five minutes; not twice. The key
  is strong and stands after `#`, which no browser sends. Apart from 7 it holds.
- **Addresses:** `safe.address()` reads a path once, for the relay (its own copy), the link, the door and the app's server. What can be
  read in two ways is refused. `safe.served()` opens a page file, `safe.network()` tells a path on another machine from its text alone.
- **Upload names:** `App.place_for()` takes the last part of the name, removes bad characters and never writes over a file.
  Upload ids are random and bound to their phone. I found no way out of the folder.
- **Video names:** `Phone.run()` and `library.folder()` check the name and then the real place. `..` does not pass.
- **The import zip:** names checked against `..`, drives and doubles, 2 GB and 20,000 files at most, every file hashed. No
  way out of the folder. The import itself runs nothing: the danger is what it names (5) and the later run (1, 6).
- **Logs:** the door logs errors with the path but without what follows `?`, so no tickets and no tokens; the relay logs no
  requests. Exception: `--no-open` prints the local key.
- **Push:** only known push services are called and redirects are refused, so the relay cannot be sent elsewhere.
- **HTML:** the phone page escapes with `esc()`, the PC pages mostly set text. I did not follow every place, and there is no
  Content-Security-Policy: add one.

### 4.5 What a real fence for code written by agents needs

`flow_tools_mc.guard()` is a word filter and stays climbable. Until there is a real one, the only protection is the yes: a project from a
file does not run before it, and the question says that its agents write code (`Desk.would_run`, `flow_tools.runs_code`). **A new file of
tools that runs what an agent wrote (code, a web page, a command) must say `RUNS_CODE = True`**; one with `exec` or `eval` in it is found by itself.
His own projects with such tools have no fence at all: a sentence hidden in a material could make an agent write harmful code.
- Best: no Python. A list of shots as data (move, turn, place, keys over time), read by code of ours.
- Else the code runs as somebody who can do nothing: a process of its own under another Windows identity (AppContainer or a second user
  without rights), with no network, no reading outside one empty folder, no writing but one result file of a fixed form, no child
  processes, and a limit on time and memory (a Job object). Linux: a container with the same limits, no network, read-only.
- The parent takes the result as numbers only, checks every one, and never unpickles or runs anything that comes back.
- Checks: code that tries `open`, sockets, `ctypes`, `gi_frame`, numpy's `tofile` and endless loops ends with nothing done.

### 4.6 Seen on the way, still open

- The chats beside the builder may `Read`, `Glob` and `Grep` anywhere on the PC once a project is trusted (row 6).
- The page of the PC may name any file in the app's folder, the work folder and the videos (`App.may()`), except the files with keys (2k).
- The export of a finished video goes into any folder of this PC that the chat beside a video names.
- A film that is already being sent to a phone runs to its end when the phone is removed; everything else stops at once (5g).
- The phone's own count of wrong codes trusts what the relay says about who asks. A relay that lies gets fifteen tries, not five.

## 5. What is yours to build, in this order

| # | What | Needs | Size |
|---|---|---|---|
| 0 | What is left of rows 1, 6, 9, 11, 13, 14 of 4.1 | 4.5 for row 1 | 1 to 2 days, the sandbox 5 to 10 |
| 1 | Real accounts and sessions | A ready-made service (Supabase, Clerk; compared in `making the real app.md`), a small server with a database. Fill `signIn` and `account()`; a list of devices with "remove"; one account, several PCs | 4 to 6 days |
| 2 | HTTPS everywhere | A domain, a certificate for `*.relay...`. A home PC gets no normal certificate easily: send home traffic through the relay too, or let the store app pin the PC's own certificate when pairing | 2 to 5 days |
| 3 | The relay on a real host | A small server, Caddy before it (`relay/README.md`). A token per PC and per user from step 1; limits on bytes, requests, connections; watching; then encryption between phone and PC (row 8) | 4 days, encryption 4 to 8 more |
| 4 | Push | `cryptography`, a VAPID key kept safe and saved; for store apps also Google's and Apple's services. Titles hold real questions: ask the owner if they may stand on a lock screen | 2 to 3 days |
| 5 | The model provider behind an interface | Part 3. API keys only on your server: PCs call your server, which calls the maker. Do this BEFORE billing: it is the only honest place to count | 6 to 12 days |
| 6 | Billing and credits | Stripe or alike, a ledger on the server that only grows, a check before each agent starts, the limits of row 13. Credits sold inside a store app must use the store's payment (see the research) | 5 to 10 days |
| 7 | Backups | Your database and the push key daily, and one restore tried. The videos lie on the user's PC: ask the owner whether the product should save them | 1 to 2 days |
| 8 | Logs without personal content | The diary keeps ids, times, states and credits; texts only if the user switches it on; deleted after 30 days. `Desk.KEEP` is already such a list. `desk.py` reads the diary: change both together | 2 days |
| 9 | Deleting an account and its data | A button in the app and a web page (both stores ask for it): account, devices, push addresses, relay ids, files on servers. Bills stay as the law asks. Say clearly what stays on the PC | 2 to 3 days |
| 10 | Store apps, Android first | The Android tools and their licence, `phone/android/build.mjs`, a real phone; join the app to a PC (it has no `boot.js`, and Android blocks plain http); uploads with the screen off. A new personal Google account needs 12 testers for 14 days: start that wait early. Then iPhone: $99 a year and a rented Mac | Android 5 to 8 days, iPhone 4 to 6, plus waiting |

An installer with updates for the PC app is missing too. It is on nobody's list, and customers cannot start without it.
The checks replace the agents by stand-ins (`FLOW_STAND_IN`), so you can work on all of this without spending credits.

## 6. What not to change without asking the owner

- **The logic:** projects, agents, resources, gates. An agent links to resources, never to another agent. A gate stops the
  work until his yes. A yes belongs to one version.
- **Notes:** a note goes to the agent that made the thing, in his exact words, with its reach (this video, this kind,
  always) and his reason. The usual reach is this video. Nothing turns one remark into a rule for everything.
- **Nothing asks before it spends**, except the credit warning and the ceiling. If billing needs another stop, ask him.
- **Money on screen is credits** (1000 = 1 dollar), never dollars (`skills_ui.nomoney_deep`).
- **The words on screen.** Plain and short; no tips, explanations or praise. A refusal is one plain sentence, and the pages
  show the server's text as it is, so your error texts are part of the design.
- **The look:** the phone is dark only, with its four places (Profile, the assistant, Notifications, Projects). The PC's left bar has the same places.
- **Sound:** no code makes a voice, music or a sound by itself. Voices come only from the voice service.
- **Private things:** his recordings never leave the PC. If a design needs a copy on a server (uploads while the PC is
  off, for example), that is his decision. The code lies in a GitHub repository; whether it is private: not confirmed. Check it.

He is not a programmer. Show him results as pictures, ask one question at a time, and say what a choice costs.
