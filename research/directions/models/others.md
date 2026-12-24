# Which cheap models from the OTHER makers are worth testing?

Read on 24 December 2026. Prices are US dollars per 1 million tokens (a token is about 3/4 of a word).

## The answer

Test these four. This is a shortlist for a trial, not a winner: none was tried in the app.

| Order | Model (OpenRouter id) | Price in / out | Why test it | What it costs you (sacrifice) |
|---|---|---|---|---|
| 1 | **Meta Muse Ember 1.1** (`meta/muse-ember-1.1`) | $0.07 / $0.35 | Cheap, sees pictures, strong score for its price, good web-code ranking, clear "no training" terms, maker says nothing extra for long prompts | Slow to start (about 15 s). Wordy. Your end users must be 18+, and you must show a privacy policy |
| 2 | **Mistral 5 Flash** (`mistralai/mistral-5-flash`) | $0.21 / $0.60 at Mistral ($0.105 / $0.30 on OpenRouter) | Highest score in this table (mostly the maker's own reporting), sees pictures, European | A week old, called "preview". Preview models may fall under looser data rules |
| 3 | **Tencent Hy4 flash** (`tencent/hy4-flash`) | $0.07 / $0.28 | The most used model here. Cheap. Sees pictures. Several hosts, some keep no data | Much weaker on independent tests. Long wait before the first answer (39 s with thinking) |
| 4 | **Xiaomi MiMo-V2.6-Flash** (`xiaomi/mimo-v2.6-flash`) | $0.14 / $0.28 | Good score, half price in batch, Claude-style connection documented by Xiaomi | Very slow on Xiaomi's own service (39 tokens a second, 51 s to start). Data terms only partly clear |

Kept as spares: **StepFun Step 5** ($1.00 / $2.70, about 4 to 14 times dearer), **Meituan LongCat-2.5** ($0.30 / $1.20 "for a limited time", no independent score found), **Amazon Ergo** (new on 1 December, $1 / $3).

Not worth testing now for cheap work: **xAI Grok** (no cheap or fast model on the public service any more; cheapest $1.25 / $2.50), **NVIDIA Nemotron 3.5 Super VL** (cheap and very fast but a low score), **Ant Ling 3.2 Flash** (very wordy, so dear per job), **Amazon Nova** (old family; Amazon says it is no longer its front line), **Baidu ERNIE** (only a "preview" found, no independent score), **Kuaishou KAT** (coding only, nothing new found).

## How sure

| Claim | How sure |
|---|---|
| Meta, Mistral, Xiaomi, xAI prices | Read on the maker's own page |
| Tencent price | One news report and several resellers agree. Tencent's own page not read |
| What people use most | One OpenRouter page plus one tracker that agree on the order |
| Quality scores | Weak. One index, partly seen only in search results. Index versions may differ |
| Which is good for YOUR kinds of work | A guess. Nothing was measured on long instructions plus strict forms |

## One table for all

| Model | Released | In / cached / out | Sees pictures / video | Context / longest answer | Tools / forced form | Independent score* | Speed (tokens a second) |
|---|---|---|---|---|---|---|---|
| Muse Ember 1.1 | 8 Dec | $0.07 / $0.002 / $0.35 | yes / not stated | 1M / not found | yes / form setting accepted | 37 | 285, first answer 14.5 s |
| Mistral 5 Flash | 17 Dec | $0.21 / $0.025 / $0.60 | yes / not found | 1M / 256K (one source) | yes / yes (search result) | 40.4 (as reported by Mistral) | not found |
| Hy4 flash | 16 Nov | $0.07 / $0.003 / $0.28 | yes / not found | 262K to 1M by host / 64K | yes / form setting accepted | 22 | 125 (60 to 190 by host) |
| MiMo-V2.6-Flash | 21 Sep (possibly stale) | $0.14 / $0.0028 / $0.28; batch half | yes / not found | 1M / not found | yes / form setting accepted | 38 | 39, first answer 51 s |
| Step 5 | about 30 Nov | $1.00 / $0.05 or $0.10 / $2.70 | yes / yes (OpenRouter, search) | 1M / 64K | yes / form setting accepted | 37 | 164, first answer 25 s |
| LongCat-2.5 | 2 Nov | $0.30 / $0.006 / $1.20 (limited time) | not confirmed | 1M / 128K or 256K | not found | not found | not found |
| Amazon Ergo | 1 Dec | $1 / not found / $3 | not found | not found | not found | not found | not found |
| Nemotron 3.5 Super VL | 15 Oct | $0.15 / not found / $0.50 (hosts $0.06 to $0.90) | yes / not found | 1M / not found | yes / form setting accepted | 13 | 368 |
| Ling 3.2 Flash | 5 or 7 Dec (13 Nov on OpenRouter) | $0.30 / $0.06 / $0.90 | yes / yes | 1M / not found | yes / form setting accepted | 30 | 114, first answer 32 s |
| ERNIE 5.5 Flash Preview | not found | $0.28 / $0.028 / $1.13 (resellers, trackers) | not found | not found | not found | not found | not found |
| Grok 4.3 (cheapest Grok) | older (possibly stale) | $1.25 / $0.20 / $2.50; batch 20% off | not checked | 1M / not found | not checked | first on instruction-following, 83.3% | not found |
| Nova 2 Lite | older (possibly stale) | $0.30 / $0.075 / $2.50; batch half (resellers) | not checked | not checked | not checked | not looked up | not found |

\* "Artificial Analysis Intelligence Index", a general test mix. Higher is better. It does **not** test your kinds of work. Scores are at the highest thinking setting where one is named (Muse, Mistral), which is slower and wordier.

- **Sound** is not taken as input by any of these as far as found. Treat as "no" until checked.
- **Price of one picture:** not found for any. Pictures are normally counted as input tokens.
- **"Form setting accepted"** means the model takes the setting that asks for JSON. Whether the form is truly forced was **not** confirmed for any.
- **Thinking off:** Hy4 has a no-thinking mode. For the others: not found.
- To feel the price: 1,000 jobs of 5,000 tokens in and 4,000 out on Muse Ember cost about $1.75 before thinking and wordiness (my sum).

## By kind of work

| Kind of work | What is known |
|---|---|
| Drawing code | Design Arena (people vote on results), about 16 to 23 Dec, search result only: Muse Ember 1.1 about 1440 (another snapshot 1407), MiMo-V2.6-**Pro** 1310 (older), Hy4 flash 1274. Top model 1533. Not the Flash of MiMo |
| Long strict instructions | No score found for any of the four picks. This is the biggest hole |
| Looking at stills | Only Step 5 has a figure found: 76% on MMMU-Pro, a picture test |
| Tool calls, chat | All take tools. No independent tool score found. Hy4 is weak on Terminal-Bench (11 to 17%) |
| 24 parallel workers | Meta's limit for most thinking models: 3,000 calls and 4M tokens a minute (its page). Others not found |
| Made-up facts | Muse Ember: about 24% on a made-up-answer test |

## What people really use most (OpenRouter)

Day figures from a tracker, dated 24 December 2026 (last 24 hours, and 30 days). OpenRouter's own weekly page shows the same names on top but **no date**. It counts tokens, not users or money, and only OpenRouter.

| # | Model | Last 24 h | 30 days |
|---|---|---|---|
| 1 | DeepSeek V4.1 Flash (14 Dec) | 15.4T | 159T |
| 2 | DeepSeek V4.1 Flash (17 Oct) | 4.6T | 325T |
| 3 | DeepSeek V4.1 Flash (10 Sep) | 1.7T | 54T |
| 4 | OpenAI GPT-6 Luna | 1.2T | 34T |
| 5 | GLM 5.3 Flash | 1.1T | 49T |
| 6 | **Tencent Hy4 flash** | 0.99T | 49T |
| 7 | **Meta Muse Ember 1.1** | 0.97T | 31T |
| 8 | Kimi K3.1 Pro | 0.84T | 24T |
| 9 | Claude Opus 5.5 | 0.82T | 38T |
| 10 | Claude Haiku 5.5 | 0.50T | 14T |
| 11 | **Mistral 5 Flash** | 0.47T | 2.3T |
| 12 | Jev 1.13 (TypeSafe) | 0.46T | 15T |

(T = million million tokens.) OpenRouter's weekly top ten also had NVIDIA Nemotron 3.5 Super VL in its **free** form at 10th.

A finding nobody named: **Jev** (TypeSafe AI) writes no text. It only answers typed questions with fixed values, listed at about $0.04 in and nothing out. It might suit "mark this sentence" or "choose a workflow". Seen in search results only.

## Where to reach them, data, and selling a product

| Maker | Own service / open to download / Claude-style connection | Data you send |
|---|---|---|
| Meta | Yes / Ember not / yes, `api.meta.ai` (search result) | Standard service: not used for training. Kept "as needed", no number of days. Contributor service: used for training |
| Mistral | Yes / yes (licence needs a deal above $1 billion group revenue) / not found | Opt-out of training exists. "Preview" and "Labs" models may train unless zero-retention is on (a third-party summary) |
| Tencent | TokenHub / not confirmed for Hy4 / not confirmed | Up to 30 days unless zero-retention is switched on (search result). Unclear whether these terms cover Hy4 |
| Xiaomi | Yes / yes (MIT) / yes, `api.xiaomimimo.com/anthropic` | No training on your **text** without consent. Pictures not mentioned. No number of days |
| StepFun | Yes / not found / not found | Two third-party reads disagree; one says its terms allow training. Avoid for customers' data until read |
| Meituan | Yes / not found / yes, `api.longcat.chat/anthropic` (guide) | Not found |

- **Meta's terms** (dated 2 December): you may build it into a sold product. You may not resell access to the model, or reach others through it, without written permission. You answer for your users.
- **Vietnam or other country limits:** not found for any maker. Meta has a country list in a separate policy that was not read.
- **Claude-style connection:** Anthropic says it does not support pointing Claude Code at models that are not Claude, through any gateway. It can be done; you carry the breakage. Source: https://code.claude.com/docs/en/llm-gateway

## OpenRouter itself (a reseller: one account for all these models)

| Question | Answer |
|---|---|
| Fee | 5.5% when you buy credit (at least $0.80); 8% on the Business plan. Model prices passed through |
| Your own maker keys | No fee up to $25,000 a month at list price, then 5% |
| Credit | Dies after 365 days. Refund only within 24 hours, fee not refunded |
| In a sold product | Terms (31 August) allow use inside your product. They forbid **reselling model access** or building a competing service. You answer for your users. Age 18+ |
| Countries | Some model makers bar some countries. Getting around it with a VPN is a serious breach |
| Its own storage | Does not keep prompts or answers unless you opt in. It may sample a few, anonymously, to sort them. It keeps counts and timings |
| Hosts that keep no data | "Zero data retention" on every plan: per account or per request (`provider.zdr: true`). You can also refuse hosts that train. For Hy4, Vercel lists Fireworks as zero-retention and Tencent Cloud as not |

That the app's use is "not reselling" is **my reading**, not legal advice.

## Where sources disagree

- **Mistral 5 Flash price:** Mistral's docs $0.21 / $0.60. OpenRouter $0.105 / $0.30 at Mistral (and $0.084 / $0.24 as "Contributor", which likely means your data is used). One site says $0.10 / $0.30.
- **Step 5 cached price:** $0.05 or $0.10.
- **Nemotron price:** $0.10 / $0.40, $0.15 / $0.50 or $0.23 / $0.57.
- **Hy4 context:** 262K on some hosts, 1M on Tencent.
- **Usage totals:** trackers give different numbers for the same models.

## What is still missing

- Any measure of **long instructions kept exactly** and **truly forced JSON** for these models. Only a trial in the app can answer it.
- Tencent's, StepFun's, Meituan's and Baidu's own price and terms pages.
- Price per picture, largest answer for several, limits by country.
- Muse Ember's and Mistral's rules for free or "contributor" hosts when reached through OpenRouter. Check the host before sending customer data, and do not use free forms in the product until their terms are read.
- Not checked: smaller Mistral 5 Nano ($0.105 / $0.30), Meta's open Muse Glimmer, StepFun's smaller models, a model "Carina 60B" seen on one price list (maker not found).
- Could not be opened: Artificial Analysis pages for Hy4, Mistral 5 Flash, LongCat (not found errors); Amazon's price tables.

## Links (all read 24 December 2026)

Usage: https://openrouter.ai/rankings · https://tokenmaxxing.com/openrouter-rankings

Prices and terms, makers: https://dev.meta.ai/docs/pricing-rate-limits · https://dev.meta.ai/legal/terms-of-service · https://docs.mistral.ai/inference/pricing · https://mimo.mi.com/docs/en-US/price/pay-as-you-go · https://privacy.mi.com/XiaomiMiMoPlatform/en_GB/ · https://docs.grok.com/developers/pricing

News and resellers: https://technode.com/2026/11/16/tencent-launches-hy4-flash-cutting-ai-task-costs-by-95-in-internal-tests/ · https://vercel.com/ai-gateway/models/tencent/hy4-flash · https://openrouter.ai/meta/muse-ember-1.1 · https://openrouter.ai/tencent/hy4-flash · https://openrouter.ai/mistralai/mistral-5-flash · https://openrouter.ai/stepfun/step-5 · https://openrouter.ai/inclusionai/ling-3.2-flash · https://www.geekwire.com/2026/12/01/amazon-shifts-ai-strategy-with-new-open-weights-ergo-model-and-faster-trainium3sr-system/ (search result only)

Scores: https://artificialanalysis.ai/models/muse-ember-1-1 · https://artificialanalysis.ai/models/mimo-v2-6-flash · https://artificialanalysis.ai/models/step-5 · https://artificialanalysis.ai/models/nemotron-3-5-super-vl · https://artificialanalysis.ai/models/ling-3-2-flash · https://artificialanalysis.ai/evaluations/ifbench · https://www.benchleader.com/models/hy4-flash · https://www.benchleader.com/benchmarks/designarena_code

OpenRouter: https://openrouter.ai/pricing · https://openrouter.ai/terms · https://openrouter.ai/docs/faq · https://openrouter.ai/docs/guides/privacy/provider-logging · https://openrouter.ai/docs/guides/privacy/data-collection
