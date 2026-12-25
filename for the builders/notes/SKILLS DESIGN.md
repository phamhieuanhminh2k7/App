> Replaced on 2026-12-20: a skill is now ONE workflow of agents (one per step the owner named), see skills/README.md. This page is the design of the older skill path, kept for its history.

# Skills: what the app needs, and why

Written 2026-12-18 from the three rounds of tests of that day (REPORT.md sections 14 and 15, and the
video reader's numbers). Every part below is there because a test showed it is needed.

A skill is everything the app has learnt about making ONE kind of video, kept as one file (`Name.skill`).
The owner chooses that file when editing a video.

## 1. What is inside a skill, and the test behind each part

| Part of the file | What it is | Why it must be there (what the test showed) |
|---|---|---|
| Style, sure and unsure | What this kind of video looks and feels like; unsure things carry a try-out | From 2 finished videos the reader made 16 of 18 rules sure; one video finds the rules but none can be trusted. Unsure things must be tried, not guessed. |
| Pieces | The fixed look as ready templates with gaps to fill: caption bubble, chat card, layout, the effect on a cut | Everything fixed came down to plain code, free, at the same quality (captions, effects, sound). No model should be paid for what never changes. |
| Kinds of beats and one writer | The few kinds of moments a video is made of, and the one model that writes the list of them for a new video | The edit list is the only job that stayed with the strong model (Haiku was 31 times cheaper and clearly worse). It costs about $0.10, so it stays there. |
| Rules for finding things | Which words or panels to look for on screen, and which box to cut | The whole gap between crew and flagship was finding the right thing on screen. Code that reads the screen plus a rule was right 36 of 36 times for free; models guessing positions were right 3 (Haiku) to 33 (Sonnet) times. |
| What it needs from you | Material and input a video of this kind needs (pictures, sounds, a recording, an idea) | The YASB style needed meme pictures, voices and a watermark that were not there. The app must ask for them, not refuse and not stay silent. |
| Proof per job | For each job: proven on a whole video, or only tested alone | A job tested alone looked fine (Haiku aim 7.1 against 7.3) while the whole video was clearly worse. Only a whole video compared in pairs counts. |
| Judge rule and waiting list | When the agents may decide and when the owner must look | Sonnet and Opus are steady judges in blind pairs; Haiku changed its mind in 4 of 7. Splits, try-outs, sound and the first 3 videos of a new version go to the owner. |
| Learnt rules and versions | Every later change, where it came from, "this video only" or "from now on" | A small change cost $0.0005, a bigger one $0.60, building anew about $9. So changes must touch only what they concern, and be undoable. |

## 2. What the function does, in this order, and why

Creating a skill is a path over several days, not one button press.

1. **Learn** (optional): from finished videos. Two are enough for most rules. About $0.27 a minute of
   video plus $0.25 to $0.50. Result: a temporary skill the flagship can follow.
2. **First videos**: the flagship makes two videos of this kind with the owner's notes, each in a fresh
   chat (a second video in the same long chat cost $6.50 instead of $2.10). Why: taking a skill apart
   needs the real steps of a real video, and the record of what the flagship had to look at.
3. **Build**: one strong model takes the two videos apart into pieces, beats and finding rules (about
   $0.30). Then a free check by code: the pieces must rebuild the two videos. Then one whole video is
   compared in pairs to prove it. About $1 to $3.
4. **Trial**: the first three videos made with the skill go to the owner to watch. Notes are learnt.
   No flagship copy is paid for these.
5. **Automated**: a video costs cents (measured: $0.07 to $0.11 against $1.30 to $2.40). Agents judge;
   the owner only gets what they could not decide.
6. **Change**: a small change is learnt at once; for a big one the flagship makes that part once and
   only the jobs it touches are built again.

All in, creating one skill costs about $7 to $12; each video then saves about $2. It pays back after
about five videos. The app shows this before anything paid starts.

## 3. What the pages need, and why

- **The path with one next step.** On every skill: Learn, First videos, Build, Trial, Automated, with
  where it stands and one button for the next step. Why: creation spans days; a form that looks
  finished after one click would hide what is still open.
- **Create a skill**: the start of the path: a name, what it learns from, the owner's own words, then
  the plan and cost, and the pay-back line.
- **"What it needs from you"**: the material as a list with a place to give each thing. Why: this is how
  the app avoids saying "I can't".
- **Who does what**, with "proven" or "not proven yet" beside each job. Why: an unproven saving is not
  a saving yet.
- **Waiting for you**: one question at a time: a pair side by side, a try-out, or "watch this one".
- **In the editor**: the Skill chip chooses the file. "Make a video with this skill" asks only for what
  the skill says it needs, shows the cost, and starts. After a note: "only this video, or from now on?"

## 4. What is still open

No human has judged any pair yet. Sound was only measured. Each test ran once. The automated YASB-style
videos lack voices and a watermark because that material was not there.
