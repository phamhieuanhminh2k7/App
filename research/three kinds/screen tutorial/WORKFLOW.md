# The screen tutorial: the workflow (23 December 2026)

Made with the skill `workflow-builder`, on paper: no program was opened or driven, nothing was recorded, no agent of
the app ran. Three helpers (Sonnet) answered as the makers of the components; they did not see each other's answers
(`work\cards A.md`, `B`, `C`). The tables of sections 2, 3, 4 and 11 are made by `work\flow.py` from one list, which
also checks that every thing has a maker and a reader and that nothing waits for itself.

**How sure this is.** The study of this kind is `BREAKDOWN.md` beside this file. **It watched no video**, and it reached
me only after the helpers had answered (it had been saved in a second folder with the same-looking name). So the helpers
worked from a description written from general knowledge and advice pages. I then held the study against the drawing:
its working rules fit (words before the screen is edited, short separate parts, show how to undo, few zooms).
Everything said here about the LOOK is unverified until somebody watches real ones.

**What is special here.** The footage does not exist and is not drawn: a real program has to be used, on his PC. So
the heart is one agent that finds a way that really works, and one tool that repeats it exactly while filming.

## 1. The finished video
UNVERIFIED, nobody has watched one for this. "How to do X in program Y", lying (16:9), 60 to 120 seconds, 5 to 9
steps. (The two popular ones in the study are about three and a half minutes, so ours is shorter than those.)
First the problem or the finished result, with one line that says what you will be able to do. Then the steps: where to
look, the action, what changed. Waits are skipped, and you can see that they were. At the end the result again, and how
to undo it or the usual mistake.
Layers from the bottom up: the program's window, tidy, with large text and nothing private; a calm pointer with a ring
at the click; a few zooms to what is too small to read; a box on the one thing to look at; the captions with the exact
names of the buttons and a small step number; a voice, or none. It must work with no sound at all.

## 2. Components
| Component | What it is | Made by | Today |
|---|---|---|---|
| The task | one sentence: what the viewer shall be able to do, and in which program | the user gives it | exists |
| His own file | a file of his to work on, if the task needs his kind of content; may be empty, then one is made up | the user gives it | exists: a given file |
| Never show | names, addresses, folders and words that may not be seen; may be empty, then a fixed list of kinds is used | the user gives it | exists as a text; keeping it from video to video: missing |
| House look | voice or silent, language, picture size, size of the program's text, zoom strength, the drawn pointer, lettering, the places on the screen, reading speed; given once and kept | the user gives it | missing: nothing is kept from video to video |
| Stage sheet | the program as it is on this PC: version, language, window place and size, what is switched off, which controls can be found by name; with one picture | Stage set-up | missing: a link to other programs |
| Promise | who watches, what he can do at the end, one picture that proves it, what is left out | Pathfinder | not checked |
| Proven route | the steps really tried in this version: the exact name of each control, what the screen shows after it, how long it waits, how to undo it | Pathfinder | missing: a link to other programs |
| Start state | the practice file, and how program, file and settings are put back to the beginning | Pathfinder | missing: a link to other programs |
| Action list | the route as exact actions a machine can repeat: find, click, type, wait until something is seen; each with its number and step | Pathfinder | missing: a link to other programs |
| Takes | the screen filmed without the real pointer, one take per step, larger than the final picture; and the finished result standing still | Program driver | missing: a link to other programs |
| Action log | on the clock of the takes: when each click and key fell, the path of the pointer, the place and size of the thing clicked AND of what changed after it, when the screen came to rest | Program driver | missing |
| Step pictures | per step the screen before and after | Program driver | missing: pictures are not a kind of resource |
| Text on the screen | every word that can be read in every changed picture of the takes, with its place and second, read by a tool on this PC | Program driver | missing |
| Private finds | each private thing seen: place, seconds, and cover it or film again; and what could not be judged | Privacy guard | not checked |
| Lines (gate) | per step the caption, the spoken sentence if there is a voice, and the word on which the action falls; shown to him under the pictures of its step | Explainer | partly: the text exists; pictures beside it are missing |
| Focus orders | per step in words: what to look at, near or wide, box or not, which keys to show, which wait to skip, what must stay in sight | Explainer | not checked |
| Voice | one sound per line; empty when the video is silent | Line timer | exists: a voice from a service |
| Line times | how long each line stands and when its action word falls: from the voice, or from reading time when silent | Line timer | exists for a voice; from reading time: missing |
| Cut | the takes in order, waits skipped with a small mark, a picture held where the line is longer than the action | Cutter | partly: laying and cutting by seconds exists; from a log: missing |
| Time table | from the second in a take to the second in the video, per step | Cutter | missing |
| Zooms and marks | zooms, boxes, the drawn pointer and its ring, shown keys, covers over private things | Screen editor | partly: camera moves and drawn shapes exist; tied to a log: missing |
| Captions | the lines and step numbers on the picture, clear of what matters | Screen editor | exists from word times; from line times: not checked |
| Draft video | everything in one file, as it would go out | Render | exists: export |
| Check pictures | pictures of the draft before, at and after every action, in order, as small as on a phone | Render | partly: a look at any moment exists; the sheet is missing |
| Measured faults | what code can say: a name in a caption that differs from the program's name, a caption over a marked place, text too small, a line too short to read, black or frozen stretches | Render | partly: a check that nothing lies over another thing exists |
| Findings | per step: could a newcomer do it, where he got stuck, the picture that shows it, whose fault it is; and what could not be judged | First-time viewer | exists: a reviewer that sends back |
| Final video (gate) | the draft that passed, with a note of the program's version and of what nobody could check | Render | exists: export |

## 3. Agents
Ten: five think, five are tools.

| Agent | Kind | Its works in order: reads -> gives |
|---|---|---|
| Stage set-up | tool (code) | 1. open the program in its own clean place; set window and text size, switch messages off; say what is there: The task, House look -> Stage sheet |
| Pathfinder | one model, Opus 5.6 | 1. say what the viewer can do at the end: The task, His own file, Stage sheet -> Promise<br>2. find the way by trying it; make the practice file and the way back to the start: Promise, Stage sheet, His own file -> Proven route, Start state<br>3. write the way down for the machine: Proven route, Start state, Stage sheet -> Action list |
| Program driver | tool (code) | 1. go back to the start and run all actions, filming; log every click and change; read all text on the pictures: Action list, Start state, Stage sheet, House look -> Takes, Action log, Step pictures, Text on the screen |
| Explainer | one model, Opus 5.6 | 1. write the line of each step; say what to look at: Promise, Proven route, Step pictures, House look -> Lines, Focus orders |
| Privacy guard | one model, Sonnet 5.6, a reviewer that sends back | 1. find what is private: Text on the screen, Step pictures, Never show, Start state -> Private finds |
| Line timer | tool (code) | 1. speak the lines, or count their reading time: Lines, House look (after the yes to Lines) -> Voice, Line times |
| Cutter | tool (code) | 1. join the takes, skip the waits, hold where the line is longer: Takes, Action log, Line times, Focus orders -> Cut, Time table |
| Screen editor | one model, Opus 5.6 | 1. zooms, marks, pointer, covers: Cut, Time table, Focus orders, Action log, Step pictures, Private finds, House look -> Zooms and marks<br>2. lay the captions where nothing is covered: Lines, Line times, Time table, Zooms and marks, Action log, House look -> Captions |
| Render | tool (code) | 1. join everything into one file; take the check pictures; measure what code can measure: Cut, Zooms and marks, Captions, Voice, Lines, Action log -> Draft video, Check pictures, Measured faults<br>2. hand out the draft that passed: Draft video, Findings, Stage sheet -> Final video |
| First-time viewer | one model, Opus 5.6, a reviewer that sends back | 1. try to follow it from the pictures alone, never having seen the route: Promise, Check pictures, Measured faults -> Findings |

**Why these and not more.** Each with the dearer way that was not taken.
- **Pathfinder** holds the promise, the way and the machine's list. All three come from trying the program. Not taken:
  a separate writer of the action list, who would have to learn the program a second time.
- **Program driver** films while it proves. The first run that goes through from a clean start IS the recording. Not
  taken: a rehearsal, then his approval, then a second run. That borrows the PC twice.
- **Explainer** writes the lines and says what to look at. "Click Save, top right" and "go near to Save" are one
  thought. Not taken: a second agent for the zooms, who would have to guess what the line means.
- **Privacy guard** is apart: it asks "whose name is this?", not "is this clear?". It works while the Explainer
  works, so it costs no waiting.
- **Screen editor** makes zooms, marks, covers and captions. They all fight for the same free space. Not taken: two
  agents and a log between them; a video of 90 seconds is too small for that.
- **First-time viewer** never gets the route, the actions or the log. If it knew the way it would not notice a missing
  step. Not taken: letting it follow the captions in the real program. That is the strongest test there is, but it
  borrows the PC again. Worth adding later.
- **Tools** do what needs no thinking: setting the stage, repeating the actions, timing, cutting, joining.

## 4. Connections
| From | To | Kind | What passes | | Why |
|---|---|---|---|---|---|
| the user | Stage set-up | the user gives, at the start | The task | must have | it names the program |
| the user | Stage set-up | kept from video to video | House look | must have | the text of the program must be large enough before the way is searched: another size moves the menus |
| the user | Pathfinder | the user gives, at the start | The task | must have | the only thing he must give |
| the user | Pathfinder | the user gives, asked without waiting | His own file | better with | without it a made-up practice file; it is always worked on as a copy |
| Stage set-up | Pathfinder | needs a look first (into the running program) | Stage sheet | must have | the names and places of this version, not remembered ones; it borrows the PC |
| Pathfinder | Pathfinder | gives (its own earlier work) | Promise | must have | the picture that proves the result says when the way is found |
| Pathfinder | Pathfinder | gives (its own earlier work) | Proven route | must have | the machine repeats what was tried |
| Pathfinder | Pathfinder | gives (its own earlier work) | Start state | must have | every run begins from the same start |
| Pathfinder | Program driver | gives | Action list | must have | the clean run is both the proof and the recording |
| Pathfinder | Program driver | gives | Start state | must have | a way that works only because of leftovers fails here |
| Stage set-up | Program driver | borrows the PC | Stage sheet | must have | same window, nobody else at mouse and keyboard |
| the user | Program driver | kept from video to video | House look | must have | size and pictures a second of the filming; the real pointer is left out |
| Pathfinder | Explainer | gives | Promise | must have | for whom, and what is left out |
| Pathfinder | Explainer | gives | Proven route | must have | the exact names; how to undo |
| Program driver | Explainer | needs a look first | Step pictures | must have | 'top right' may only be said if it is there |
| the user | Explainer | kept from video to video | House look | must have | voice or silent decides how much a line must carry |
| Program driver | Privacy guard | needs a look first (text read by a tool) | Text on the screen | must have | a name that flashes up between two pictures is found by code, not by eyes |
| Program driver | Privacy guard | needs a look first | Step pictures | must have | faces and pictures are not text |
| the user | Privacy guard | the user gives, asked without waiting | Never show | better with | only he knows all that is private |
| Pathfinder | Privacy guard | gives | Start state | better with | names in the made-up practice file are allowed |
| Explainer | Line timer | stops for approval | Lines | must have | nothing is spoken or timed before his yes |
| the user | Line timer | kept from video to video | House look | must have | voice or silent, and the reading speed |
| Program driver | Cutter | gives | Takes | must have |  |
| Program driver | Cutter | gives | Action log | must have | when a wait really ended |
| Line timer | Cutter | tied to a word or event | Line times | must have | the picture waits for the line, never the other way round |
| Explainer | Cutter | gives | Focus orders | must have | which wait may be skipped |
| Cutter | Screen editor | gives | Cut | must have |  |
| Cutter | Screen editor | tied to a word or event | Time table | must have | a mark sits on its click also after the cut has moved |
| Explainer | Screen editor | gives | Focus orders | must have | what to look at |
| Program driver | Screen editor | gives | Action log | must have | the exact places; a caption must also clear a menu that opened |
| Program driver | Screen editor | needs a look first | Step pictures | must have | is the box really on the button |
| Privacy guard | Screen editor | gives | Private finds | must have | what to cover, for how long |
| the user | Screen editor | kept from video to video | House look | must have | one look over all videos |
| Explainer | Screen editor | gives | Lines | must have | copied, never typed again |
| Line timer | Screen editor | tied to a word or event | Line times | must have |  |
| Screen editor | Screen editor | gives (its own earlier work) | Zooms and marks | must have | what is in sight at each moment, and what is already covered |
| Cutter | Render | gives | Cut | must have |  |
| Screen editor | Render | gives | Zooms and marks | must have |  |
| Screen editor | Render | gives | Captions | must have |  |
| Line timer | Render | gives; pays a service (the voice) | Voice | better with | empty when silent |
| Explainer | Render | gives | Lines | must have | to hold the names against the program's names |
| Program driver | Render | gives | Action log | must have | the program's own names and the marked places |
| Render | Render | gives (its own earlier work) | Draft video | must have |  |
| First-time viewer | Render | waits for another agent | Findings | must have | nothing goes out while work is sent back |
| Stage set-up | Render | gives | Stage sheet | must have | the version the video is true for |
| Pathfinder | First-time viewer | gives | Promise | must have | who the newcomer is and what he should reach |
| Render | First-time viewer | needs a look first | Check pictures | must have | it cannot watch; it sees each action before, at and after |
| Render | First-time viewer | gives | Measured faults | must have | it sends the faults code found to their maker |
| Privacy guard | Pathfinder | sent back by a reviewer | faults, each with its step and its picture | must have | at most twice each, then it tells the user |
| First-time viewer | Pathfinder | sent back by a reviewer | faults, each with its step and its picture | must have | at most twice each, then it tells the user |
| First-time viewer | Explainer | sent back by a reviewer | faults, each with its step and its picture | must have | at most twice each, then it tells the user |
| First-time viewer | Screen editor | sent back by a reviewer | faults, each with its step and its picture | must have | at most twice each, then it tells the user |
| Program driver | Pathfinder | asks back | faults, each with its step and its picture | must have | the run stopped at a step: what was seen there; at most three times, then it tells the user |

**What the cards showed when laid side by side**
| What did not fit | What was done |
|---|---|
| The way needs a clean stage; the clean stage needs to know the way | split: first window, text size and quiet (Stage set-up); then practice file and way back (Pathfinder) |
| The recording wants to know how long the lines are; the lines want the pictures of the recording | the actions run at their own pace; the Cutter holds the picture while the line is read |
| Four makers need the place of what CHANGED after a click; a click list gives only the button | the Action log must hold both |
| Nobody decided: film the real pointer, or draw it? | one rule in the House look: leave it out, draw it from the log |
| Large text for a phone, and a picture large enough to zoom into | both sizes stand in the House look, set before the way is searched |
| One helper makes up a practice file when he gives none, another stops | one rule: make one up; work only on a copy |
| Two makers need the finished result standing still; nobody films it | the Program driver films it as an extra take |

All parts added here are tools (stage sheet, text on the screen, time table, measured faults). None thinks, so no second
round of cards was needed.

## 5. The order
1. Stage set-up opens the program in its clean place. **From here the PC is borrowed.**
2. The Pathfinder says the promise, finds the way, writes the action list.
3. The Program driver goes back to the start and runs it all, filming. **From here the PC is free again.**
4. Side by side: the Explainer writes the lines; the Privacy guard looks for private things.
5. **He reads the lines under the pictures of their steps.**
6. The Line timer times the lines, the Cutter cuts, the Screen editor lays zooms, marks, covers and captions.
7. Render makes the draft. The First-time viewer tries to follow it. Work may go back twice.
8. **He watches the final video.**

## 6. Gates
| What he approves | Where | What a wrong yes costs |
|---|---|---|
| **The lines**, each under the pictures of its step | after the recording, before voice, cut and zooms | wrong words: timing, cut and captions again, PC free. Wrong way: the Pathfinder and the filming again, by the helpers' guess 20 to 80 minutes with the PC borrowed |
| **The final video** | at the end | nothing more is made. The only moment movement (and a voice) is judged at all |

No gate on the way itself or on the action list: he cannot judge a list of clicks by reading. Under its pictures he can.
The price: the first filming happens before he has seen anything.

## 7. What the user is asked
| The question | When | What it saves | Assumed without an answer |
|---|---|---|---|
| The task, in one sentence | at the start | everything hangs on it | nothing starts |
| "May I have mouse and keyboard now? About how long I need: ..." | in the middle, before step 1; the work waits | spoiled takes, a collision with him | no: it waits |
| "Pictures of the screen go to the model. All right for this program?" | once for the project | a private thing leaving the PC | no: it waits |
| "Do you have a file to use?" | without waiting | a practice file unlike his own | a made-up one |
| "What may never be seen?" | without waiting | a leak, a new recording | all names, addresses, folders, keys, recent files, messages |

Never without his yes in the middle of the work: signing in, buying, sending, deleting, installing.
Kept in the House look, not asked per video: voice or silent (silent if unsaid: two helpers assumed it), language, zoom strength
(few), "sped up" mark, picture size.

## 8. Missing parts
| Part | What it must do | Kind | Size |
|---|---|---|---|
| **The link to programs** (Stage set-up, Program driver, and the Pathfinder's hands) | open a program; list its controls by name with their places; click, type, wait until something is seen; a key that stops everything; put program and file back to the start | tools | large |
| **Filming with a log** | film one window at full size without the pointer; on the same clock write every action, the place of the control, the area that changed, when the screen came to rest | tool | medium |
| **Zooms and marks from the log** | turn "go near to Save" and the log into camera moves, boxes, a drawn pointer, rings, shown keys and covers | tool in the Screen editor's hand | medium |
| **Cutter and time table** | skip waits, hold pictures, give for every take second its video second | code | small |
| **Text on the screen** | read every changed picture on this PC, with places | tool | small |
| **Line times from reading time** | seconds per line from its length, with a floor | code | small |
| **Check pictures and measured faults** | the sheet of phone-sized pictures; the comparisons of names, places, sizes | code | small |
| **Pictures as a thing** | step pictures as a resource; lines shown under them at the gate | the app's logic | medium |
| **House look kept from video to video** | given once, read by every video | the app's logic | small |
| **Help pages** | the Pathfinder reads the program's own help when it is stuck | web reading | small |
| **A model that watches the moving film** | restless zooms, jumps | outside model | not decided |

## 9. The walk
One video, "show how to export a drawing as a picture", with three things wrong: **(a)** he names a button that has
another name in this version; **(b)** his own file has a client's name in it; **(c)** during the filming the program
shows a "what is new" window.

| Step | What happens | Holds? |
|---|---|---|
| Stage set-up | version, language, window; one control is only an icon without a name | yes; it writes "no name" in the sheet |
| Pathfinder, promise | "a picture file lies in the folder and opens" | yes |
| Pathfinder, way | the button he named is not there; it finds the new one by looking | flaw (a): the program's name wins. **Changed the drawing: the way is found before any word is written** |
| Pathfinder, start | works on a copy of his file; the client's name stays in it | the fault goes on |
| Program driver | stops at step 3: the "what is new" window is in the way | flaw (c). **Broke: no tool could hand work back.** Now it asks back to the Pathfinder, which closes the window as part of the start state. The run begins again |
| Privacy guard | finds the client's name in the window's title, in every take | flaw (b): it sends back to the Pathfinder (rename the copy), because a cover over the title in every picture is worse. New filming |
| Explainer | the button without a name cannot be written | **broke:** the line says "the arrow at the top", and the focus order asks for a box on it |
| Gate | he changes two lines | only words: the takes stay |
| Line timer, Cutter | one line is longer than its action | the picture is held |
| Screen editor | the caption would lie on the open menu | it knows the menu's place from the log and moves the caption. **This is why the log holds what changed** |
| First-time viewer | "Step 4: which folder? It is not said." | sent back to the Explainer. New line, new times, its caption, the draft |
| Final | goes out with the program's version, and "movement was not checked" | yes |

**The changes**
| Change | Made again | Kept |
|---|---|---|
| He changes a line late | that line's time, its hold, its captions, the draft | way, takes, log; marks slide by the time table |
| He changes a step late | the way from that step on, the filming, the lines of that step and its neighbours, everything after | stage, promise, lines of the other steps. A step changes what follows, so filming starts at the beginning again |
| One take is refused | the whole run (each step starts where the last one ended); the new take is laid in | the other takes, if the screens match |
| The program or the PC is not free for an hour | nothing; steps 1 to 3 wait | after step 3 nobody notices |
| The voice service is down | nothing; the video can go on silent | everything |
| He gives nothing where asked | nothing, but without his yes the PC is not driven | the assumptions of section 7 |
| The First-time viewer sends back twice | that step, twice | then it stays and he is told |
| The program gets a new version later | a new run of the old action list shows where it breaks | everything, if nothing on the screen moved |

## 10. New kinds of connection, and what the logic could not say
- **Borrows the PC.** Three agents need the one mouse and keyboard, and so does he. Not a thing that is read or given:
  a place only one can hold. The drawing cannot say "from here to there the PC is taken".
- **Must not see.** The First-time viewer is worth something only because it never got the route. The drawing can leave
  a line out, but it cannot say "never draw this line".
- **A tool asks back.** The Program driver finds that an order cannot be filled. The data has no field for it (section
  11 does not show it); it stands only in the table of section 4.
- **The proof is the product.** The run that shows the way works is also the footage.
- **The logic could not say** that one step is followed through way, action, take, line, focus, cut and caption (rows
  that live alone); nor that a voice may be empty.

## 11. The workflow as data
```json
{"resources": [{"id": "task", "name": "The task", "type": "variable", "kind": "text", "gate": false}, {"id": "own_file", "name": "His own file", "type": "variable", "kind": "text", "gate": false}, {"id": "never_show", "name": "Never show", "type": "variable", "kind": "text", "gate": false}, {"id": "house_look", "name": "House look", "type": "variable", "kind": "text", "gate": false}, {"id": "stage", "name": "Stage sheet", "type": "made", "kind": "text", "gate": false}, {"id": "promise", "name": "Promise", "type": "made", "kind": "text", "gate": false}, {"id": "route", "name": "Proven route", "type": "made", "kind": "list", "gate": false}, {"id": "start_state", "name": "Start state", "type": "made", "kind": "text", "gate": false}, {"id": "actions", "name": "Action list", "type": "made", "kind": "list", "gate": false}, {"id": "takes", "name": "Takes", "type": "made", "kind": "video", "gate": false}, {"id": "action_log", "name": "Action log", "type": "made", "kind": "list", "gate": false}, {"id": "step_pictures", "name": "Step pictures", "type": "made", "kind": "list", "gate": false}, {"id": "seen_text", "name": "Text on the screen", "type": "made", "kind": "list", "gate": false}, {"id": "private_finds", "name": "Private finds", "type": "made", "kind": "list", "gate": false}, {"id": "lines", "name": "Lines", "type": "made", "kind": "text", "gate": true}, {"id": "focus", "name": "Focus orders", "type": "made", "kind": "list", "gate": false}, {"id": "voice", "name": "Voice", "type": "made", "kind": "sound", "gate": false}, {"id": "line_times", "name": "Line times", "type": "made", "kind": "list", "gate": false}, {"id": "cut", "name": "Cut", "type": "made", "kind": "change", "gate": false}, {"id": "time_table", "name": "Time table", "type": "made", "kind": "list", "gate": false}, {"id": "near_moves", "name": "Zooms and marks", "type": "made", "kind": "change", "gate": false}, {"id": "captions", "name": "Captions", "type": "made", "kind": "change", "gate": false}, {"id": "draft", "name": "Draft video", "type": "made", "kind": "video", "gate": false}, {"id": "check_pictures", "name": "Check pictures", "type": "made", "kind": "list", "gate": false}, {"id": "measures", "name": "Measured faults", "type": "made", "kind": "list", "gate": false}, {"id": "findings", "name": "Findings", "type": "made", "kind": "list", "gate": false}, {"id": "final", "name": "Final video", "type": "made", "kind": "video", "gate": true}], "agents": [{"id": "stagehand", "name": "Stage set-up", "kind": "tool", "reads": ["task", "house_look"], "steps": [{"works": ["open the program in its own clean place", "set window and text size, switch messages off", "say what is there"], "gives": ["stage"], "after": null}]}, {"id": "pathfinder", "name": "Pathfinder", "kind": "one", "model": "opus", "reads": ["task", "own_file", "stage"], "steps": [{"works": ["say what the viewer can do at the end"], "gives": ["promise"], "after": null}, {"works": ["find the way by trying it", "make the practice file and the way back to the start"], "gives": ["route", "start_state"], "after": null, "reads": ["promise", "stage", "own_file"]}, {"works": ["write the way down for the machine"], "gives": ["actions"], "after": null, "reads": ["route", "start_state", "stage"]}]}, {"id": "driver", "name": "Program driver", "kind": "tool", "reads": ["actions", "start_state", "stage", "house_look"], "steps": [{"works": ["go back to the start and run all actions, filming", "log every click and change", "read all text on the pictures"], "gives": ["takes", "action_log", "step_pictures", "seen_text"], "after": null}]}, {"id": "explainer", "name": "Explainer", "kind": "one", "model": "opus", "reads": ["promise", "route", "step_pictures", "house_look"], "steps": [{"works": ["write the line of each step", "say what to look at"], "gives": ["lines", "focus"], "after": null}]}, {"id": "guard", "name": "Privacy guard", "kind": "one", "model": "sonnet", "reads": ["seen_text", "step_pictures", "never_show", "start_state"], "steps": [{"works": ["find what is private"], "gives": ["private_finds"], "after": null}], "finds": "send_back", "back": ["pathfinder"]}, {"id": "timer", "name": "Line timer", "kind": "tool", "reads": ["lines", "house_look"], "steps": [{"works": ["speak the lines, or count their reading time"], "gives": ["voice", "line_times"], "after": "lines"}]}, {"id": "cutter", "name": "Cutter", "kind": "tool", "reads": ["takes", "action_log", "line_times", "focus"], "steps": [{"works": ["join the takes, skip the waits, hold where the line is longer"], "gives": ["cut", "time_table"], "after": null}]}, {"id": "editor", "name": "Screen editor", "kind": "one", "model": "opus", "reads": ["cut", "time_table", "focus", "action_log", "step_pictures", "private_finds", "house_look"], "steps": [{"works": ["zooms, marks, pointer, covers"], "gives": ["near_moves"], "after": null}, {"works": ["lay the captions where nothing is covered"], "gives": ["captions"], "after": null, "reads": ["lines", "line_times", "time_table", "near_moves", "action_log", "house_look"]}]}, {"id": "render", "name": "Render", "kind": "tool", "reads": ["cut", "near_moves", "captions", "voice", "lines", "action_log"], "steps": [{"works": ["join everything into one file", "take the check pictures", "measure what code can measure"], "gives": ["draft", "check_pictures", "measures"], "after": null}, {"works": ["hand out the draft that passed"], "gives": ["final"], "after": null, "reads": ["draft", "findings", "stage"]}]}, {"id": "newcomer", "name": "First-time viewer", "kind": "one", "model": "opus", "reads": ["promise", "check_pictures", "measures"], "steps": [{"works": ["try to follow it from the pictures alone, never having seen the route"], "gives": ["findings"], "after": null}], "finds": "send_back", "back": ["pathfinder", "explainer", "editor"]}]}
```

## 12. A first real run on this PC
Claude models only, Windows, no voice service, no sound made by anybody.

**What I looked at on this PC** (lists only, nothing opened): the screen is 2560 x 1440 at 150 percent, so programs
already have large text. ffmpeg 9.1 is there and lists two ways of filming the screen. LibreOffice, Blender and OBS are
NOT installed. Python has numpy, Pillow and faster-whisper, but nothing that drives programs.

**First subject: the Windows Calculator, "how many days are there between two dates"** (its date calculation). Why:
- it comes with Windows: no account, no payment, no file to lose, nothing private in it;
- its buttons should have names a program can find (a guess: to be checked first);
- it is short, about 5 steps, and the result is one number that code can check;
- the calendar that opens out of the window is a fair test for zooms and captions.

Second subject, harder: **Paint** (its drawing area has no named parts; a practice file and an undo are needed). Not first:
**Notepad**, because it can open again with his last notes in it.

**Which agents can work as they are** (a skill text each, no new code): Explainer, Privacy guard, First-time viewer.
They read text and single pictures. The Pathfinder needs the hands first; the Screen editor needs the zoom part. Models:
Opus 5.6 for Pathfinder, Explainer, Screen editor and First-time viewer; Sonnet 5.6 for the Privacy guard.

**What must be written first, in this order.** Sizes are my guess, for this one test, not for the app.
| Code | For the test it is enough that it can | Size |
|---|---|---|
| 1. Hands | find a control by name, click, type, wait, take a picture, stop on a key. Windows has a built-in way to ask programs for their controls (UI Automation), so perhaps nothing must be installed; not tried | medium, about 200 lines |
| 2. Filming with the log | start ffmpeg on the window without the pointer, one clock, places in picture points (mind the 150 percent), the changed area by comparing pictures | medium, about 200 lines |
| 3. Reading time and Cutter | seconds per caption, skip, hold, time table | small, about 100 lines |
| 4. Zooms, pointer, ring, box, captions | drawn from log and focus orders with Pillow and ffmpeg, outside the app's editor | medium, about 250 lines |
| 5. Check pictures and measures | the sheet, the name comparison, caption over a marked place | small, about 100 lines |
| 6. Text on the screen | Windows has a text reader built in; not tried. For the Calculator the Guard's eyes are enough | small, can wait |

Not needed for the test: the voice, his own file, the gate inside the app (he can be shown the sheet as a picture).

**The finished test video:** 1920 x 1080, 30 pictures a second, about 45 to 60 seconds, **silent, with captions** that
carry everything. Opening: the result and one line. Five steps with number, drawn pointer, two or three zooms. End: the
result again. Silent is a fair test, because the kind must work without sound.

**Passed when:** the action list runs twice from a clean start with the same result; every box sits on its button; the
First-time viewer names every step rightly from the pictures; the number is the right one.

**Before it starts he must say yes to:** the PC being driven for that time (nobody at the mouse, and no game open: the
anti-cheat Riot Vanguard is installed and may dislike a program that moves the mouse); and pictures of the Calculator
going to Claude. Messages of Discord and Zalo must be switched off for that time, or they land in the picture.