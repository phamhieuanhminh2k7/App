# When there are keys: what is the smallest fair test?

**The answer.** Three pieces of real work we already have, six models, five tries each: 90 answers. It costs about **6 to 16 dollars** and needs no video to be made. A program counts most of it; you look at one sheet of pictures at the end, without knowing whose is whose. A fourth, small test for the models that watch video costs under 2 dollars.

**How sure.** The costs are sums from our logged tokens. The design is a proposal; nothing was built or run.

## The three pieces

| | 1. Mark a transcript | 2. Write what draws the video | 3. Judge the stills |
|---|---|---|---|
| Why this one | The cheap, short, strict kind. **The right answers exist already** | Where 78 of 100 credits go | The second largest cost; a bad judge ruins good work |
| Material | The film `johnny`: 115 pieces, marked by Claude before any agent answered. A second one: `emily`, 114 | "Words on screen", the run of 24 December: same script, same seconds of the words, same skill text | 10 sheets of stills: 6 with a known fault, 4 clean. Real faults from our runs (a letter cut off, a drawing hidden, a chart without a unit) |
| Needs from the model | text | long text to a strict form | pictures, small JSON |
| Counted by a program | pieces right of 115; pieces left out; "wants a picture" right and wrong | accepted at the first try? how many faults does the check name? how many rounds until none, at most 4? | faults found of 6; false alarms on the 4 clean ones; right form? |
| Judged by eye | nothing | the sheet of each first accepted film, names covered, by you: best to worst | nothing |
| We know already | Haiku 96, Sonnet 113 of 115 | Sonnet: 5 rounds, 465 credits | not known, not even for Sonnet |

Every question an agent was asked is kept word for word beside its run (`flow\asked\` in the video's folder), so every model gets **exactly** the same text.

## The models

| Model | Why it is in | Key needed |
|---|---|---|
| Sonnet 5.6, medium | what we use: the measure | none |
| Haiku 5.5, high | same price as the cheapest Chinese ones, nothing to build | none |
| DeepSeek V4.1 Flash, at a US host | first with skills outside | OpenRouter, or the host's |
| MiniMax M4 | the middle price, sees pictures and video | OpenRouter |
| GLM 5.3 Flash | best cheap one with pictures in votes; weak with skills | OpenRouter |
| Gemini Helium | sees and hears; Google's cheap new one | Google |

**One key from OpenRouter reaches four of the six.** It takes 5.5 % on top, and one can demand hosts that keep nothing.
Left out on purpose: Kimi K3.2 Flash (not sold by API yet), Opus 5.6 and GPT-6.3 Astra (dearer than Sonnet; the question is cheaper), Qwen4 Max (a candidate for scripts, which this test does not measure).

**The first two rows can be tested today, without any key.** If Haiku is good enough at 2 and 3, the question of other makers loses most of its weight.

## Rules that make it fair
1. The same words to every model. No repair of the text for one of them in the first round.
2. Five tries each: one lucky answer proves nothing.
3. Count what was **paid until it was accepted**, thinking and all rounds included. Not the price per token.
4. Write down the seconds until the answer is there.
5. The judge must not know whose work he sees.
6. A model that fails gets one second round with the skill corrected for it. Write both numbers down. (Others found that this is worth 14 to 27 points of 100.)
7. Write the date and the exact name of each model: this changes every month.

## What counts as "good enough"? (your decision; a proposal)

| Piece | Good enough |
|---|---|
| 1 | at least 105 of 115, none left out |
| 2 | accepted within 3 rounds in 4 of 5 tries, and your eye does not put it last each time |
| 3 | 5 of 6 faults, at most 1 false alarm |

And it must cost less than half of Sonnet's, all rounds counted. Otherwise a second maker is not worth the trouble.

## What it costs

| Model | One try of all three, 1 round for piece 2 | Five tries, up to 4 rounds, thinking up to 3 times |
|---|---|---|
| Sonnet 5.6 | about 530 credits | 2,700 to 3,900 (its thinking is counted already) |
| Haiku 5.5 | 27 | 130 to 480 |
| DeepSeek V4.1 Flash | 68 | 340 to 1,200 |
| GLM 5.3 Flash | 30 | 150 to 500 |
| MiniMax M4 | 180 | 900 to 3,000 |
| Gemini Helium | 400 | 2,000 to 7,100 |

Rough sums: 178 + 201 + 10 sheets of 15.5 for Sonnet, the others by their price. Added up: about 6 dollars at the least, 16 at the worst. Leaving out Helium, the dearest, takes off 2 to 7.

## The fourth test: does it see WHEN? (Gemini 3.8 Flash, Gemini Helium, GPT-6.3 Astra)
Six short clips made by code from films we have, each with one thing at a known second: a hard cut, one white picture, a stutter of 5 pictures, a word that comes 0.3 s late, a sound at a wrong place, a drawing that jumps. Two clean ones between. Ask: "What is wrong, and at which second?" Count: found or not, seconds off, false alarms. The clips take sounds only from our own films; nobody makes a new one. Three tries: under 2 dollars.
**It fills a hole nobody else has filled:** no published study gives the error in seconds.

## What has to be built first
- A small program that sends one kept question to one maker and writes down the answer, tokens, price and seconds. Not the app, not the engine.
- The 10 sheets with their list of faults (piece 3): chosen from our runs, the list written **before** any model answers.
- Nothing of a stranger's material goes in: the films `johnny` and `emily` are other people's public videos; only their transcripts are used, and only for this trial. If you would rather not send them, one transcript of your own does as well, once it is marked by hand.

## What this test will not tell
- Whether the scripts are good (ask people, not programs).
- Whether 24 at once works on a new account.
- Whether a viewer sees any difference in the finished film.
- What the models can do in three months.
