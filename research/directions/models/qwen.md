# Which of Alibaba's current Qwen models can do which of the app's kinds of work, at what price?

## The answer

**On paper, Qwen covers every kind of work the app has, at a fraction of a top model's price. None of it has been tried by us.**

| The app's work | The Qwen model to test first | Price per million tokens, in / out (USD, Singapore) |
|---|---|---|
| Hard thinking: script, choosing a workflow, a long exact instruction, drawing code | **qwen4-max** (the best one) | 1.50 / 4.50 |
| The same, cheaper | **qwen3.7-plus** | 0.40 / 1.60 |
| Marking sentences, planning shots, fixed-form answers, the 24 small workers, chat with tools | **qwen3.8-flash** | 0.15 / 0.47 |
| The cheapest workers | **qwen4-35b-a3b** (open, free to copy) | 0.06 / 0.36 |
| Judging stills | qwen3.8-flash or qwen3.7-plus | as above |
| Taking a reference video apart WITH its sound | **qwen3.8-omni-flash** (the newest one that hears) | 0.15 / 0.47 |

What you give up:

- **Slow.** The thinking models often wait about 50 to 110 seconds before the first word of the answer (measured, thinking on). Thinking can be switched off.
- **Talkative.** They write far more while thinking than similar models, and that is paid for. The low price per token is not the price per job.
- **Weaker than the best.** qwen4-max scores 39 on one well-known independent scale. A [reseller page](https://cheapestinference.com/blog/qwen4-max/) quoting it puts Claude Opus 5.5 at 59 on an earlier version of the same scale. So do not expect Opus quality.
- **Not inside the `claude` program with Anthropic's support.** Alibaba offers the door; Anthropic says it does not support it.

## How sure

| Claim | How sure |
|---|---|
| Model names, list prices, picture and video limits, strict JSON, data rules | Read on Alibaba's own pages, 24 December 2026 (through a tool that summarises the page) |
| Speed and test scores | Independent, mostly one source (Artificial Analysis) |
| Which model fits which work | **My guess from the numbers above. Nothing was run.** |

## The models

Prices are list prices in USD per million tokens, **Singapore (international)**. Read 24 December 2026 on [Alibaba's price page](https://www.alibabacloud.com/help/en/model-studio/model-pricing) (no date shown there for each price).

| API id | Released | In | Cached in | Out | Sees pictures / video / hears | Strict JSON | Context |
|---|---|---|---|---|---|---|---|
| `qwen4-max` | 16 Nov 2026 | 1.50 | own price, not found | 4.50 | yes / yes / no | yes | about 1M |
| `qwen3.8-max` (older top; `-0902` too) | 3 Aug / 2 Sep | 2.00 | not found | 6.00 | yes / yes / no | yes | 1M |
| `qwen3.7-plus` | June 2026, possibly stale | 0.40 up to 256K; 1.20 above | about 0.04 to 0.08 (10 to 20% rule) | 1.60; 4.80 above | yes / yes / no | yes | 1M |
| `qwen3.8-flash` | 26 Aug 2026 | 0.15 | own price, not found | 0.47 | yes / yes / no | yes | 1M |
| `qwen3.7-flash` | July 2026, possibly stale | 0.03 up to 32K; 0.10 to 256K; 0.20 above | 10 to 20% rule | 0.13; 0.40; 0.80 | yes / not checked / no | yes | 1M |
| `qwen4-35b-a3b` (open) | 4 Dec 2026 | 0.06 | own price, not found (a reseller shows 0.003) | 0.36 | yes / yes / no | JSON mode only (not on the strict list) | 1M |
| `qwen3.8-27b` (open) | 14 Aug 2026, possibly stale | 0.50 | not found | 3.00 | yes / yes / no | JSON mode only | 262K, can be stretched to 1M |
| `qwen3.8-omni-flash` | 18 Sep 2026 | 0.15 | 0.016 | 0.47 | yes / yes / **yes**; answers in text | JSON mode only | not found |
| `qwen3.5-omni-plus` (can speak) | March 2026, stale | 1.40; sound 11 | not found | text 8.30; speech 44 | yes / yes / yes | JSON mode only | not found |
| `qwen3.5-omni-flash` | March 2026, stale | 0.40; sound 3 | not found | text 2.20; speech 11.90 | yes / yes / yes | JSON mode only | not found |
| `qwen3-vl-plus` (old "seeing" line) | 2025, stale | 0.20 to 0.60 by length | not found | 1.60 to 4.80 | yes / yes (no sound) / no | JSON mode only | up to 256K priced |
| `qwen3-coder-flash` (old "coder" line) | July 2025, stale | 0.30 to 1.60 by length | not found | 1.50 to 9.60 | no / no / no | JSON mode only | up to 1M |

Notes on the table:

- **The lines have merged.** The newest Max, Plus and Flash see pictures and video themselves. There is no Qwen4 "VL" or "coder" model on the price list. `qwen3-coder-plus` and `-next` are not on it.
- **Largest answer:** qwen4-max 131,072 tokens without thinking, 262,144 with thinking and answer together ([Alibaba's Claude Code page](https://www.alibabacloud.com/help/en/model-studio/claude-code)). qwen4-35b-a3b 65,536 (reseller, [OpenRouter](https://openrouter.ai/qwen/qwen4-35b-a3b), seen in a search result only). Others: not found.
- **qwen3.7-plus** is marked "limited-time 20% discount", no end date. The bill may be lower than the list.
- **Cache:** the general rule is 10% of the input price for a cache you set yourself (125% to write it) and about 20% for automatic cache. The newest models have their own ratios, shown only in Alibaba's console ([cache page](https://www.alibabacloud.com/help/en/model-studio/context-cache)).
- **Batch** (not live, half price): listed for qwen3.8-max, qwen3.7-plus, qwen-plus, qwen-max, qwen-flash and some open models ([batch page](https://www.alibabacloud.com/help/en/model-studio/batch-interfaces-compatible-with-openai)). Not for qwen4-max or qwen3.8-flash on that list.
- **Night prices:** none for Singapore.
- **Free start:** 1 million tokens for several models, Singapore only. See the warning about trial output below.
- **Thinking:** on by default on qwen4-max and can be switched off. Thinking is paid as output. qwen3.5-omni has no deep thinking.
- **Tool calling:** yes on qwen4-max, qwen3.8-flash, qwen3.7-plus and qwen3.8-omni-flash (maker's pages). Others: not checked.

### Singapore against mainland China (in / out)

The app would sell to strangers, so Singapore is the one that counts. China is shown for comparison.

| Model | Singapore | Beijing |
|---|---|---|
| qwen4-max | 1.50 / 4.50 | 1.41 / 4.24 |
| qwen3.8-max | 2.00 / 6.00 | 1.65 / 4.95 |
| qwen3.7-plus (short) | 0.40 / 1.60 | 0.28 / 1.10 |
| qwen3.8-flash | 0.15 / 0.47 | 0.11 / 0.38 |
| qwen4-35b-a3b | 0.06 / 0.36 | 0.057 / 0.34 |
| qwen3.8-27b | 0.50 / 3.00 | 0.42 / 1.70 |

There is also a cheaper "Global" variant of some models (for example qwen3.8-flash 0.11 / 0.38). There the computing can run anywhere, mainland China included or not depending on the region chosen ([regions](https://www.alibabacloud.com/help/en/model-studio/regions)).

## What pictures, video and sound cost

Rules from [the vision page](https://www.alibabacloud.com/help/en/model-studio/vision) and [the omni page](https://www.alibabacloud.com/help/en/model-studio/qwen-omni):

- A picture: one token for each block of 32 x 32 pixels, plus 2.
- Video: frames are taken (2 a second by default, can be set from 0.1 to 10) and counted like pictures, in pairs.
- Sound: **7 tokens a second** on qwen3.8-omni-flash.
- **qwen4-max, 3.8-flash and 3.7-plus do NOT hear the sound of a video.** Only the Omni models do.
- Video up to 2 hours and 2 GB by web link; under 10 MB if sent inside the request.

My own calculation from those rules (not measured):

| Job | about tokens | qwen3.8-flash / omni-flash | qwen4-max |
|---|---|---|---|
| Look at one upright still, 1080 x 1920 | 2,000 | $0.0003 | $0.003 |
| Watch a 30 s video | 19,000 | $0.003 | $0.03 |
| Also hear it (omni only) | +210 | almost nothing | cannot |
| One agent job: 8,000 in, 3,000 out, no thinking | 11,000 | $0.0026 | $0.026 |

In the app's credits (1000 = 1 dollar) the last line is about 3 credits on Flash and 26 on Max. Thinking can multiply it several times.

## Strict answers

- **Enforced JSON form** (`json_schema`, strict): qwen4-max, qwen3.8-max and Flash, qwen3.7 Max, Plus, Flash ([structured output](https://www.alibabacloud.com/help/en/model-studio/qwen-structured-output)).
- **Only "JSON mode"** (valid JSON, your form not guaranteed): Omni, VL, coder, open models.
- A model that does not enforce it gives **no error**: it quietly falls back to JSON mode. The same happens, the page says, when the input is multimodal. So a picture-judging agent must have its answer checked by the program.
- With thinking on: the page is not clear. Test it.

## Independent measurements

| Kind of work | What was measured | Who, when |
|---|---|---|
| General ability | qwen4-max 39 (49.5% on Terminal-Bench 4.1); qwen4-35b-a3b 24 (14 without thinking) | [Artificial Analysis](https://artificialanalysis.ai/models/qwen4-max), index v5.1.1, read 24 Dec |
| Keeping an exact instruction (IFBench, higher is better) | qwen3.7-plus 78%; qwen3.8-27b 79.9%. **None for qwen4-max or 3.8-flash** | [Artificial Analysis](https://artificialanalysis.ai/models/qwen3-7-plus); Olares (seen in a search result only, [page](https://www.olares.com/benchmarks/models/qwen3.8-27b)) |
| Drawing code (people vote on web pages made) | qwen4-max 6th at launch (preliminary); later #10 of 162 for plain HTML | Code Arena, Nov to Dec, seen in search results only ([summary](https://digg.com/ai/cku9qn3q)) |
| Reading pictures (MMMU-Pro) | 3.8-max 83%; 3.7-plus 80%; 3.8-flash-next 79%; 3.8-27b 76% | Artificial Analysis |
| Understanding video | qwen4-max 68.1% against Claude Opus 5.5 74.8% (Video-Index) | seen in a search result only; who measured not confirmed |
| Tools in a chat | 3.7-plus: 93% telecom test, 17.5% banking test. 3.8-max 47.8% and 3.8-flash-next 45.4% banking | Artificial Analysis (tau-bench family) |

**Speed** (Artificial Analysis, on Alibaba's service, thinking on):

| Model | Tokens a second | Wait for the first answer word |
|---|---|---|
| qwen4-max | 86 | 70 s |
| qwen3.7-plus | 58 | 51 s |
| qwen3.8-flash-next (a sibling; 3.8-flash itself not found) | 92 | 68 s |
| qwen4-35b-a3b | 99 | 47 s; **2.6 s with thinking off** |
| qwen3.8-27b | 62 | 108 s; 4 s with thinking off |

**Where it is known to fail**

- Very talkative: qwen4-max 119,000 output tokens per test task against a middle value of 63,000. qwen4-35b-a3b 278,000 against 88,000 (Artificial Analysis).
- Makes things up in selling text: in a small test, 4 of 10 copywriting answers added a delivery, returns or origin claim nobody gave ([aiwiz](https://aiwiz.uk/blog/qwen-4/), one blog, small sample). The same test passed all 16 marketing jobs after a human looked.
- Long strict instructions, code written to our own small kit, judging our stills: **not found**. Only a try of our own can answer.

## Where it can be reached

- **Alibaba Cloud Model Studio**, Singapore address. Also Japan, Germany, US, Hong Kong, Beijing; keys do not carry across.
- **Resellers:** OpenRouter lists qwen4-35b-a3b at 0.06 / 0.36, with other figures on other pages of the same site (seen in search results only).
- **Open weights:** qwen4-35b-a3b and qwen3.8-27b are Apache 2.0 (free for a sold product) ([Hugging Face](https://huggingface.co/Qwen/Qwen4-35B-A3B)). The very big open qwen3.8 needs a paid licence above 50 million dollars yearly income; the open Flash-Next has Qwen's own licence ([Wikipedia](https://en.wikipedia.org/wiki/Qwen), second-hand). qwen4-max is closed.
- **Vietnam:** no block found, and no statement that it is allowed either.

## Terms and data

| Question | What Alibaba says (paraphrased) | Link |
|---|---|---|
| Who owns the output? | Alibaba does not claim it. | [Product terms 4.48](https://www.alibabacloud.com/help/en/legal/latest/alibaba-cloud-international-website-product-terms-of-service-v-3-8-0) |
| Use in a sold product? | Allowed within law and their rules. You must make your end users agree to the terms and get any needed consent. | same |
| Forbidden | Using it or its output to build something that competes with Alibaba Cloud, without permission. | same |
| Training on your data? | Not without your permission. | same; [retention policy](https://www.alibabacloud.com/help/en/model-studio/data-retention-policy) |
| How long is data kept? | Prompts and answers at most 30 days (longer if law or security needs). Stored files until you delete them. Blocked content and safety logs up to 2 years. Content is always safety-checked. | [retention policy](https://www.alibabacloud.com/help/en/model-studio/data-retention-policy), 22 Dec 2026 |
| Keep nothing? | "Zero data retention" exists for business customers who ask; not for batch. | same |
| Where stored? | In the region you use (Singapore). The computing may run in other countries outside mainland China. | [regions](https://www.alibabacloud.com/help/en/model-studio/regions) |

**Warning on free trials:** one Alibaba page says text made in a trial may only be used to judge the model, not commercially ([service notes](https://help.aliyun.com/en/model-studio/bailian-service-notes)). Do not sell anything made on free trial use before reading it.

## Can the `claude` program be pointed at it?

- **Yes, technically.** Alibaba has an Anthropic-compatible address: `https://dashscope-intl.aliyuncs.com/apps/anthropic` (no `/v1`). Its pages give the settings for Claude Code ([setup](https://www.alibabacloud.com/help/en/model-studio/claude-code), [messages](https://www.alibabacloud.com/help/en/model-studio/anthropic-api-messages)).
- It takes tool calls, pictures, video, caching, thinking off, and a strict JSON form (strict only on Qwen 3.7 and 3.8 series and some others; the page does not name qwen4-max there).
- Differences: no model list, so names are typed by hand.
- **Anthropic says** it does not support sending Claude Code to non-Claude models through any gateway ([Claude Code docs](https://code.claude.com/docs/en/llm-gateway)). It may break with an update.
- Alibaba's subscription "Coding Plan" keys are for coding tools only. For a sold app use pay-as-you-go. (Seen in a search result only.)

## Where sources disagree

| Thing | One says | Another says |
|---|---|---|
| qwen4-max ability score | 39 (Artificial Analysis, index v5.1.1) | 43 (same maker, older index v5.0.2, [quoted here](https://cheapestinference.com/blog/qwen4-max/)). Likely the version, not confirmed |
| qwen4-max time per test task | 23.3 minutes | 15.8 and 20.2 minutes on other sites |
| Keeping nothing (zero retention) | Alibaba's policy of 22 December: offered to business customers | Older third-party pages: not offered. The maker's newer page is taken |
| Anthropic address | a workspace address `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/apps/anthropic` | the general `dashscope-intl` one. Alibaba's page shows both |
| Strict JSON with pictures | The newest models are on the strict list, and they see pictures | The same page says input with pictures or video falls back to plain JSON mode. Test it |

## What could not be reached

- Alibaba's console (cache prices of the newest models, discount end dates, real bills): needs an account.
- Arena's leaderboard page refused the reader. Its numbers here are from search results.
- Artificial Analysis pages for qwen3.8-flash and for Alibaba as a whole: not there.
- The full product terms were read only in the Model Studio part.
- Reddit, X, YouTube: walls, not tried.

## What is still missing

1. A try of our own: one skill of 2,000 words, each kind of work, on qwen4-max, qwen3.8-flash and qwen4-35b-a3b, against Claude. Count the cost per job with thinking, not per token.
2. The real wait with thinking off or low, from Vietnam.
3. Whether strict JSON holds with a picture in the request and with thinking on.
4. Independent scores for qwen3.8-flash (instructions, tools) and any score for qwen3.8-omni-flash.
5. Speed limits per account (how many of the 24 workers may run at once): not looked up.
6. Vietnam: confirm at sign-up, and which payment cards are taken.
7. Voice and speech models (qwen-audio 3.1) and picture or video makers: outside this page.
