# A data story: the workflow (23 December 2026)

Made with the skill `workflow-builder`, on paper: no agent of the app ran, no number was fetched, nothing was drawn.
The kind was taken apart in `BREAKDOWN.md` beside this file. Three helpers (Sonnet) answered as the makers of the
components, one card each (`work/cards A.md`, `B`, `C`); they did not see each other's answers. A first film of this
kind was really made by hand tonight (`work/what it took.md`); its real faults are the test in section 9. The tables
of sections 2, 3, 4 and 11 are made by `work/flow.py` from one list, which also checks that every thing has a maker
and a reader and that nothing waits for itself.

**What is special here**
1. **One table is the truth, and many read it.** No agent ever types a number. A sentence holds a *place* for a
   number, and code fills it from the table.
2. **Two good sources can disagree.** So each strong word ("level", "caught up") is tried on both.
3. **A picture can lie while every number is right.** Code cannot see all of that. So one agent looks at the pictures
   first and is told the truth only afterwards.

## 1. The finished video
40 to 90 seconds, upright, silent for now. A calm dark ground. One chart that stays from its first moment to the end:
lines, bars or bubbles, two to about eight things, each with one colour that never changes. A large year runs. The
chart moves with it, stops at three to five years where there is something to say, and runs again. At each stop:
one mark (a bracket, a box, a ring, the rest dimmed), the values beside the dots, one large headline of two to six
words, one small line under it. First comes the surprise in one sentence, then what the picture means, then time
runs. The last picture is held long, with the source and what the viewer must know about the numbers.

## 2. Components
| Component | What it is | Made by | Today |
|---|---|---|---|
| The topic | what the video is about, in his words: a subject, a question or a claim | the user gives it | exists |
| His own table | numbers he brings himself, with where they come from; often there is none | the user gives it | missing: a table is not a kind of resource |
| House look | picture shape and size, pictures a second, letters, colours, zones of the screen, smallest text, reading speed, usual length, language; given once and kept | the user gives it | missing: nothing is kept from video to video |
| The question | the one question the film answers: which things, which measure, which years; two other questions kept beneath it | Source reader | missing: needs the web |
| Source notes | one sheet per source: maker, exact page and series, what is measured, estimates and forecasts, warnings, licence, credit line; one is marked THE source | Source reader | missing: needs the web |
| Number table | every number of the question from THE source, all years, not rounded: a row name, thing, year, value, unit, measured or estimate or forecast. The one truth | Number fetcher | missing: a table is not a kind of resource |
| Differences | the second source beside the first, row by row; and what code can see in the table: holes, odd jumps, places where the order changes, and whether both sources agree there | Number fetcher | missing |
| Limits | what must stand on the screen, what must not be claimed, which years are doubtful; each tied to things and years | Source reader | not checked |
| Finding | the one thing to notice, and 3 to 5 moments with their table rows; for each strong word (level, caught up) its rule in numbers | Storyteller | not checked |
| Beats | 4 to 8 pieces: seconds, from which year to which, what to point at, headline and small line; every number is a place to be filled from the table | Storyteller | partly: text with seconds exists, places for numbers do not |
| Story sheet (gate) | the beats as the viewer will read them, numbers filled in by code, each with its row; seconds and reading time; the source line | Number check | missing |
| Chart plan | settings, no code: kind of chart, where the scale starts, colour per thing, how time moves, when values show, the marks per beat (box, bracket, ring, dimming), notes the picture needs | Chart designer | missing |
| Stills | single pictures: each beat at rest, each movement in its middle, first and last, and wherever the log finds things close together | Draw | missing: pictures are not a kind of resource |
| Screen log | for every picture of the film: each word, number, dot and bar, where it is, what it claims, its table row, and which agent ordered it | Draw | missing |
| Number report | every shown number, place and strong word held against the table: right, wrong, or could not be checked; things that lie over each other | Number check | missing |
| First reading | what somebody believes who has seen only the pictures and was told nothing | First viewer | not checked |
| Picture review | each gap between what a viewer believes and what the numbers say; what cannot be read; whose it is; what could not be judged | First viewer | exists: a reviewer that sends back |
| Final video (gate) | all pictures in one file, silent; length, size and number of pictures checked by code | Draw | missing here: the app exports footage, not drawn charts |

## 3. Agents
Seven boxes: four think, three are tools.

| Agent | Kind | Its works in order: reads -> gives |
|---|---|---|
| Source reader | one model, Opus 5.6 | 1. choose the question the numbers can answer; find two sources and read what they say about themselves: The topic, His own table, House look -> The question, Source notes<br>2. say what must be shown and what must not be claimed: The question, Source notes, Number table, Differences -> Limits |
| Number fetcher | tool (code) | 1. fetch both sources, change nothing; lay them side by side, mark holes, jumps and changes of order: The question, Source notes, His own table -> Number table, Differences |
| Storyteller | one model, Opus 5.6 | 1. find the one thing to notice and its moments: The question, Number table, Differences, Limits, Source notes -> Finding<br>2. cut the film into beats; write the headlines, with places for the numbers: Finding, Limits, Source notes, House look -> Beats |
| Number check | tool (code), a reviewer that sends back | 1. fill the numbers in; test every strong word by its rule, in both sources; test the reading time: Beats, Finding, Number table, Differences, Limits, House look, Source notes -> Story sheet<br>2. hold every picture of the film against the table; find what lies over something else: Screen log, Number table, Finding, Limits, Chart plan, House look -> Number report |
| Chart designer | one model, Sonnet 5.6 | 1. choose the chart, its scale, colours and movement; choose what is pointed at, and when: Story sheet, Finding, Number table, Limits, House look -> Chart plan |
| Draw | tool (code) | 1. work out every picture and log what is on it; draw the stills: Story sheet, Chart plan, Number table, House look -> Stills, Screen log<br>2. draw all pictures into one film: Story sheet, Chart plan, Number table, House look, Number report, Picture review -> Final video |
| First viewer | one model, Opus 5.6, a reviewer that sends back | 1. look at the pictures only and say what they tell: Stills -> First reading<br>2. compare that with what the numbers say; name what misleads, is covered or cannot be read: First reading, Stills, Finding, Limits, Story sheet, Chart plan, Number report -> Picture review |

**Why these, and the dearer way not taken**
- **Source reader** chooses the question, reads the sources and says the limits: all of it is reading what makers of
  numbers say. The dearer way: a finder, a reader and a doubter, who would each read the same pages again.
- **Number fetcher** is code. A model that copies sixty numbers makes a mistake sooner or later, and nobody sees it.
- **Storyteller** holds the whole: finding, seconds and headlines are one thought, and "say this instead" lands in one
  place. When chart, story and seconds disagree, it decides. The dearer way: a separate writer who waits for the beats.
- **Chart designer** is apart, because it is another kind of thinking (scale, colour, what to point at) and another
  kind of note ("I cannot read this"). It writes settings, not code. The dearer way: it writes a new program for every
  film, as was done tonight. Then every film has new mistakes, and nobody can trust the log of what is on the screen.
- **Number check** is one tool used twice: on the words before he reads them, and on every picture before the film.
  Code does it, because it can check all 1200 pictures; a model would look at ten.
- **First viewer** is apart from all makers. It compares one thing (what the pictures make you believe) with one other
  (what the numbers say). It must not know the answer first, or it sees what it expects.
- **Not there**: a sound or voice agent (nobody makes sound now); a separate agent for pointing (it is part of the
  chart); a separate director (the Storyteller is that).

## 4. Connections
| From | To | Kind | What passes | | Why |
|---|---|---|---|---|---|
| the user | Source reader | the user gives, at the start | The topic | must have | nothing can start without it |
| the user | Source reader | the user gives, asked without waiting | His own table | better with | if he has numbers, they are a source like any other and need their origin |
| the user | Source reader | kept from video to video | House look | better with | a short film carries fewer things and fewer years |
| Source reader | Source reader | gives (its own earlier work) | The question | must have | limits are limits of this question |
| Source reader | Source reader | gives (its own earlier work) | Source notes | must have | the warnings of the makers |
| Number fetcher | Source reader | needs a look first (into the numbers) | Number table | must have | holes and forecasts are seen only in the fetched table |
| Number fetcher | Source reader | needs a look first (into the numbers) | Differences | must have | code finds a jump, it takes reading to say why it is there |
| Source reader | Number fetcher | orders a look (which things, which years) | The question | must have | it fetches what is asked, for all years |
| Source reader | Number fetcher | gives | Source notes | must have | the exact address of each series |
| the user | Number fetcher | the user gives, asked without waiting | His own table | better with | read as it is, never typed again |
| Source reader | Storyteller | gives | The question | must have | what the film has to answer |
| Number fetcher | Storyteller | one truth, read by many | Number table | must have | the finding must be in the numbers |
| Number fetcher | Storyteller | gives | Differences | must have | a moment that holds in one source only is a weak moment |
| Source reader | Storyteller | gives | Limits | must have | what it may not claim, before it falls in love with it |
| Source reader | Storyteller | gives | Source notes | must have | the credit line and what the measure means |
| Storyteller | Storyteller | gives (its own earlier work) | Finding | must have | the beats carry the moments |
| the user | Storyteller | kept from video to video | House look | must have | length, reading speed, letters in a line |
| Storyteller | Number check | gives | Beats | must have | the sentences with their places for numbers |
| Storyteller | Number check | gives | Finding | must have | the rule behind each strong word |
| Number fetcher | Number check | one truth, read by many | Number table | must have | the only place a number may come from |
| Number fetcher | Number check | gives | Differences | must have | the same rule is tried on the second source |
| Source reader | Number check | gives | Limits | must have | what must be on the screen; doubtful years |
| the user | Number check | kept from video to video | House look | must have | reading speed, rounding, smallest text |
| Source reader | Number check | gives | Source notes | must have | the source line is copied, not typed |
| Draw | Number check | needs a look first (code looks at every picture) | Screen log | must have | the worst fault of tonight was in the middle of a movement |
| Chart designer | Number check | gives | Chart plan | must have | which place on the scale means which value |
| Number check | Chart designer | stops for approval | Story sheet | must have | no chart is planned for a story he does not want |
| Storyteller | Chart designer | gives | Finding | must have | the chart has to show this one thing |
| Number fetcher | Chart designer | one truth, read by many | Number table | must have | smallest and largest value, holes |
| Source reader | Chart designer | gives | Limits | must have | a doubtful year must look doubtful |
| the user | Chart designer | kept from video to video | House look | must have | colours, zones |
| Number check | Draw | stops for approval | Story sheet | must have | words with their numbers already in |
| Chart designer | Draw | gives | Chart plan | must have | every choice made, so code need not choose |
| Number fetcher | Draw | one truth, read by many | Number table | must have | dots and values come from here, never from a text |
| the user | Draw | kept from video to video | House look | must have | letters, colours, zones |
| Number check | Draw | waits for another agent | Number report | must have | no film while a number is wrong |
| First viewer | Draw | waits for another agent | Picture review | must have | no film while work is sent back |
| Draw | First viewer | needs a look first | Stills | must have | it cannot watch a film; it sees single pictures |
| First viewer | First viewer | gives (its own earlier work) | First reading | must have | written down before it is told anything: kept from it on purpose |
| Storyteller | First viewer | held back until it has looked | Finding | must have | what the viewer should have understood |
| Source reader | First viewer | held back until it has looked | Limits | must have | what the viewer must not believe |
| Number check | First viewer | held back until it has looked | Story sheet | must have | which picture belongs to which beat |
| Chart designer | First viewer | held back until it has looked | Chart plan | must have | scale and marks, to say what to change |
| Number check | First viewer | waits for another agent | Number report | must have | it need not check numbers; it looks only when they are right |
| Number check | Storyteller | sent back by code | faults, each with its second, its picture and its table row | must have | at most three rounds: a fault found by code is plain and cheap |
| Number check | Chart designer | sent back by code | faults, each with its second, its picture and its table row | must have | at most three rounds: a fault found by code is plain and cheap |
| First viewer | Source reader | sent back by a reviewer | faults, each with its second, its picture and its table row | must have | at most twice each, then it tells the user |
| First viewer | Storyteller | sent back by a reviewer | faults, each with its second, its picture and its table row | must have | at most twice each, then it tells the user |
| First viewer | Chart designer | sent back by a reviewer | faults, each with its second, its picture and its table row | must have | at most twice each, then it tells the user |

**Two needs that stood against each other in the cards, and how they were solved**
- The words need the chart plan (does the scale start at zero?), and the chart plan needs the words: a circle. The
  smallest thing was moved: a note *about the picture* ("this scale starts at 50") belongs to the chart plan, not to
  the words.
- Beats, words and the checks all needed a reading speed, and nobody gave one. It now stands in the house look, once.
  So do the smallest text, the rounding and the usual length.

## 5. The order
1. The Source reader chooses the question and two sources. The Number fetcher gets both and lays them side by side.
2. The Source reader reads the result and writes the limits.
3. The Storyteller finds the one thing to notice, then writes the beats with places for the numbers.
4. The Number check fills the places in and tests every strong word. Faults go straight back; he never sees them.
   **He reads the story sheet.**
5. After his yes: the Chart designer sets the chart. Draw works out every picture, logs it, and gives the stills.
6. Side by side: the Number check goes through the log; the First viewer looks at the stills and writes what they
   tell. Then the First viewer gets the truth and the number report, and compares.
7. When both find nothing more, Draw makes the film. **He watches it.**

Little runs side by side: each step needs the one before. Only the two sources (inside step 1) and the two checks
(step 6) do. That is cheap to accept: drawing a whole film by code took under half a minute tonight.

## 6. Gates
| What he approves | Where | What a wrong yes costs |
|---|---|---|
| **The story sheet**: the one thing to notice and 4 to 8 beats, each a headline and a small line with the real numbers. He can read it in a minute | before the chart is planned | the chart plan, the stills and both checks again: model work, no money, little time on the PC |
| **The final video** | at the end | nothing more is made. It is the only moment movement and pace are judged at all: no agent here can see them |

- **No gate on the question.** The hand-made film proposed one ("the owner picks one of three"). His own rule says:
  never ask him to pick the story or the angle. So the Source reader chooses, and the two others stand under the story
  sheet. If he wants another, he says so there; until then only cheap reading is lost.
- **No gate on the stills.** They are for the agents' eyes. The film costs less than a minute more than the stills, and
  the film shows him the one thing the stills cannot: movement.

## 7. What the user is asked
| The question | When | What it saves | Assumed without an answer |
|---|---|---|---|
| The topic | at the start | everything hangs on it | nothing starts |
| "Do you have your own numbers, and where are they from?" | without waiting | a search | none; open sources are used |
| "Must any country or thing be in it?" | without waiting | fetching and planning again | the fewest the finding needs |
| "The two sources tell a different story. Which one, or say both?" | in the middle, only when the finding itself changes | a wrong headline | THE source is used and named; no headline leans on the difference |

Asked once and kept in the house look: upright or wide, language, usual length (one helper assumed 40 to 60 seconds, the
brief allowed 30 to 180), smallest text, reading speed, where the films are posted, whether they earn money (this
decides which licences are allowed).
Rules that are not asked: a claim he gives is tested, not proved. Bars start at zero. A line's scale may start higher,
and then the screen says so. The film stops at the last measured year; a forecast is shown only if it is the story, and
then it looks different.

## 8. Missing parts
| Part | What it must do | Kind | Size |
|---|---|---|---|
| **The drawing kit** (Draw) | give the picture of any second from table, beats and settings; line chart first, then bars that race, then bubbles; year counter, stops, marks, labels that step aside; stills; the film | tool | large (lines only: medium) |
| **The screen log** (part of Draw) | write down everything that is on every picture, where, with its table row and the agent that ordered it | code inside the kit | medium |
| **The Number check** | fill places from the table; test rules like "level = less than 0.1 apart" in both sources; reading time; each dot against the table; things that overlap | tool | medium |
| **Web reading for the Source reader** | search, open a page, read a description of data | a tool a model uses | medium in the app; Claude Code has it already |
| **The Number fetcher** | download a named series from a few known places (Our World in Data, World Bank) or read his file; lay two side by side; mark holes, jumps, crossings | tool | small for these two places |
| **Table and pictures as things agents hand on** | today the app knows text, list, video, sound, change, log | the app's logic | medium |
| **House look kept from video to video** | given once, read by five of the seven | the app's logic | small |
| **A model that watches the moving film** | judge smoothness and pace | outside model | not decided |

What exists today: one model with several works in order, tools, gates, a reviewer that sends back, a note that goes to
the maker, and code that looks at an answer. Marks in section 2 follow the app's own list (`WHAT THE APP HAS.md`); the
app itself was not tested.

## 9. The walk
One video, with the real troubles of tonight's hand-made film. What went in was flawed in three ways: **(a)** the
topic is loose: "South Korea and America, who lives longer"; **(b)** the two sources disagree: one says level in 2001,
the other says South Korea passed in 2003; **(c)** the table has a jump that is probably not life but a change in how
the figures were made: 55.4 in 1966, 60.9 in 1967.

| Step | What happens | Holds? |
|---|---|---|
| Source reader | makes a question of (a): when did South Korea catch up, and what then? Two sources, their exact series | yes |
| Number fetcher | gets all years, 1960 to 2023, from both; marks the jump of 1967, a dip in 1980, and the crossing that falls in different years | yes |
| Source reader, limits | "1966 to 1967: do not call it a rise in life." "Life expectancy at birth, not how long people lived." "No reason for the falls of 2020 and 2021." | **changed the drawing: the limits are a second work, after the fetching.** The pages do not tell of the jump; only the numbers show it |
| Storyteller | finds: 16 years behind, met, 5 years ahead. Writes "2001: level." | yes; the fault (b) goes on |
| Number check, words | "level" holds in one source; in the other the US is still 0.4 ahead in 2001 | **broke, flaw (b).** Sent back. The Storyteller writes a sentence true in both ("level soon after 2000") or names the source in that beat. Tonight's film said "2001: level." and named its source only at the end |
| Number check, sums | 69.8 and 53.8 stand on the screen: 16.0. The exact values give 16.07, which is 16.1 with one decimal | **a rule was added:** count with exact values, show a difference with no more decimals than the headline needs. "16 years" is right both ways |
| He reads the story sheet | six lines | yes |
| Chart designer | wants the scale to start at 50; must add the note for it | yes |
| Draw | draws all years | tonight only 29 of 64 years were drawn, because of a limit of 60 numbers. The kit has no such limit, so a year is left out only when the limits say so |
| Number check, pictures | finds a value "55.4" beside a dot that already stands near 58 | **this was the worst fault of tonight, found by eye.** The code finds it on every picture. The rule: values only while time rests |
| the same | the year says 1967 and the dot stands at about 57.4; the source says 60.9 for that year | **broke, flaw (c).** It is **still in tonight's film**, worked out from its table: no number stands there, but the place says a wrong one. So the check holds each *place* against the full table, not only each written number |
| First viewer, before the truth | "South Korea jumped up at the end of the 1960s. What happened?" | a viewer asks what the film does not answer. It goes to the Source reader and the Chart designer: mark those years as doubtful |
| First viewer, after | "the gap looks three times as big as it is": the scale starts at 50 | a judgement (an example made up for this walk). The note on the screen stays; twice at most, then he is told |
| Draw, film | under a minute | yes |
| He watches | movement and pace: the only judge | yes. His note may have two owners. **Changed the drawing:** each thing in the screen log carries the agent that ordered it, so a note on a word goes to the Storyteller, on a line to the Chart designer |

**The changes**
| Change | Made again | Kept |
|---|---|---|
| He changes a headline late | that beat, its number check, the stills of that beat, the film | sources, table, finding, chart plan |
| He wants another country in it | fetch, limits, finding, beats, chart, all checks | the source notes, the house look |
| The source brings out new numbers | fetch; code fills all places again and tries all rules again | every sentence whose rule still holds; the others go back |
| One beat is refused | that beat; the seconds after it slide | the rest |
| A source is down for an hour | nothing; the fetch waits. If it stays down, the Source reader names another | the question |
| He gives nothing where asked | nothing | the assumptions of section 7, named under the story sheet |
| The finding turns out false in the table | the Storyteller looks for another in the same table; none there: the Source reader takes the second question | table and sources, if the measure is the same |
| The First viewer sends back twice | that work, twice | then it stays as it is and he is told what is still doubted |

## 10. New kinds of connection, and what the logic could not say
- **One truth, read by many.** Five of the seven boxes read the same table, and none may change it or copy from it by hand.
  This is stronger than "gives": it forbids a second copy. The headline does not hold "16"; it holds "this row minus
  that row".
- **Held back until it has looked.** The First viewer must not get a thing before its own first work is written. Every
  other link says "you need this"; this one says "you must not have this yet". The app can do it by the order of the
  works, as long as nobody adds the finding to what the first work reads.
- **Sent back by code.** No reviewer thinks here; a rule fails. It is cheap, so it may happen more often (three times)
  and before he sees anything.
- **Asks the tool to grow.** The designer wants a map and the kit has none. Nobody made a mistake. It takes the nearest
  chart the kit has and says so; the kit grows once, and later films have it. (The Half Slab workflow found the same.)
- **The logic could not say:** that a sentence depends on two single cells and not on the whole table, so that only
  that sentence is made again; that a note on the film has two possible owners behind one tool (the owner written in the
  screen log answers this, the app has no place for it yet).
- **Left open:** a voice. It would set the length of each stop, so it would stand between the story sheet and Draw. The
  beats already have seconds; the voice would replace them. Nothing else would move.

## 11. The workflow as data
```json
{"resources": [{"id": "topic", "name": "The topic", "type": "variable", "kind": "text", "gate": false}, {"id": "own_table", "name": "His own table", "type": "variable", "kind": "text", "gate": false}, {"id": "house_look", "name": "House look", "type": "variable", "kind": "text", "gate": false}, {"id": "question", "name": "The question", "type": "made", "kind": "text", "gate": false}, {"id": "source_notes", "name": "Source notes", "type": "made", "kind": "list", "gate": false}, {"id": "table", "name": "Number table", "type": "made", "kind": "list", "gate": false}, {"id": "differences", "name": "Differences", "type": "made", "kind": "list", "gate": false}, {"id": "limits", "name": "Limits", "type": "made", "kind": "list", "gate": false}, {"id": "finding", "name": "Finding", "type": "made", "kind": "list", "gate": false}, {"id": "beats", "name": "Beats", "type": "made", "kind": "list", "gate": false}, {"id": "story_sheet", "name": "Story sheet", "type": "made", "kind": "text", "gate": true}, {"id": "chart_plan", "name": "Chart plan", "type": "made", "kind": "list", "gate": false}, {"id": "stills", "name": "Stills", "type": "made", "kind": "list", "gate": false}, {"id": "screen_log", "name": "Screen log", "type": "made", "kind": "list", "gate": false}, {"id": "number_report", "name": "Number report", "type": "made", "kind": "list", "gate": false}, {"id": "blind", "name": "First reading", "type": "made", "kind": "text", "gate": false}, {"id": "review", "name": "Picture review", "type": "made", "kind": "list", "gate": false}, {"id": "final", "name": "Final video", "type": "made", "kind": "video", "gate": true}], "agents": [{"id": "source", "name": "Source reader", "kind": "one", "model": "opus", "reads": ["topic", "own_table", "house_look"], "steps": [{"works": ["choose the question the numbers can answer", "find two sources and read what they say about themselves"], "gives": ["question", "source_notes"], "after": null}, {"works": ["say what must be shown and what must not be claimed"], "gives": ["limits"], "after": null, "reads": ["question", "source_notes", "table", "differences"]}]}, {"id": "fetch", "name": "Number fetcher", "kind": "tool", "reads": ["question", "source_notes", "own_table"], "steps": [{"works": ["fetch both sources, change nothing", "lay them side by side, mark holes, jumps and changes of order"], "gives": ["table", "differences"], "after": null}]}, {"id": "story", "name": "Storyteller", "kind": "one", "model": "opus", "reads": ["question", "table", "differences", "limits", "source_notes"], "steps": [{"works": ["find the one thing to notice and its moments"], "gives": ["finding"], "after": null}, {"works": ["cut the film into beats", "write the headlines, with places for the numbers"], "gives": ["beats"], "after": null, "reads": ["finding", "limits", "source_notes", "house_look"]}]}, {"id": "check", "name": "Number check", "kind": "tool", "reads": ["beats", "finding", "table", "differences", "limits", "house_look", "source_notes"], "steps": [{"works": ["fill the numbers in", "test every strong word by its rule, in both sources", "test the reading time"], "gives": ["story_sheet"], "after": null}, {"works": ["hold every picture of the film against the table", "find what lies over something else"], "gives": ["number_report"], "after": null, "reads": ["screen_log", "table", "finding", "limits", "chart_plan", "house_look"]}], "finds": "send_back", "back": ["story", "designer"]}, {"id": "designer", "name": "Chart designer", "kind": "one", "model": "sonnet", "reads": ["story_sheet", "finding", "table", "limits", "house_look"], "steps": [{"works": ["choose the chart, its scale, colours and movement", "choose what is pointed at, and when"], "gives": ["chart_plan"], "after": null}]}, {"id": "draw", "name": "Draw", "kind": "tool", "reads": ["story_sheet", "chart_plan", "table", "house_look"], "steps": [{"works": ["work out every picture and log what is on it", "draw the stills"], "gives": ["stills", "screen_log"], "after": null}, {"works": ["draw all pictures into one film"], "gives": ["final"], "after": null, "reads": ["story_sheet", "chart_plan", "table", "house_look", "number_report", "review"]}]}, {"id": "viewer", "name": "First viewer", "kind": "one", "model": "opus", "reads": ["stills"], "steps": [{"works": ["look at the pictures only and say what they tell"], "gives": ["blind"], "after": null}, {"works": ["compare that with what the numbers say", "name what misleads, is covered or cannot be read"], "gives": ["review"], "after": null, "reads": ["blind", "stills", "finding", "limits", "story_sheet", "chart_plan", "number_report"]}], "finds": "send_back", "back": ["source", "story", "designer"]}]}
```

## 12. A first real run on this PC
**What is there:** Claude models only (Opus 5.6, Sonnet 5.6); Windows with Python, Pillow 13 and ffmpeg 9.1. No voice
service, so no sound.

**Which agents can work as they are**
| Agent | Can it work now? | What is needed |
|---|---|---|
| Source reader (Opus) | yes, run as a Claude Code helper, which can read the web. Inside the app: no | its instructions, in words |
| Number fetcher | half: tonight's `fetch.py` gets one series from Our World in Data; it carries fixed text about tonight's film | **write as code, small**: any series, plus the World Bank, plus the side-by-side with holes, jumps and crossings |
| Storyteller (Opus) | yes, text only | its instructions, and how a place for a number is written |
| Number check | no | **write as code, medium**: first the words (fill, rules, reading time), then the pictures (needs the log) |
| Chart designer (Sonnet) | yes, once the list of settings of the kit exists | the list of settings, one example |
| Draw | no. Tonight's `make.py` draws one film well (about 160 lines): headlines, years, brackets and places are typed into it | **write as code, medium for lines only**: take its drawing ways (easing, labels that step aside, drawn twice as big), take every fixed word and year out, add the log |
| First viewer (Opus) | yes, it can look at single pictures | its instructions; the two steps in the right order |

**The order to build:** the form of the table, the beats and the settings (small, and everything hangs on it); the
fetcher; Draw with the log; the Number check; then the instructions of the four models. Bars and bubbles come later.
The first run can go outside the app, with a helper for each agent and files in between. That tests the
plugs. The app's own missing parts (tables, pictures, a kept house look) are not needed for that.

**The finished test video:** the same topic as tonight, given loosely again ("South Korea and America, who lives
longer"). One line chart, upright 1080 x 1920, 30 pictures a second, 40 to 60 seconds, silent, every year drawn, source
on the last picture. The same topic on purpose: the right answers are known. **The run has passed if**, without being
told, it (1) does not say a bare "2001: level", (2) marks or explains the years 1966 to 1967, (3) shows no value beside a
moving dot, (4) has no number typed by hand. Then the two films can be laid side by side. A second run with a new topic
and with bars shows whether the workflow holds for the kind, or only for this film.

**What the run cannot show:** whether the movement feels right, and whether anybody watches 40 silent seconds. That is
for him to judge.
