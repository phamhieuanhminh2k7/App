# Workflow: the talking video (a person speaking to the camera)

Built from the models in `research\MODELS.md`. For each agent only: what it is, why it is there, what goes in and what
comes out. Not how it works inside. It runs by itself from start to end; the user steps in only where an approval
connection is switched on. Second version, after a simple agent walked the first one and found 47 holes
(`talking video (walk).md`).

## What matters in this kind of video (the rules the parts come from)
1. The words are the material: the video is made by choosing and ordering what was said.
2. The speaker's meaning must stay what it was.
3. How a line was said matters as much as the words (a joke, a doubt, a strong moment).
4. Nothing laid on the picture may cover the hands or the face of anybody; a thing may move with a hand.
5. It must be understood by somebody who was not there.
6. With two people: where they speak over each other, the stretch is kept whole or left out whole, never one voice of it.

## What the user gives, and what the project already holds
- The recording (one file or several of the same talk).
- The purpose, in one line. Optional: without it agent 4 writes the purpose it assumed into the plan, where he sees it.
- The names and roles of the speakers. Optional: without them no name card is made.
- The project holds a music library: a list of tracks with mood, length and where each may be used.

## The things that pass between agents, and what each looks like
| Thing | What it looks like |
|---|---|
| the words | a numbered list: word, start second, end second, speaker 1 or 2; a stretch where two speak at once is marked |
| the places | for every frame: a box around each hand and each face, and which speaker it belongs to |
| the marks | on ranges of word numbers: said strongly / joking / unsure / flat; or cannot be used, with the reason |
| the plan | the purpose; the passages to keep as ranges of word numbers, in order; the opening; for each passage its mood (calm, lively, serious) and what is laid on it (name card, key words taken from the passage, or nothing) |
| the verdict | for each joint (the place where two kept passages meet): fine, or the word numbers that must come back |
| the rough cut | the talk only, cut; with the time map: old second to new second |
| an overlay | what it shows, the word it comes on and goes off, the box where it sits or the hand it follows |
| the draft | the video with all layers |
| the account | what a stranger understood it to say, and faults: the second in the draft, what is wrong, which layer |

## The agents, in the order they work
| # | Agent | What it is | Why it is there | In | Out | Who gets it |
|---|---|---|---|---|---|---|
| 1 | Speech to text | Whisper with WhisperX and pyannote, on the PC | rules 1, 6 | the recording's sound | the words | 3, 4, 5, 6, 8, 9 |
| 2 | Hand and face tracker | MediaPipe, on the PC | rule 4 | the recording's picture | the places | 8, 9, 13 |
| 3 | Watcher of the recording | GPT-6.3 Astra (sees and hears) | rule 3 | the recording, the words | the marks | 4, 5 |
| 4 | Story editor | Claude Opus 5.6 | rules 1, 5, 6: it decides what the video is before anybody makes anything | the words, the marks, the purpose and names if given; later the verdict and the account | the plan | 5, 6, 8, 10, 13 |
| 5 | Meaning checker | Claude Opus 5.6, a second one that never sees the Story editor's reasons | rule 2 | the words, the marks, the plan | the verdict | 4 (when something must come back), 6 |
| 6 | Cutter | code | to cut exactly what the plan says | the recording, the words, the plan with a verdict of all fine | the rough cut | 7, 8, 9, 10, 11 |
| 7 | Sound cleaner | code (it only takes noise away and levels; it adds nothing) | an even, clear voice | the rough cut's sound | the cleaned voice, which takes the place of the rough cut's sound | 11 |
| 8 | Overlay maker | Claude Sonnet 5.6 | rule 4, and what the plan lays on each passage | the plan, the words, the places, the time map | the overlays | 11 |
| 9 | Caption maker | code | the kept words on screen, clear of hands and faces | the words, the places, the time map | the captions | 11 |
| 10 | Music picker | Claude Haiku 5.5 | a track that fits each part and stays under the voice | the plan's moods, the time map, the music library | the track, and the seconds where it rises and dips | 11 |
| 11 | Assembler | code | to put the layers together | the rough cut, the cleaned voice, overlays, captions, music | the draft (and later one draft per clip) | 12 |
| 12 | Stranger | GPT-6.3 Astra, new each time, given nothing but the draft | rule 5, and to see and hear what no text shows | the draft | the account | 4 (story), 6 (a cut), 8 (an overlay), 9 (a caption), 10 (music), by the layer the fault names; 13, 14 |
| 13 | Clip picker | Claude Sonnet 5.6 | short clips for other places | the plan, the account, the places | the clips: each a range of word numbers and a tall crop that keeps the face | 6, 9, 11 (once more, per clip) |
| 14 | Exporter | code | the finished files | the draft and the clip drafts with no fault open | the video and its clips | the user |

## Where the user can step in (each is one approval connection, off by default)
| After | He sees | A wrong yes costs |
|---|---|---|
| 4 and 5, the plan | the chosen passages played in a row with the raw sound, and the purpose | the cut and everything laid on it |
| 12, the draft | the draft, with the account beside it | one export |
The speaker's own yes, and publishing, are never done by the workflow.

## What this workflow does not say, because it must be the same in every workflow
The simple agent asked these, and they are not questions about the talking video. They are the app's own rules:
1. When a checker sends something back, does everything after it wait for the mended version?
2. How many times may a thing be sent back, and what happens then?
3. After a mend, does the checker look again?
4. At an approval, what does an answer that is not a yes do, and who gets it?
5. How does a note in the user's words ("cut the part about prices") find the agent and the place it is about?
6. Is a fault shown to the user at an approval while it is still open?
7. Which clock does a second count on: the recording's or the draft's?
