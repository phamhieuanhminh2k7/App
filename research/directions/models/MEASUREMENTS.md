# How do all makers' current models stand against each other, on the same independent tests, for the app's kinds of work?

Read on 24 December 2026. Sonnet 5.6 came out on 21 December, so several tests have not measured it yet.

## The answer

**No single model wins everything, and for two of the app's most important needs nobody has a good test: keeping a long instruction exactly, and answering in a strict form.** Only a trial with the app's own skills can settle those.

| Kind of work | How Sonnet 5.6 stands | Cheap model that comes nearest | How far short |
|---|---|---|---|
| Overall (Artificial Analysis) | 59 of 100. Only Opus 5.6, Fable 5.2 and GPT-6.3 Astra are higher | Kimi K3.2 Flash, 44 | 15 points |
| Script writing (Lech Mazur) | 4th of 75 | Qwen4 Max | 0.41 (Sonnet 3.68, Qwen 3.27). Small but clear |
| Drawing code (Arena and Design Arena, web pages) | 5.6 not measured. Sonnet 5.5 used instead | Kimi K3.2 Flash, MiniMax M4 | Not short. Level or ahead of Sonnet 5.5 |
| Long strict instructions | No real test of 5.6 | GLM-5.3-Flash (on votes for 5.5) | 6 rating points behind 5.5, which is inside the margin of error. Weak evidence |
| JSON / strict form | No current test at all | not found | not found |
| Tool calling in a chat (Arena agent test) | 4th of 80 | GPT-6.1 Terra, Kimi K3.2 Flash | Slightly over half of Sonnet's score (0.14 against 0.25) |
| Looking at pictures (Arena vision) | 5.6 not measured | GLM-5.3-Flash | Not short. 1297 against Sonnet 5.5's 1285 |
| Making things up (AA-Omniscience, lower is better) | 35% | Qwen4 Max 28%, Haiku 5.5 34% | Not short on this number, but they know much less (table below) |

**A cheap price per token is not a cheap job.** Cheap models write far more words to get there. On Artificial Analysis's own tasks, Sonnet 5.6 at low effort (score 46, $0.56 a task) beats Kimi K3.2 Flash at full effort (44, $1.64), DeepSeek V4.1 Flash (40, $1.17) and MiniMax M4 (43, $1.80). Those are long office and programming tasks, not a 40-second script, so test the price on the app's own work.

**GPT-6.2 Sol is worth a trial for tool-and-form work.** It has Sonnet's list price ($2 in, $10 out), scores 54, and costs $1.14 a task at full effort. It is weaker at script writing and makes things up more often (55%).

## How sure

| Claim | How sure |
|---|---|
| Arena numbers | Read in Arena's own published data set. One source each |
| Artificial Analysis numbers | Read on its own pages, through a reading tool that can misread a figure. One source |
| Lech Mazur and EQ-Bench writing | Read on their own pages. The two disagree (below) |
| Design Arena | Read on a site that republishes it (BenchLeader), not on Design Arena |
| Sonnet 5.6 versus others on pictures, web pages, instructions | A guess from Sonnet 5.5 |
| Anything about the app's own tasks | Not measured by anyone |

## What is current (as the tests list them)

| Maker | Current models |
|---|---|
| Anthropic | Opus 5.6, Sonnet 5.6, Haiku 5.5, Fable 5.2 |
| OpenAI | GPT-6.3 Astra, GPT-6.2 Sol, GPT-6.1 Terra, GPT-6 Luna |
| Google | Gemini 4 Neon, Carbon, Argon, Hydrogen, Helium. Gemini 3.8 Flash is marked deprecated by AA |
| DeepSeek | V4.1 Flash (version of 14 December) |
| Qwen | Qwen4 Max, Qwen4 35B |
| Kimi | K3.2 Flash, K3.1 Pro |
| GLM | 5.4, 5.3-Flash |
| MiniMax | M4 |
| Doubao Seed (ByteDance) | Seed-2.2-turbo appears on Arena's web-page board. Almost no independent scores |
| xAI | Grok 4.7 |

## 1. Overall, cost and speed (Artificial Analysis)

Index v5.1. Full effort unless said. "$ a task" is what one task of their test cost. "Words a task" is output tokens. Prices are as AA shows them; the maker pages in this folder are the ones to trust for prices.

| Model | Index | Price in / out per million | $ a task | Words a task | Tokens a second |
|---|---|---|---|---|---|
| Opus 5.6 | 65 | $4 / $20 | 11.54 | 200k | 128 |
| Fable 5.2 | 62 | not read | 32.67 | not read | not read |
| GPT-6.3 Astra | 61 | $8 / $40 | 8.71 | 53k | 51 |
| **Sonnet 5.6** | **59** | **$2 / $10** | **7.96** | **223k** | **170** |
| Gemini 4 Neon | 59 | $3 / $15 | 7.54 | 158k | 131 |
| Gemini 4 Carbon | 55 | $4 / $20 | 8.75 | not read | 86 |
| Gemini 4 Helium | 55 | $1.50 / $7.50 | 3.80 | 166k | 239 |
| GPT-6.2 Sol | 54 | $2 / $10 | 1.14 | 45k | 63 |
| Gemini 4 Hydrogen | 51 | $1.50 / $7.50 | 3.74 | 172k | 213 |
| GPT-6.1 Terra | 47 | $1 / $5 | 1.08 | 66k | 63 |
| Kimi K3.2 Flash | 44 | $0.30 / $1.20 | 1.64 | 297k | not reported |
| MiniMax M4 | 43 | $0.80 / $3.10 | 1.80 | 182k | 95 |
| Kimi K3.1 Pro | 43 | $2 / $10 | 4.55 | 80k | 33 |
| DeepSeek V4.1 Flash | 40 | $0.30 / $1.20 | 1.17 | 292k | 211 |
| Qwen4 Max | 39 | $1.50 / $4.50 | 3.65 | 119k | 86 |
| GLM-5.4 | 37 | $1.40 / $4.40 | 6.57 | 87k | 98 |
| Haiku 5.5 | 34 | $0.10 / $0.50 | 2.28 | 281k | 256 |
| Grok 4.7 | 34 | $2 / $6 | 16.07 | 126k | 66 |
| GLM-5.3-Flash | 26 | $0.15 / $0.50 | 0.81 | 134k | 63 |
| GPT-6 Luna | 24 | $0.10 / $0.50 | 0.27 | 90k | 144 |
| Seed (current) | not found | | | | |

Effort changes a lot:

| Model | low | medium | high | xhigh | max |
|---|---|---|---|---|---|
| Sonnet 5.6, score | 46 | 49 | 54 | 57 | 59 |
| Sonnet 5.6, $ a task | 0.56 | 0.74 | 1.42 | 2.83 | 7.89 |
| Opus 5.6, score | 59 | 59 | 61 | 62 | 65 |
| Haiku 5.5, score | 17 | 22 | 26 | 31 | 34 |

The Sonnet cost row is from [a summary by Emergent](https://emergent.sh/learn/claude-sonnet-5-6-benchmarks), seen in a search result only. AA's [own article](https://artificialanalysis.ai/articles/claude-opus-5-6-and-sonnet-5-6) (21 December) gives $1.40 at high and $2.80 at xhigh.

Sources: [leaderboard](https://artificialanalysis.ai/leaderboards/models), and the model pages: [Sonnet 5.6](https://artificialanalysis.ai/models/claude-sonnet-5-6), [Opus 5.6](https://artificialanalysis.ai/models/claude-opus-5-6), [Haiku 5.5](https://artificialanalysis.ai/models/claude-haiku-5-5), and the same address form for the others (`/models/deepseek-v4-1-flash`, `/models/kimi-k3-2-flash`, `/models/minimax-m4`, `/models/gpt-6-2-sol` and so on).

**Does it resemble the app's work?** Little. It is made of long office jobs, programming in a terminal, hard science and fact questions. It does not test scripts, shot plans or short strict answers.

AA writes "Default Fallback" beside the Claude 5.6 scores. Blogs say some requests are passed to an older model. I did not check this.

## 2. Writing a script

| Model | [Mazur](https://github.com/lechmazur/writing), 22 Dec | [Arena creative writing](https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset), 20 Dec | [EQ-Bench](https://eqbench.com/creative_writing.html), no date |
|---|---|---|---|
| Opus 5.6 | 4.54 (1st) | not yet (5.5: 1530) | not yet |
| GPT-6.3 Astra | 4.09 | 1544 | not found |
| **Sonnet 5.6** | **3.68 (4th)** | **not yet (5.5: 1465)** | **not yet (Sonnet 5: 1799)** |
| Qwen4 Max | 3.27 | not found | not found |
| GLM-5.4 | 2.09 | not found | 1990 |
| Kimi K3.1 Pro | 2.09 | 1446 | 2170 |
| Gemini 4 Carbon | 1.35 | 1561 (1st) | 1799 |
| MiniMax M4 | 1.02 | 1432 | not found |
| Grok 4.7 | -0.19 | 1382 | 2017 |
| DeepSeek V4.1 Flash | -0.71 | not found | 1540 |
| Seed 2.1 Pro | -0.93 | not found (Seed 2.0 Pro: 1408) | not found |
| GLM-5.3-Flash | not found | 1443 | not found |
| Haiku 5.5 | not found | not found (Haiku 4.5: 1370) | not found |
| GPT-6.1 Terra | not found | 1405 | not found |

- Mazur: stories of 600 to 800 words that must work in ten given things. Other models judge pairs. This is the closest to "a short script that must contain these points", but it is fiction, not a video script.
- Arena: people vote between two answers. It shows what readers like.
- EQ-Bench: a Claude model judges stories against a checklist.

## 3. Drawing code

| Model | [Arena web dev](https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset), 21 Dec | [Design Arena code](https://www.benchleader.com/benchmarks/designarena_code), 24 Dec | [Design Arena website](https://www.benchleader.com/benchmarks/designarena_website), 24 Dec | Terminal-Bench 4.1 (AA) |
|---|---|---|---|---|
| GPT-6.3 Astra | 1939 | 1536 | 1373 | 66% |
| Opus 5.6 | not yet (5.5: 1820) | not yet (5.5: 1439) | not yet (5.5: 1315) | 74% |
| **Sonnet 5.6** | **not yet (5.5: 1771)** | **not yet (5.5: 1416)** | **not yet (5.5: 1301)** | **63%** |
| Kimi K3.2 Flash | 1776 | not found | not found | 59% |
| Gemini 4 Neon | 1761 | 1433 | 1328 | 65% |
| Gemini 4 Helium | 1756 | 1429 | 1303 | 62% |
| GPT-6.2 Sol | 1756 | 1449 | 1322 | 60% |
| Qwen4 Max | 1737 | 1414 | 1312 | 50% |
| MiniMax M4 | 1732 | 1412 | 1334 | 59% |
| DeepSeek V4.1 Flash | 1705 | 1381 | 1296 | 56% |
| GPT-6.1 Terra | 1694 | 1357 | 1275 | 57% |
| GLM-5.4 | 1692 | 1342 | 1252 | 47% |
| Kimi K3.1 Pro | 1681 | 1408 | 1314 | 69% |
| Seed-2.2-turbo | 1672 | not found | not found | not found |
| Grok 4.7 | 1639 | not found | not found | 25% |
| GLM-5.3-Flash | 1612 | 1322 | not found | 33% |
| Haiku 5.5 | 1595 | 1337 | not found | 34% |
| GPT-6 Luna | not found | not found | not found | 13% |

- The first three boards are web pages and apps judged by eye. The app asks for drawing code for a small kit of its own, to a strict form. That is narrower and nobody tests it.
- Terminal-Bench is programming in a command line. It does not judge looks.
- A board for SVG drawings only: not found.

## 4. Following long, strict instructions

There is no good independent test of today's models.

- [IFBench at Artificial Analysis](https://artificialanalysis.ai/evaluations/ifbench) names only older models at the top (Grok 4.3, MiniMax M3, about 83%). It seems no longer run on new ones.
- [IFBench at llm-stats](https://llm-stats.com/benchmarks/ifbench): all 49 results are the makers' own claims. Qwen3.8 Max 83%, not comparable.
- MultiChallenge: only a copy site ([BenchLM](https://benchlm.ai/benchmarks/scale-multichallenge), October, seen in a search result only): GPT-6.1 Sol 82%. None of the newest.
- IFScale and later: no current results found.

What is left is Arena's votes, on two sorts of request (20 December):

| Model | Instruction following | Long requests |
|---|---|---|
| Gemini 4 Carbon | 1548 | 1559 |
| GPT-6.3 Astra | 1545 | 1554 |
| Opus 5.5 | 1529 | 1528 |
| Sonnet 5.5 | 1484 | 1485 |
| GLM-5.3-Flash | 1478 | not in top 30 |
| MiniMax M4 | 1452 | not in top 30 |
| DeepSeek V4 Pro (older) | 1448 | not in top 30 |
| GPT-6.1 Terra | 1439 | not in top 30 |
| GPT-6.2 Sol | 1424 | not in top 30 |
| Haiku 5.5 | 1410 | not in top 30 |
| Grok 4.7 | 1403 | not in top 30 |
| GPT-6 Luna | 1400 | not in top 30 |

These are short chats judged by taste. They are not a 2,000-word skill that a program checks.

**Added by the editor of this folder:** the nearest thing to "follow a skill file" is measured after all: [SkillsBench run by Vals AI](https://www.vals.ai/benchmarks/skillsbench), 21 December 2026. DeepSeek V4.1 Flash 69.8% (1st of 39, $0.09 a task), Opus 5.6 61.2% ($3.21), MiniMax M4 58.0% ($0.40), Sonnet 5.6 55.6% ($2.71), Qwen 3.7 Plus 54.3% ($0.14), GLM 5.3 Flash 40.2% ($0.08). Haiku 5.5 is not in it. They are computer tasks checked by a program, not video work.

## 5. JSON and strict forms

| What | Result |
|---|---|
| [Structured Output Benchmark](https://arxiv.org/html/2604.25359v1), April 2026, **possibly stale** | Valid to the form: GPT-5.4 99.9%, Sonnet 4.6 98.4%, GLM-4.7 97.2%. Right values inside the form: only about 80 to 83% for the best |
| Any current model | not found |

The lesson that holds: a right shape does not mean right content. Whether a maker *enforces* a form is on the maker pages.

## 6. Calling tools

[Arena's agent boards](https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset), 22 December. These are the only independent boards found that already include Sonnet 5.6. Higher is better. The number is Arena's own score; I did not read how it is defined.

| Model | Agent overall | Takes correction well |
|---|---|---|
| Fable 5.2 | 0.350 | 0.193 |
| GPT-6.3 Astra | 0.296 | 0.163 |
| Opus 5.5 | 0.289 | 0.187 |
| **Sonnet 5.6** | **0.248** | **0.168** |
| Gemini 4 Neon | 0.239 | 0.156 |
| Gemini 4 Helium | 0.184 | 0.097 |
| GPT-6.1 Terra | 0.137 | 0.099 |
| Kimi K3.2 Flash | 0.137 | 0.123 |
| GPT-6.2 Sol | 0.122 | 0.079 |
| MiniMax M4 | 0.116 | 0.078 |
| Qwen4 Max | 0.068 | 0.039 |
| DeepSeek V4.1 Flash | 0.056 | 0.035 |
| GLM-5.4 | 0.036 | 0.025 |
| Haiku 5.5 | 0.012 | 0.006 |
| Grok 4.7 | 0.004 | -0.028 |
| GPT-6 Luna | -0.006 | 0.014 |

- Arena also has a "made-up tool" board (22 November, older): the top two dozen are tied, so it separates little.
- [tau-bench](https://taubench.com/): shows only the top three of each. Best on the banking test is Qwen 3.8 Max at 55%, then Opus 5 at 49%. Not current.
- [BFCL](https://gorilla.cs.berkeley.edu/leaderboard.html): last updated 12 April 2026, **possibly stale**.
- These agent tasks are longer and freer than the app's chat assistant with nine tools.

## 7. Looking at pictures

| Model | [Arena vision](https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset), 20 Dec | [MMMU-Pro, vals.ai](https://www.vals.ai/benchmarks/mmmu), 1 Sep, **possibly stale** |
|---|---|---|
| Opus 5.5 | 1320 | not found (Opus 5: 89.9%) |
| Gemini 3.8 Flash ($0.75 / $3.75, marked deprecated) | 1317 | 89.1% |
| GLM-5.3-Flash | 1297 | 86.0% |
| Sonnet 5.5 | 1285 | not found (Sonnet 5: 83.0%) |
| MiniMax M4 | 1264 | not found (M3: 81.2%) |
| GPT-6.1 Terra | 1255 | not found |
| Grok 4.7 | 1231 | not found |
| GPT-6 Luna | 1213 | not found |
| Sonnet 5.6, Haiku 5.5, DeepSeek V4.1, Kimi K3.x, Qwen4, Gemini 4 | not found | not found |

- [AA's MMMU-Pro page](https://artificialanalysis.ai/evaluations/mmmu-pro) names only GPT-6.2 Astra 89%, Gemini 4 Carbon 89%, GPT-6.3 Astra 88%.
- vals.ai has stopped running this test because the models are all near the top.
- The app judges its own video stills: overlaps, cut-off text, ugly layout. These tests ask school-style questions about pictures. A trial with the app's own stills is needed.

## 8. Making things up

Two tests that measure different things.

- AA-Omniscience: hard fact questions. "Made up" means it guessed wrongly when it could have said it does not know. Read it together with "Knows".
- [Vectara](https://github.com/vectara/hallucination-leaderboard) (30 November): facts added while summing up a given text. **This is nearer to the app**, where a script is written from the owner's material.

| Model | AA: knows | AA: made up | Vectara |
|---|---|---|---|
| Opus 5.6 | 76% | 31% | not yet (5.5: 9.9%) |
| Sonnet 5.6 | 72% | 35% | not yet (Sonnet 4.6: 10.6%) |
| GPT-6.3 Astra | 65% | 64% | not found (Astra 6: 8.7%) |
| GPT-6.2 Sol | 62% | 55% | not found (6 Sol: 6.5%) |
| Gemini 4 Neon | 60% | 14% | not found |
| Gemini 4 Carbon | 58% | 11% | not found |
| Gemini 4 Helium | 56% | 18% | not found |
| Gemini 4 Hydrogen | 50% | 8% | not found |
| Kimi K3.1 Pro | 49% | 37% | not found (K2.6: 10.8%) |
| Gemini 4 Argon | 48% | 4% | 12.1% |
| GPT-6.1 Terra | 48% | 35% | not found |
| Qwen4 Max | 44% | 28% | not found |
| Grok 4.7 | 43% | 20% | not found |
| MiniMax M4 | 41% | 42% | not found (M3: 11.2%) |
| GPT-6 Luna | 40% | 79% | not found |
| DeepSeek V4.1 Flash | 39% | 64% | 4.2% |
| Kimi K3.2 Flash | 36% | 31% | not found |
| Haiku 5.5 | 35% | 34% | not found (4.5: 9.8%) |
| GLM-5.3-Flash | 28% | 38% | 8.5% |
| GLM-5.4 | 26% | 12% | not found |

## The small parallel workers (24 at once)

| Model | Price in / out | Index | Made up | Instruction votes |
|---|---|---|---|---|
| Haiku 5.5 | $0.10 / $0.50 | 34 | 34% | 1410 |
| GLM-5.3-Flash | $0.15 / $0.50 | 26 | 38% | 1478 |
| GPT-6 Luna | $0.10 / $0.50 | 24 | 79% | 1400 |

Haiku knows the most of the three. GLM-5.3-Flash is liked better for following instructions and reads pictures well. Speed limits for 24 calls at once are on the maker pages, not here.

## Kinds of work with no test at all

- Mark sentences in a transcript.
- Plan shots tied to the seconds of words.
- Take a reference video apart (video tests were not searched in this round).
- Choose among existing workflows.
- Judge the app's own stills.

For these, the only real measurement is a small trial: the same ten tasks, the same skill text, each candidate model, counted by the app's own checks and by the owner's eye.

## Where sources disagree (both shown)

| Subject | One says | Another says |
|---|---|---|
| Best writer | Mazur: Opus 5.6. Arena: Gemini 4 Carbon | EQ-Bench: GPT-6 Astra, then Kimi K3.1 Pro (new Claude not measured) |
| Gemini 4 Carbon writing | Arena: 1st | Mazur: far down (1.35) |
| Making things up, DeepSeek V4.1 Flash | AA: 64%, among the worst | Vectara: 4.2%, among the best |
| GPT-6.3 Astra | AA: makes up 64% | Vectara (older Astra): 8.7% |
| Grok 4.7 writing | EQ-Bench: 2017, high | Mazur: -0.19, low |
| Sonnet 5.6 on Terminal-Bench 4.1 | AA: 62.6% | Anthropic says 67.9% (seen in a search result only) |

## What could not be reached, or was not done

- arena.ai refused automated reading (403). I used Arena's own published data set on Hugging Face instead.
- Terminal-Bench's own leaderboard and EQ-Bench's table did not show as text. EQ-Bench numbers come from the data file of its page; I read only its start, which held the whole list of 149.
- Design Arena itself was not read, only a republished copy.
- Full tables of MMMU-Pro and IFBench at Artificial Analysis are inside charts and could not be read.
- Video tests (Video-MME and others): not searched.
- Seed: hardly any independent scores exist for its current models.

## Reading the numbers

- Arena and Design Arena numbers are ratings from head-to-head votes. Only the gap matters. A gap under about 15 is often noise.
- Every row "at full effort" is slow and wordy. The app would mostly run lower, where scores are lower.
