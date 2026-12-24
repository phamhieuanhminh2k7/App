# Which model for which work, and what would a whole video cost?

**The answer.**
1. **The cheapest able model is mostly Claude's own small one, Haiku 5.5.** It costs 20 times less than Sonnet ($0.10 in, $0.50 out per million tokens) and as little as the cheap Chinese ones. For the small work nobody needs another maker. It can be chosen in the app since today (in the working copy, not yet committed).
2. **For the dear work, writing what draws the video, the cheap model to try first is DeepSeek V4.1 Flash** (about 8 times cheaper than Sonnet for the same tokens, first in an outside test of working from skill files). Second: MiniMax M4 (about 3 times cheaper).
3. **Leave the script, the shot plan and the assistant on Sonnet.** Script and plan together are 2 to 25 of 100 credits of a video; the saving is small and the damage of a bad one is large.
4. **A whole video could come down from 590 to 1,630 credits to about 130 to 420** (the explainer: from 16,580 to about 1,800 to 2,900), if the cheap models need no more rounds than Sonnet. That "if" is not tested. Raw footage to a short is already there: **10 to 25 credits, really paid, all Haiku**.
5. **Half of the explainer's price can go without changing any model** (`THE WORK.md`, the text paid 79 times).

**How sure.** Prices: read on the makers' pages today. Token counts: our own logs. Who can do which work: outside tests of *similar* work, and our own tries with Haiku. **No model of another maker was tried on our work.** The video prices are sums, not measurements.

## 1. The table

Credits (1,000 = 1 dollar) for ONE typical piece, one try, at the normal price of the maker's own service, with the token counts Sonnet used. Marks: **T** tried by us, **M** measured by others on similar work, **I** inferred from that, **G** a guess.

| Work (typical size in / out, tokens) | Cheapest that can | Credits | Best | Credits | Sonnet 5.6 | Where the cheap ones fail |
|---|---|---|---|---|---|---|
| Mark the sentences of a 9-minute transcript (8,900 / 16,000) | **Haiku 5.5** **T**: 83 % and 92 % right, Sonnet 98 % and 99 % (two films marked blind) | 9 | Sonnet 5.6 **T** | 178 | 178 | "Wants a picture": of Haiku's 9, 6 were right. Take Sonnet when something will be drawn from the marks |
| Name what is on a still (3,200 / 350, a sheet) | **Haiku 5.5** **T**: the right word 67 %, Sonnet 73 % | 0.5 | Sonnet **T**, by a little | 10 | 10 | None of them knows the exact second |
| Write a script (3,000 / 6,000) | Qwen4 Max **M**: 3.27, Sonnet 3.68 (stories of 600 to 800 words) | 32 | Opus 5.6 **M** 4.54 | 132 | 66 | DeepSeek Flash -0.71, MiniMax M4 1.02, GLM 5.4 2.09: clearly worse writers. Haiku: not measured |
| Plan shots on the seconds of words (9,000 / 11,500) | Nobody measured it. Haiku or DeepSeek Flash **G** | 7 or 17 | Opus 5.6 **G** | 266 | 133 | Whether the word exists, code can check. Whether the idea is good, nobody |
| Write what draws the whole video (10,500 / 18,000) | **DeepSeek V4.1 Flash** **M**: with skills 1st of 39; web pages 1705 against Sonnet 5.5's 1771 | 25 | GPT-6.3 Astra or Opus 5.6 **M** (web pages; 5.5 stands for 5.6) | 804 or 402 | 201 | Haiku made usable films in four kinds, a poor and a plain one as explainer **T**, but there it could run and look; in the app it cannot |
| the same, a safer step | MiniMax M4 **M**: web pages 1732, with skills 58 % (Sonnet 5.6: 56 %) | 64 | | | 201 | Forced thinking, slow to start |
| Draw one of 24 shots (32,000 / 4,200) | DeepSeek V4.1 Flash **I** | 15 | Opus 5.6 **I** | 212 | 106 | Style must match 23 neighbours: nobody tests this |
| Look at a sheet of stills and judge (4,000 / 750) | **GLM 5.3 Flash** **M**: picture votes 1297, Sonnet 5.5 1285. Haiku 5.5 **I** from naming stills | 1 | Opus 5.5 1320 **M** | 31 | 16 | School questions about pictures, not "is this layout ugly". DeepSeek V4 **Pro** is blind |
| Judge a text or numbers (4,000 / 1,000) | Haiku 5.5 **G** | 0.9 | Opus 5.6 **I** | 36 | 18 | Haiku knows far fewer facts (35 % against 72 %) **M**. Good only when the facts stand in the material |
| Take a reference video apart (60 s, with sound; 3,000 out) | **Gemini 3.8 Flash** **M**: order of events 82.6 % | 16; 31 from 1 January | GPT-6.3 Astra 91.2 %, Gemini 4 Neon 88.9 % **M** | 320 to 520; 62 | takes no video | See `MODELS THAT SEE VIDEO.md`. Style and the exact second: weak in all |
| Choose among workflows and skills (short) | Haiku 5.5 **G** | about 1 | Opus 5.6 **G** | 36 | 18 | Being made in `../from a reference/`: its own trial is worth more than this row |
| Keep a long instruction exactly | **No fair test of today's models exists.** Nearest: DeepSeek V4.1 Flash with skills **M** | - | not known | - | - | On older models: all rules kept in under half the answers, for everybody |
| Fixed form the engine can read | Haiku 5.5 or GPT-6 Luna **I**: both makers enforce a given JSON form | 0.9 | the same | 0.9 | 18 | GLM, MiniMax and DeepSeek's normal route do **not** enforce it. Our program checks anyway |
| Tools in the assistant (a message: 2 to 10 credits really paid) | GPT-6.1 Terra **M**: 0.14, Sonnet 0.25 | about half of Sonnet's | Fable 5.2 0.35, GPT-6.3 Astra 0.30, Opus 5.5 0.29 **M** | 2 to 4 times Sonnet's | 6 on average **T** | **Haiku 0.01, Luna below 0, DeepSeek 0.06: do not** |
| One of 24 small workers | Haiku 5.5, GLM 5.3 Flash for looking; DeepSeek for drawing **I** | 1 to 15 | - | - | 16 to 106 | New accounts may not start 24 at once; the app runs 4 at a time |

DeepSeek at its dear hour price ($0.30 / $1.20: weekday 8 to 11 and 13 to 17 in Vietnam; also the price at Together, a US host). At night it is half.

**Three warnings about this table**
- **Cheap models write more.** On one tester's tasks MiniMax M4 wrote 182,000 tokens where GPT-6.2 Sol wrote 45,000 for a higher score. Count up to 3 times the "out" part. The video sums below do.
- **A cheap model that needs two more rounds is not cheap**, because the code must draw and the judges look again. Rounds cost time above all.
- **Sonnet's own dial is a cheaper model too.** On one tester's tasks Sonnet at LOW effort (score 46, 56 cents a task) was above every cheap model at FULL effort, and cheaper than most of them (Kimi K3.2 Flash 44, $1.64; MiniMax M4 43, $1.80; DeepSeek Flash 40, $1.17; only GPT-6 Luna, 24, cost less). Our dear agents stand on high. (Seen partly in a search result only.)

## 2. What one whole video would cost

From the real tokens of each run. "Careful mix": script, plans and judging of texts stay on Sonnet; what draws goes to DeepSeek V4.1 Flash; looking goes to GLM 5.3 Flash. Left number: as many words as Sonnet wrote. Right: three times as many. **Without the voice (about 12).**

| Kind (run) | Really paid, all Sonnet | Same, sent plainly* | Careful mix | Same mix with Haiku in place of both | Everything on Haiku |
|---|---|---|---|---|---|
| Data story (coal) | 843 | 686 | **170 to 243** | 139 to 175 | 42 to 88 |
| Data story (CO2) | 939 | 806 | **187 to 282** | 146 to 192 | 47 to 102 |
| Data story with words laid in | 762 | 589 | **210 to 261** | 190 to 217 | 38 to 77 |
| Words on screen | 874 | 689 | **137 to 211** | 101 to 137 | 44 to 85 |
| Map story | 1,626 | 1,358 | **222 to 420** | 137 to 226 | 81 to 176 |
| Screen tutorial (run 1) | 698 | 591 | **130 to 177** | 102 to 129 | 35 to 67 |
| Screen tutorial (run 2, last judge missing) | 591 | 487 | **128 to 159** | 103 to 121 | 30 to 52 |
| 2D explainer | 16,581 | 11,134 | **1,811 to 2,852** | 975 to 1,445 | 830 to 1,329 |
| Raw footage, cuts and subtitles | - | - | - | - | **10, 22, 25 (really paid)** |

\* The `claude` program pays double for text it wants to keep for an hour. In these runs hardly any of it was read again. Sent without that, the same work costs a sixth to a third less.

- "Everything on Haiku" is a floor, not an advice: Haiku's explainer was poor, and its scripts are unmeasured.
- The last two columns need no new maker and nothing to build but the choice in each agent.
- How far a user sees the difference: not known. All these films were judged by stills and by Claude only.

## 3. Where cheap models are known to fail

| Where | What is known | Which |
|---|---|---|
| Long strict instructions | At low effort with a long text it may stop early or skip a check (Anthropic's own guide). Rules forgotten: all models | Haiku 5.5 |
| Working from a skill file | 40 % against Sonnet's 56 % | GLM 5.3 Flash |
| Code to a form | "Says it is done without having run it"; web pages 1595 against 1771 | Haiku 5.5 |
| Pictures | Blind, and does not say so | DeepSeek V4 Pro |
| Pictures with an enforced form | The form is silently dropped | Qwen |
| Making things up when it does not know | 94 % of such cases MiniMax M3.1 Flash, 79 % Luna, 64 % DeepSeek Flash; 35 % Sonnet, 34 % Haiku | Keep them from facts |
| Calling tools in a talk | Nearly zero in people's votes | Haiku, Luna, GLM 5.4, DeepSeek |
| Waiting | 30 to 110 seconds before the first word with full thinking | GLM, Qwen, MiniMax, DeepSeek |

## 4. What a stranger's footage means for the choice
- **DeepSeek's own service** keeps data in China and does not promise not to train on it. The same model at a US host (Together, Fireworks, DeepInfra) is, by those hosts' own pages, not kept, and costs about the same.
- **Kimi** may train on it unless one asks. **BytePlus (ByteDance, owner of CapCut)** forbids products that compete with it: ask first. **Google** forbids apps likely used by people under 18. **Zhipu** stands on a US trade list. Each maker's page has the links.

## Where sources disagree
- DeepSeek Flash: first with skills (Vals AI; which of its builds was tested is not clear), near the bottom as a writer (Mazur, -0.71), 40 of 100 overall (Artificial Analysis). So: for files to a form, not for scripts.
- Its made-up facts: 64 % (Artificial Analysis) against 4.2 % when summing up a given text (Vectara). The second is nearer to our work.
- Price of DeepSeek Flash at Together: two readings on one day, $0.24 / $0.96 and $0.30 / $1.20. The dearer is used.
- Kimi K3.2 Flash looks best of the cheap ones on paper (web pages 1776), but its maker does not sell it by the API yet ("contact sales").

## What is missing
- Every cell with **I** or **G**. The smallest test that would turn the important ones into facts: `HOW TO TEST IT LATER.md`.
- How many tokens other makers count for the same text and pictures: taken as equal here. GLM does not publish it for pictures.
- Sonnet 5.6 is three days old: on pictures and web pages its elder 5.5 stands in.
