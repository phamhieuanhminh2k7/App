# The stress test of the workflow engine (2026-12-22)

Six workflows designed on paper, and the real one as the base line, were loaded into a test copy of the app and run from
start to end. Free: no model, no voice service, no paid call, no sound. Nothing in the engine was changed.

**How far to trust it.** Every agent and every tool was a stand-in that answers in 0.15 seconds with made-up rows. So this
tests the *rules* of a run (what starts when, what waits, what is lost), not whether an agent does good work. "Ran to the
end" does **not** mean the app can make such a video: see "with the real tools" in the table.

**In short:** all seven load and run to the end. Steps start in the right order, and stop, restart, go on and "run again"
hold on all of them. The faults are elsewhere: crews, reviewers, and notes written at the wrong moment. Most of them are
*silent*: the run says "finished".

## 1. The seven workflows

| Workflow | Agents / things | Changes needed to load | Ran to the end | Steps | Seconds | With the real tools it would stop at |
|---|---|---|---|---|---|---|
| Among Us Short (base line) | 10 / 21 | 0 | yes | 12 | 2.3 | nowhere (its tools exist) |
| Minecraft Short | 13 / 24 | 0 | yes | 15 | 2.9 | step 2 (5 tools missing) |
| Complex animation | 14 / 27 | 0 | yes | 17 | 3.7 | step 5 (5 missing) |
| Product ad | 21 / 34 | 0 | yes | 23 | 4.2 | step 4 (5 missing) |
| Talking video | 22 / 40 | 0 (one field forgotten) | yes | 23 | 3.1 | step 1 (6 missing) |
| Marketing campaign | 18 / 34 | 0 | yes | 20 | 4.3 | step 12 (5 missing) |
| Documentary | 27 / 38 | 0 | yes | 29 | 5.0 | step 4 (7 missing) |

The small workflow "Build a kit" inside the animation study also loads and runs. The seconds are stand-in time.

What each workflow meets of the faults below (E = engine fault number in section 2):

| Workflow | Seen in its own run | In its drawing, shown on a small example |
|---|---|---|
| Among Us Short | none | none of the large ones: it was built around them |
| Minecraft Short | E1 (both crews get one subagent; the shot checker sends nothing back) | E6, E8 |
| Complex animation | E1 (all scenes to one subagent) | E1 (cannot change the video), E6 |
| Product ad | E1, E2, E3 (twice) | E6 |
| Talking video | E1 (two crews), E2 | E6 |
| Marketing campaign | E1 (three crews), E2, E9 | E1 (cannot change the video) |
| Documentary | E1 (six crews), E2, E3, E5, E6 | E1 (cannot change the video) |

**The rules that held on all seven:**
- In a plain run nothing started before what it needs was ready. The only starts on work about to be redone are E3 and E9.
- A note, then approval: every later step looked again, none began from nothing. When a change made no difference, the
  steps behind it were not asked at all (documentary: 4 of 28 later steps worked, 24 looked and had nothing to do).
- A broken step was tried once more, stopped with its reason, and went on after "go on". No finished step was done twice. (In the
  animation the second try worked by itself, so "go on" was not needed there.)
- Stop and Run, and the app killed in the middle and started again: every run went on to the end.
- "Run again from here" on a middle agent: only that agent began anew, the later ones adjusted.
- One gate left waiting: everything that does not depend on it went on, nothing went past it (33 gates tried).
- "Go without" for everything but the first material (Minecraft has only one, so there for that one): all seven ran to
  the end (but see E13).
- One reviewer that is never content: stopped after two rounds where the owner has no hand in the circle (but see E5).

## 2. Faults of the engine, worst first

*Repaired on the same day (2026-12-22), after this was written: E1 to E13 as far as the data of a skill allows it. The text below is
how it was. Left: what needs the model of a skill changed (section 6), and "an approved script changed by a reviewer does not come
back", which is a rule. `python tools\stress_faults.py` shows how each case is now.*

Each has a small drawing that shows it: `python tools\stress_faults.py` runs them all in about ten seconds. "Case" is the name
to give it, for example `python tools\stress_faults.py crews`. In the drawings below, `w -> x` means agent w gives x.

**E1. Crews do much less than the page lets one draw, without a word.** Case `crews`. Five things:

| What | To make it happen | Came back | Should be |
|---|---|---|---|
| The rule is only understood with the words "per part, paragraph, section, line" (or files) | a plan of 6 scenes, rule "one subagent per scene" | **1** subagent with everything ("per part": 6) | 6, or a refusal |
| A crew has no tool to change the video | a crew that gives a "change" | "nothing changed", run finished | it can, or a refusal |
| "Always gets" is not passed on | a crew with `always: facts` | the run waits for `facts`, 0 of 6 subagents see it | all see it |
| A crew that reviews can send nothing back | a crew with `finds: send_back` | it is never asked for faults, nothing goes back | as with one agent |
| Two texts read: both are cut up | plan (6 scenes) + facts | 7 pieces; the facts reach only the last scene | the facts go to everybody |

Of the 19 crews in the six studies that no tool stands behind, **16 became one subagent** (the other 3 work by file or
"per part"), and 5 were meant to change the video. In my runs those crews did change it, because the stand-in goes round
the missing tool; the small case shows what a real one does.

**E2. An agent that may send work back can give nothing but its remarks.** Case `reviewer_gives_work`. `writer -> draft`,
`head (send back) reads draft -> script`. The script then reads "Fine." and goes to the voice. Should be: it gives its
work *and* its faults, or the page refuses. Hits the documentary (the final script and the dossier), the ad (board, picks,
claims), the campaign (approval sheet), the talking video (its two lists of joints).

**E3. A gate behind a reviewer opens while the reviewed work is being redone.** Case `gated_review`; seen in the ad
(`board`, `picks`) and the documentary (`script`). `maker -> takes`, `judge (send back) -> picks (gate)`, `cutter reads
picks`. The judge finds a fault: the work goes back **and** the owner is asked to approve the picks in the same moment. He
says yes, the cutter runs on the old picks. In the ad that is the step before clips are bought. Should be: no question
until the judge is content or has given up.

**E4. A note written while the agent works is lost if that work then ends badly.** Case `note_lost`. Note 1 on a text; while
its agent works on it, note 2; then Stop and Run (or the step breaks and "go on", or the app is closed). Note 2 never
reaches the agent, the run finishes, and the note stays listed as open. Should be: it is kept for the next start.

**E5. The limit of two rounds starts again whenever the owner gives or approves something.** Case `endless`; seen in the
documentary: the truth reviewer sends the picture editor back, he asks the owner for files again, the owner gives, and so
on: **48 times back, the owner asked 49 times, 481 pieces of work**, and it ended only because my stand-in ran out of new
answers. Should be: the count belongs to the circle.

**E6. Work sent back always lands on the agent's LAST step.** Case `last_step_only`; seen in the same documentary run: the
fault was in the shot list (step 1), the request for files (step 2) was written 49 times, the shot list stayed at version
1. Five of the six workflows send back to an agent of two steps. In the animation and in Minecraft that last step is a
tool, which cannot read a fault.

**E7. Faults of a second reviewer are dropped.** Cases `rounds_shared`, `two_reviewers`, `not_mended`.
- The two rounds are counted for the whole run: reviewer A uses them up, reviewer B's *first* fault is not sent back, and
  B says "still there after two corrections", which is not true.
- Two reviewers beside each other: while A's fault is being mended, B's is only "seen, not sent back".
- Work sent back that returns unchanged: the run finishes. The last thing the owner reads is "nothing for you to do".

**E8. A second step without a gate knows nothing of the first.** Case `step_blind`. One agent: step 1 -> shots, step 2 ->
stills. Step 2 does not get the shots. A note on the shots, or "run again from here", leaves the old stills, run finished.
Reading its own thing is refused as "a circle". Minecraft has this shape. A cousin, case `restart_knows`: after a restart
the second step has only the approved thing, not what else the first step made.

**E9. A change that will also change a request runs later agents too early, so twice.** Case `too_early`; seen in the
campaign: after one changed word in the scripts the analyst worked on the old numbers, then again on the new ones. Paid
twice.

**E10. A real request can be taken for "nothing is needed".** Case `nothing_asked`. The request "- a photo of the bottle
from above / - nothing else is missing" is passed over, the owner is never asked, the run finishes. Any line that
begins with "none" or "nothing" does it, unless the request has a quotation mark.

**E11. Names the app does not know are passed over.** Case `unknown_check`. A check by code that does not exist is skipped,
and a hand that does not exist (web search) is taken away, both without a word. The studies name 17 such checks. A missing
tool, or code that runs *before* an agent, does stop with a plain reason.

**E12. Giving a material again behaves in different ways.** Cases `asked_again`, campaign cases 2 and 7.
- The request grows and he gives the one new clip: it takes the place of the clips he gave before.
- A new brand kit as a file is refused ("used already"); the same as typed words is accepted and moves everything.
- Numbers given three times: as files they add up (two tried), as words the last one replaces the others.

**E13. Smaller ones.**
- `all_without`: going without the one thing everything is made from gives a "finished" video with nothing in it, past
  every gate, with no agent asked (seen in Minecraft with no idea given).
- `always_circle`: two agents that "always get" each other's work are accepted by the page and wait for ever.
- `note_on_tool`: a note on what a tool made changes nothing, but the run stops for an approval of the same thing.
- `new_box_on_finished`: an agent added to the skill later starts inside an old finished video at the next unrelated note.
- `crews`: over 24 rows, neighbours share a subagent; one new row on top of 30 sent all 16 pieces out again. And a note
  about one scene asks every subagent.
- `kind_of_file`: a text file is accepted as a video.
- `names_too_long`: a name over 60 letters is cut, a field it does not know is forgotten (the talking video's `hidden`).

**Works as it was written down, but the owner should know:** a reviewer may change a script he approved, and it does not come
back to him (case `sent_back_past_gate`). The rule "no approval for an adjust" says so.

## 3. Size

One run made larger than the largest: 28 agents, 42 things, 42 rows in each, 15 notes.

| | After the run | After 15 notes |
|---|---|---|
| Fetching the video's page data (`GET /flow/video`) | 18 ms | 16 ms |
| Largest event sent to the page | 5 KB | 34 KB |
| The run's file | 11 KB | 42 KB |
| The folder of all versions | not measured | 3.6 MB, 789 files |

From one step's end to the next: about 0.17 s, of which 0.15 s is the stand-in. Nothing got slow. One thing to watch: each
fetch carries the whole skill with all its texts (221 of 255 KB), and each event repeats the whole conversation of the
run. Not tried with answers as long as a real agent's.

## 4. What had to be bent in the workflow data

**To load: nothing.** The doors took all six as written. That is less good than it sounds: the page accepts drawings that
cannot work. To do what the studies *mean*, the data would have to be bent like this, so the page should either allow it or
refuse it plainly:

| The studies wrote | The app needs today | Where |
|---|---|---|
| "one subagent per scene / shot / question / clip / chapter / language" | the words "per part" or "per line", and a text cut by headings | 16 crews |
| a crew that changes the video | one agent, or a tool | animation, campaign (2), documentary (2) |
| a reviewer that also gives the corrected thing | two agents: one checks, one writes | ad, campaign, documentary, talking video |
| a crew that reviews | one agent | Minecraft |
| a gate on what a reviewer gives | a further agent or tool behind it that carries the gate | ad (3), campaign, documentary, animation |
| two steps in an agent that gets work back, or without a gate between them | two agents | all but Among Us and the campaign |
| tools, checks and hands by name | code that does not exist yet (33 tools and steps, 17 checks, 9 codes before an agent, 9 hands) | all six |
| `hidden` (what an agent may not see) | no such field | talking video |

## 5. The eight cases of the campaign study

| # | Case | Can the engine say it? | What happened |
|---|---|---|---|
| 1 | One word in one script, only its 4 files move | no | everything after it moved: 14 pieces of work, a new version of the whole file list |
| 2 | Another logo when 10 of 42 rows are live | no | as a file refused; as words every step worked again. No row can stay |
| 3 | One language's reader is ill | no | one gate for all languages: 12 of 20 steps wait |
| 4 | The voice stops at 15 of 22 | half | it stops plainly and goes on afterwards; until then nothing uses the 15 (the real voice code was not run) |
| 5 | The client refuses one concept | no | a note on the list moves everything after it |
| 6 | A note on row 17 that holds for the master | no | it went to the row fixers; the master's editor never heard it |
| 7 | Numbers three times, unknown names, a missing row | half | giving again works; see E12. Finding odd names would be the tool's job |
| 8 | A second run while the first waits | yes | both finished. Nothing passes from the first to the second |

## 6. What the model cannot say (against `SYNTHESIS.md`, section 2)

**Confirmed:** rows with their own state (1), a note's reach (2), a set number of rounds (3), a gate that is skipped when
there is nothing to approve and a choice among tries (4), things that outlive a video (5), checks by code as something the
page offers (6), waiting per row (7), several results (8), approval with a name (9), new kinds (10), a ceiling on
spending (11), hiding a thing from an agent (12), one stretch of time per worker (13).

**To correct:**
- Row 3 says "fixed at two rounds, then it tells the owner". It is two for the *whole run*, and it starts again with
  everything he gives or approves (E5, E7).
- Section 3, "an adjust wakes every later agent with everything": only those whose materials really changed. If the first
  one leaves its work as it is, the chain ends there.
- Section 3, "a broken paid step would buy twice": only if left on "try once more". "Stop" exists as a setting.
- Row 4: if *everything* an agent reads was gone without, it and its gate are passed over by themselves. A list that says
  "none" still stops at its gate.
- The open question "does a run finish on the version of the skill it began with?": **no**. It takes the new skill at once.

## 7. Not tested
- Real agents and real tools: quality, time, cost. The app's own voice, cut and analysis code did not run here.
- The builder page itself: I used the routes behind it, never the mouse.
- Running a video on a branch (the animation's branch "Short" loads; no video was run on it).
- Several large runs at once; two people at the page; a full disk.
- E8's Minecraft shape and the "last step is a tool" of E6 were shown on small drawings or read from the data, not run
  in those workflows.

## 8. To run it again
`python tools\stress_flow.py` (all seven, about 8 minutes) · `python tools\stress_cases.py` (the campaign's cases and the size,
about 3 minutes) · `python tools\stress_faults.py` (the faults, about ten seconds). All free. The first two start a test copy of
the app on port 8841 and take their videos away again. `tools\stress_server.py` is their helper. After a repair, a case in
`stress_faults.py` changes from FAULT to fine.
