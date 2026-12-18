---
name: video-reader
description: How to learn the editing style of a channel from its finished videos (the owner's own old videos or another channel's) - code measures cuts, pace, flashes and sounds, cheap watchers write what the editor did per stretch, one Opus reasoner finds the rules and why, marks what is sure and what is to be tried, and drafts a temporary workflow. Use when the owner gives videos and says "learn this style", "reverse engineer this video", "make it like this channel", or asks what a video does and why.
---

# Reading a finished video: its style, its reasons, a first workflow

Never answer "I can't do this yet". What the videos show again and again is SURE; what one video shows, or what is only a guess about
the reason, is UNSURE and gets a small try-out for the next video. Unsure things are tested in new videos and asked about; they are not dropped.
Numbers behind every choice below: `NUMBERS.md` beside this file (from `cache\reader\report.md`).

## 1. What the owner gives
- The videos: a folder (every video in it) or one or more files. 2 to 4 videos of the SAME kind (all Shorts, or all long videos).
  One video finds most of the rules, but nothing in it can be sure. Two videos are the first that make things sure. Mixing Shorts and long videos mixes two styles.
- The channel's name (it names the output folder). Downloads from YouTube need the owner's yes, at 480p or lower. They stay private.

## 2. Start it
In the app: tool `crew` with flow `read_video`: `folder` (or `recording`, several joined by `|`), `title` (the channel), optional `work` (the output folder).
From a shell: `python tools/reader_run.py <folder or video> --title <channel> [--titles names.json]`.
Output: `cache\reader\style\<channel>\`: `style.md` (for the owner, plain words), `style.json` (every finding: what, why, where seen,
in how many videos, sure or not and why, a try-out), `workflow.json` (the jobs a new video of this style needs and what waits for what,
each sure or unsure), `notes\` (every watcher line), `measure\` (the numbers). Rough matches go to `cache\reader\gaps.md` (for the app's builders).

## 3. Who does what, and why that model
| Step | Who | Sees | Why |
|---|---|---|---|
| Measure | code (`engine\reader.py`) | the whole video | cuts, shot lengths, pace, flashes, zoom jumps, still stretches, loudness, sudden sounds, speech with word times (faster-whisper small.en): free, about 11 s a minute of video |
| Words and cards | Haiku | 2 frames a second, 240 px, per 25 s stretch | text and inserted pictures need few frames but big ones; Haiku is about as good here (0.82 against Sonnet 0.89) at a twentieth of the cost |
| Cuts and effects | Sonnet | 8 frames a second, 120 px (180 px where gradual transitions are many) | transitions need 8 a second; Haiku is unsteady and names them wrongly; Opus adds about 0.03 for twice the cost |
| Check | Haiku | text only: the notes and the cuts and flashes code measured | sends missed cuts and contradictions back to the motion watcher once |
| Find the style | Opus, effort medium | all notes, numbers and speech of all videos | the only step where the better model clearly wins (judged 7-7.5 of 10 against Sonnet 5.5-6 and Opus low 6) |
| Save | code | | writes the files; decides sure/unsure by the count of videos, not by the reasoner alone |

## 4. Sure or unsure (code enforces it)
- Sure: seen in at least 2 videos and in at least half of them. With one video: never sure from code's side unless seen 3+ times and the reasoner agrees.
- Unsure: one video, watchers disagree or wrote `(unsure)`, or the reason is a guess. Each gets `try`: one small test in the next video and a question for the owner.
- The reasoner names the nearest app function for every finding; "not exact" means the app has no function that makes it as seen: then the gap list gets a line. Never write "cannot".

## 5. From style to a temporary workflow
`workflow.json` lists jobs (pick moments, layout, cut, chat card, meme insert, caption, zoom punch, flash on cut, sound hit, music...) with
what each waits for, how often, the nearest function, sure or not. It is a first guess: hand it to the skill `crew-director` (as parts and
briefs) or `workflow-builder` (to replay-test each job). Sure jobs are built as written; unsure jobs are built once as a try-out and the owner is asked.

## 6. Cost and time (measured on four YASB Shorts, 336 s)
- About $0.27 a minute of video for the watchers and checks (Sonnet motion is 2/3 of it) + one reasoner: about $0.21 for one video, $0.42-0.48 for four.
- Time: about 50 s a minute of video with 4 agents at once, plus 1 to 1.5 minutes for the reasoner. A 1-minute Short: about $0.5, 2 minutes. Four Shorts: $1.5, 5 minutes.
- To make it cheaper: motion at 120 px is already in; 4 frames a second instead of 8 holds on calm channels (0.93) but not on fast ones (0.61): only when the code measures few cuts.

## 7. Limits (not solved)
- Code misses shakes and sound hits under music; watchers see shakes only at 8 a second. Camera moves are the weakest kind for every model (0.3-0.6).
- One run per measured cell; differences under 0.1 are noise. The reasoner was judged by a Sonnet judge and by eye, not against a truth.
- Not tested: long videos (over 2 minutes), a channel whose style changes between videos, the owner's own videos, Fable as the reasoner.
