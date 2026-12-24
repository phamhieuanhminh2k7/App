# What would change if a model looked at the video itself?

**The answer.** One thing for sure, one thing perhaps, and one thing not.
- **For sure: a watcher with ears for 1 to 3 cents.** Claude takes no video and no sound. Google's Gemini takes the file with its sound; one minute costs 4 to 23 credits to read, plus the answer. Then "nobody has watched it move or heard it" would no longer be true for every film.
- **Perhaps: taking a reference video apart in one step** (what is said, shown, heard, in which order) instead of stills plus transcript. It tells *what* and *in what order* well. It is weak at naming editing tricks.
- **Not: the exact moment.** These models look at 1 or 2 pictures a second. A flash of one picture, a stutter, a word that comes a tenth of a second late: they mostly do not see it. Our code measures that already, free and exact.

So it is an **extra pair of eyes and ears at two places**, not a replacement for the measuring.

**How sure.** Who takes video and the prices: read on the makers' pages. What they are weak at: several independent studies agree, but on models one generation old. That it helps our films: not tried. Full evidence with links: `video seeing (evidence).md`.

## 1. Who, at what price

One minute of video with its sound, the reading only. With an answer of about 3,000 tokens in the last column.

| Model | Hears too | Pictures a second (normal / most) | Credits a minute | With the answer |
|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | yes | 1 / 24 | 2 | 9 |
| Gemini 3.8 Flash | yes | 1 / 24 | 4 (9 from 1 January) | 16 (31) |
| Gemini Helium (18 December) | yes | 1 / 24 | 9 | 31 |
| Gemini 4 Neon | yes | 1 / 24 | 17 | 62 |
| Gemini 4 Carbon | yes | 1 / 24 | 23 | 83 |
| Qwen 3.8 Omni Flash | yes | 2 / 15 | 6 | 7 |
| Seed 2.0 lite (ByteDance, outside China) | yes | 1 / 5 | 7 | 13 |
| MiniMax M4, GLM 5.3 Flash, Kimi K3.1 Pro | not stated or unclear | 2 / 5; not found | not found | not found |
| GPT-6.3 Astra | yes | it chooses, and goes back for a closer look | 200 to 400 | 320 to 520 |
| Claude, 60 stills we cut out | **no** | what we send | Haiku 3, Sonnet 54, Opus 110 | Haiku 4, Sonnet 84, Opus 170 |

## 2. How well they say what happens when

| Ability | How good | Measured by |
|---|---|---|
| What happens, in which order | Good: Astra 91, Gemini 4 Neon 89, Gemini 3.8 Flash 83, Flash-Lite 67 of 100 | TVBench, 19 December 2026 |
| At which second | Weak, and no study gives the error in seconds. Finding a stretch in long videos: 1 to 12 of 100. Gemini answers in whole seconds | EMNLP 2026 and others |
| "Something is wrong here" in made video | 74 of 100, a coin gets 50 | Artifact-Bench, May 2026, older model |
| "**This** is wrong" | **10 of 100, people 80** | the same |
| Naming an editing technique | 35 of 100 | VEBench, May 2026, older model |
| Sound in step with the picture | 59 to 71, a coin 50 (small open models) | SyncReward-Bench, October 2026 |
| Music on the beat of cuts; stutters | not found | - |
| Counting | exactly right 28 of 100, people 91 | CountVideoBench, October 2026 |

Astra's times, from single tries by outsiders: a few tenths of a second to 2 seconds off (`research/ASTRA.md`).

## 3. What it would replace here, and what not

| In our app today | With a model that watches | Verdict |
|---|---|---|
| **"Nobody has watched any film move or listened to it"** (in nearly every report) | A last watcher: does the voice say what the picture shows, is anything heard that should not be, does a passage drag, is a word cut off | **The best first use.** About 16 to 31 credits a film |
| Last eyes (half of the film as one still a second) | Sees the same number of pictures a second, but with the sound | Beside it, not in its place, until compared |
| Picture judge of single screens and shots | Nothing gained: a sharp still shows a cut-off letter better than a small video picture | **Stay with stills** |
| The numbers by code: jumps, stutters, longest standstill, loudness, seconds of words | Far too coarse | **Stay with code** |
| Raw footage: stills named by Haiku, stretches by code (4 to 10 credits a film) | Could catch what falls between two stills: the hand that reaches down, the dog that looks back, which all our stills missed. 9 minutes on Gemini 3.8 Flash: about 38 credits to read, 77 from January | **Worth a trial.** Footage without talking would gain most |
| Taking a reference apart: cuts by code, transcript, sheets of stills, an agent | One look with sound, for the story, the music, the feeling, the order. Cuts and seconds still by code | **Worth a trial** beside `../from a reference/` |
| Speech to text and the seconds of words | Not exact enough | Stay |

## 4. What it costs besides money
- Strangers' footage leaves the PC. Today only stills and words go out. (The old rule in the app's notes says recordings never leave this PC. **That is your decision.**)
- A second maker, his terms: Google bars apps likely used by people under 18, and its free tier may be read by people and trained on.
- The app's worker would have to send a file, which it cannot today (`ONE SKILL, MANY MODELS.md`, part 3).

## Where sources disagree
- Google's own pages give two token counts for a second of video (about 95 or about 100 at normal detail). Small.
- One lab's post says motion is solved in the newest models; the studies say it is the weak spot. The post could not be opened.

## What is missing
- Any error in seconds, for any model. Any of these tests on Gemini 4 or Astra except TVBench.
- Whether MiniMax, GLM and Kimi hear the sound.
- Our own cheap proof: test 4 in `HOW TO TEST IT LATER.md`.
