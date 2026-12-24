# Which of Zhipu's (Z.ai) GLM models can do which of the app's kinds of work, at what price? (read 24 December 2026)

**Two models matter.** **GLM-5.3-Flash** is the cheap all-rounder: $0.15 per million tokens in, $0.50 out, takes pictures, and ranks near Claude Haiku 5.5 for making web pages. **GLM-5.4** is the flagship: $1.40 in, $4.40 out, better at code, slow to start answering, and still below Claude's Sonnet 5.5 for web pages. Nobody independent has measured either of them on keeping a long instruction, or on judging pictures.

| Kind of work | Try first | How much we know |
|---|---|---|
| Write drawing code | GLM-5.4; GLM-5.3-Flash if the drawing is simple | Measured, but on web pages, not on our small kit |
| Write a script | GLM-5.4 | A guess. No measurement found |
| Mark sentences, fixed form, 24 small workers | GLM-5.3-Flash | A guess from price. Not measured |
| Plan shots tied to seconds | GLM-5.4 | A guess. No measurement found |
| Look at stills and judge them | GLM-5.3-Flash, against GLM-4.6V | They take pictures. How well they judge: not measured |
| Take a reference video apart | GLM-5.4 or 5.3-Flash (picture only, no sound heard) | The maker says they take video. Not measured |
| Choose a workflow | GLM-5.3-Flash | A guess |
| Keep a long instruction exactly | Unknown | Not measured for 5.4 or 5.3-Flash |
| Answer in strict JSON | Any, but **none enforces your shape**. The app must check and ask again | Read on the maker's pages |
| Call tools in a chat | GLM-5.4 or 5.3-Flash. You cannot force a tool: the model always chooses | Read on the maker's pages |

**GLM is not automatically cheaper than Claude.** Claude Haiku 5.5 costs $0.10 in and $0.50 out (requests up to 100,000 tokens; see `anthropic.md` beside this page). That is below GLM-5.3-Flash on the way in and the same on the way out.

**Three warnings.**
1. **The cheap monthly "Coding Plan" may NOT be used inside our product.** A sold app has to pay per token.
2. **Thinking cannot be switched off** on 5.4, 5.3 and 5.3-Flash. It makes them wordy and slow to start.
3. **Zhipu is on the US Entity List** (since 16 January 2025). Some customers, above all US government work, may refuse it.

## How sure
| Part | Sureness |
|---|---|
| Prices, plan rules, data terms | Read on the maker's own pages |
| Entity List | Read on the US government's page |
| Web-page rankings | One copy of each ranking, on a third-party site (the Arena site refused the reader) |
| "Which model for which work" | Mostly a guess. Nothing was tried |

## Prices (maker's page, dollars per million tokens)
Source: [Z.ai pricing](https://docs.z.ai/guides/overview/pricing), read 24 December 2026.

| Model (API id) | Out since | In | Cached in | Out | Takes | Context / largest answer |
|---|---|---|---|---|---|---|
| `glm-5.4` (flagship) | announced 23 Nov; API 2 Dec | 1.40 | 0.26 | 4.40 | text, picture, video, file | 1M / 128K |
| `glm-5.3` (older flagship) | 18 Aug | 1.40 | 0.26 | 4.40 | text | not read / 128K |
| `glm-5.3-flash` | 26 Aug | 0.15 | 0.03 | 0.50 | text, picture, video, file | 1M / 128K |
| `glm-5.3-flashx` (faster serving) | 26 Aug | 0.37 | 0.075 | 1.25 | same | 1M / 128K |
| `glm-4.7-flashx` | not found | 0.07 | 0.01 | 0.40 | text | not found |
| `glm-4.5-air` (old) | not found | 0.20 | 0.03 | 1.10 | text | not found |
| `glm-4.7-flash` | 19 Jan 2026, possibly stale | **free** | free | **free** | text | not found |
| `glm-4.5-flash` (old) | not found | **free** | free | **free** | text | not found |
| `glm-4.6v` (seeing) | not found, possibly stale | 0.30 | 0.05 | 0.90 | text, picture, video, file | 128K / not found |
| `glm-4.6v-flashx` | not found | 0.04 | 0.004 | 0.40 | same | 128K / not found |
| `glm-4.6v-flash` | not found | **free** | free | **free** | same | 128K / not found |
| `glm-5v-turbo` (seeing, code from pictures) | about 1 Apr 2026 | 1.20 | 0.24 | 4.00 | same | 200K / 128K |

- `glm-5v-turbo`: its [page](https://docs.z.ai/guides/vlm/glm-5v-turbo) is live but it is **not on the price list**. Its price and date come from price-collecting sites, seen in a search result only ([one](https://llm-stats.com/models/glm-5v-turbo)).
- Also on sale: `glm-5.2`, `glm-5.1` (1.40 / 4.40), `glm-5` (1.00 / 3.20), `glm-4.7`, `glm-4.6` (0.60 / 2.20). No reason found to choose them.
- No model newer than 5.4 was found. A [search result](https://techpilot.ai/glm-5-5/) says no GLM-5.5 was announced by 7 December.
- Release dates: [maker's release notes](https://docs.z.ai/release-notes/new-released) (up to August), [Artificial Analysis](https://artificialanalysis.ai/models/glm-5-4) (5.4 on the API).

**One example, so the prices mean something** (our own sum; thinking words come on top): a 3,500-token skill in and a 2,000-token answer out costs about 1.4 cents on GLM-5.4 and 0.15 cents on GLM-5.3-Flash.

**Other costs**
- A picture: **how many tokens it counts as is not found.** Limits: under 5 MB, at most 6000 x 6000, JPG or PNG ([API page](https://docs.z.ai/api-reference/llm/chat-completion)).
- Video: up to 200 MB, MP4, MKV or MOV. Token cost and longest length: not found.
- Sound: the models above do not list it. Speech-to-text is a separate model, about $0.0024 a minute.
- Time-of-day price or batch discount on the API: not found on the maker's price list. (Peak hours exist only in the Coding Plan.)

## How they answer
| Point | What the maker says | Link |
|---|---|---|
| Thinking off? | No on 5.4, 5.3, 5.3-Flash. You choose `low`, `high` or `max`. **Default is max**, so set it | [API page](https://docs.z.ai/api-reference/llm/chat-completion), [5.4 changes](https://docs.z.ai/guides/overview/migrate-to-glm-new) |
| Thinking off on older ones | GLM-4.6 and later have an on/off switch, except where thinking is forced | [parameters](https://docs.z.ai/guides/overview/concept-param) |
| Thinking billed? | Not found stated. Assume it is billed as output (a guess) | |
| Strict JSON | Only "JSON mode". No enforced schema | [structured output](https://docs.z.ai/guides/capabilities/struct-output) |
| Tools | Yes. `tool_choice` can only be `auto` | [API page](https://docs.z.ai/api-reference/llm/chat-completion) |

**Speed**, measured by Artificial Analysis on Z.ai's own service:

| Model | Words coming out (tokens a second) | Wait before the answer starts |
|---|---|---|
| GLM-5.4, max | 98 | about 46 s |
| GLM-5.3-Flash | 63 | about 90 s |
| GLM-5.3, low (older) | 84 | about 4 s |
| GLM-4.7-Flash, thinking | 176 | about 8 s |

Sources: [5.4](https://artificialanalysis.ai/models/glm-5-4), [5.3-Flash](https://artificialanalysis.ai/models/glm-5-3-flash), [5.3](https://artificialanalysis.ai/models/glm-5-3), [4.7-Flash](https://artificialanalysis.ai/models/glm-4-7-flash). The waits are probably at high thinking; `low` should be much shorter (not measured for 5.4 and Flash).

## Free models and their limits
- Three are free: `glm-4.7-flash`, `glm-4.5-flash`, `glm-4.6v-flash`.
- **The limit is not on any open page.** The maker's [rate-limit link](https://docs.z.ai/api-reference/rate-limit) leads into the account area.
- Third-party guides say: **one request at a time** per free model (seen in a search result only, [one](https://shahriarlabs.com/products/freelm/errors/zai-rate-limit-1302/)). If true, they cannot serve 24 parallel workers or many customers. Fine for our own tries.
- Whether free-model data is treated differently: not found.

## The GLM Coding Plan
- From $18 a month. Credits per 5 hours and per week: Lite 2,000 / 10,000; Pro 12,000 / 60,000; Max 28,000 / 140,000 ([plan page](https://docs.z.ai/devpack/overview)). Pro and Max prices: not found.
- **Not for our product.** The [subscription terms](https://docs.z.ai/legal-agreement/subscription-terms) forbid, without a separate written agreement, "directly invoking model APIs from your own applications, bots, websites, SaaS products".
- Only the subscriber may use it, only inside supported tools; breaking this can freeze the account ([usage policy](https://docs.z.ai/devpack/usage-policy)).
- Claude Code is one of the supported tools. So it is fine for the owner's own work, not for serving customers.

## Pointing the `claude` program at GLM
- **It exists:** address `https://api.z.ai/api/anthropic` ([maker's setup](https://docs.z.ai/devpack/tool/claude)).
- **Anthropic does not support it.** Its [gateway page](https://code.claude.com/docs/en/llm-gateway) says it does not support sending Claude Code to non-Claude models through any gateway. It may break with any update.
- The maker's two setup pages disagree on which GLM stands in by default: [one](https://docs.z.ai/devpack/tool/claude) says GLM-5.3-Flash, [the other](https://docs.z.ai/scenario-example/develop-tools/claude) says GLM-4.7.
- Whether a pay-per-token key (not the plan) works on that address: not found.

## Where it can be reached
- **Z.ai's own API** (contract under Singapore law).
- **Resellers and other hosts.** [OpenRouter](https://openrouter.ai/z-ai/glm-5.3-flash) (a reseller) lists GLM-5.3-Flash on many hosts, mostly $0.04 to $0.23 in and $0.13 to $0.75 out. Together, Fireworks and DeepInfra are among them.
- **Open weights** (we or a host can run them):
  - GLM-5.3-Flash: MIT licence ([Hugging Face](https://huggingface.co/zai-org/GLM-5.3-Flash)). Very free to use.
  - GLM-5.4: weights released 23 December, the maker's own licence ([licence](https://huggingface.co/zai-org/GLM-5.4/raw/main/LICENSE)). A security review is required only for businesses that resell the model itself and earn over $1 billion a year. An ordinary app that uses it inside is outside that.

## Countries
- The terms bar Iran, North Korea, Cuba, Crimea, Donetsk and Zaporizhzhia ([terms](https://docs.z.ai/legal-agreement/terms-of-use)). **Vietnam is not barred.**
- Whether a Vietnamese card can pay: not found.

## Terms for a sold product, and data
Read on the [terms](https://docs.z.ai/legal-agreement/terms-of-use) and [privacy policy](https://docs.z.ai/legal-agreement/privacy-policy), both last updated 5 December 2026.

| Question | API (business use) |
|---|---|
| May we build it into our app? | Yes. We answer for what our users do |
| May we train a competing model with it? | No |
| Do they train on our data? | No, except to stop abuse. The data agreement also names safety and fixing problems we report |
| Where is data handled? | Generally Singapore |
| How long is it kept? | As long as needed to give the service. **No fixed number of days.** Zero retention only by separate written agreement |

The consumer chat is different: there they may use content to improve their products. Other hosts have their own data terms (not read).

## The US Entity List and politics
- 16 January 2025: Zhipu (seven companies with its name) was put on the list. US technology may not be sent to them without a licence, and the answer is presumed to be no ([US government text](https://www.govinfo.gov/content/pkg/FR-2025-01-16/html/2025-00704.htm)).
- The rule is about what goes **to** Zhipu. Whether a US business may **buy** from it is a lawyer's question. Commentators say it is not forbidden by this rule (seen in a search result only).
- A US House committee report of November 2026 recommends banning Chinese AI models from federal systems and federal contract work (seen in a search result only; the [file](https://chinaselectcommittee.house.gov/sites/evo-subsites/selectcommitteeontheccp.house.gov/files/evo-media-document/2026.11.16-joint-report-prc-ai-models-signed-final-1.pdf) could not be read here). A recommendation, not a law.
- Texas is said to ban Zhipu on state devices (search result only, date unclear).

## What independent measurements say
**Making web pages** (people vote on two answers side by side). This is the closest thing to our drawing code.

| Model | Arena WebDev, 18 Dec ([copy](https://offscreenspace.com/benchmarks/lmarena-webdev)) | Design Arena Code, 24 Dec ([copy](https://www.benchleader.com/benchmarks/designarena_code)) |
|---|---|---|
| Best on the list (GPT-6.3 Astra) | 1942, 1st | 1536, 1st |
| Claude Opus 5.5 | 1819, 2nd | 1439, 9th |
| Claude Sonnet 5.5 | 1771, 5th | 1416, 15th |
| **GLM-5.4** | **1691, 22nd** | **1342, 49th** |
| GLM-5.3 | 1621, 43rd | 1338, 52nd |
| **GLM-5.3-Flash** | **1612, 49th** | **1322, 60th** |
| Claude Haiku 5.5 | 1595, 52nd | 1337, 53rd |

Claude rows are at their strongest thinking level. The two lists use different scales.

**General score** (Artificial Analysis, index v5.1.1): GLM-5.4 max 37, low 27; GLM-5.3-Flash 26; Claude Haiku 5.5 max 34, high 26 ([5.4 against Haiku](https://artificialanalysis.ai/models/comparisons/glm-5-4-vs-claude-haiku-5-5)). The same page lists Haiku 5.5 at **$0.10 in and $0.50 out**, and GLM-5.4 as costing about three times more per test task than Haiku at max. So GLM is not automatically the cheaper choice. Anthropic's own list agrees, for requests up to 100,000 tokens (`anthropic.md` beside this page).

**Following instructions (IFBench):** nothing found for 5.4 or 5.3-Flash. The older GLM-5 is listed at about 72% with thinking and 55% without (a collecting site, [seen in a search result only](https://benchmark-radar.org/benchmarks/artificial-analysis-ifbench/); possibly stale).

**Judging pictures and video:** no independent measurement found. The maker's own figures for 5.3-Flash (chart and document reading) are given in a [DataCamp article](https://www.datacamp.com/blog/glm-5-3-flash), 27 August; possibly stale.

**Where it is known to fail**
- GLM-5.4 can loop in very long thinking. Reported as the maker's own note ([collection](https://ustechautomations.com/resources/blog/glm-5-4-known-problems-marathon-thinking-loops), a company blog).
- It writes much more than similar models: about 1.7 times the middle amount on Artificial Analysis's test (same source, figures of 6 December).
- Long strict instructions, code to a strict form, pictures: **no failure reports found, and no success reports either.**

## Where sources disagree
| Point | One says | Another says |
|---|---|---|
| GLM-5.4 general score | 37 (Artificial Analysis, index v5.1.1, read today) | 42 (older index v5.0.2, [article](https://www.orcarouter.ai/blog/glm-5-4-aa-score-42)) |
| Does 5.3-Flash take video? | Maker: yes | Artificial Analysis lists text and picture only |
| Does open GLM-5.4 see? | [An article](https://flaviocopes.com/glm-5-4/): yes, a seeing part is in the files | Its [Hugging Face page](https://huggingface.co/zai-org/GLM-5.4) is labelled text only |
| Which models have JSON mode | API page: only 5.4, 5.3, 5.3-Flash | Guide page: also 5, 4.7, 4.6 |
| Is 5.3 still offered | Price list: yes | Artificial Analysis: deprecated |

## What could not be reached
- The Arena leaderboard pages (refused). Not tried again.
- The maker's rate limits (inside the account area).
- Two news pages about the company (refused). The House report's text (could not be turned into words here).
- YouTube, Reddit, X, Discord: walls, not tried. So users' own complaints are thin.

## What is still missing
- **A try of our own:** one real skill, one real drawing job and one set of stills, on 5.3-Flash and 5.4, next to Claude Haiku and Sonnet. This is the only way to know about long instructions, the strict form and picture judging.
- How many tokens a picture costs.
- The real limits of the free and paid keys (needs an account).
- Whether a Vietnamese card can pay.
- A lawyer's word on the Entity List, if US business customers are wanted.
- The data terms of the US and EU hosts that run the open weights, which may be the way around the China question.
