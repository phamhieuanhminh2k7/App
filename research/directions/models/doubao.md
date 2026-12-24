# ByteDance Seed / Doubao: which model does which of the app's work, at what price?

**The short answer**

- **Outside China (BytePlus ModelArk, Vietnam is on its list) there are four Seed models worth a try:** Seed 2.1 turbo, 2.0 pro, 2.0 lite, 2.0 mini. They are cheap: $0.10 to $0.50 per million tokens in, $0.40 to $3.00 out.
- **The two newest are not there.** Seed 2.1 pro (June) and Seed 2.2 turbo (15-16 December) were found only on Volcengine, inside China. A person abroad cannot verify an account there (companies can).
- **All take pictures and video.** A 60-second video costs about 1 US cent or less to watch. Only lite and mini also hear its sound.
- **Which one does which job is NOT proven.** No independent test was found for any of the app's kinds of work. The table below is a guess to be tried.
- **One legal catch to settle before building on it:** BytePlus's terms forbid using its services to make something that competes with BytePlus (one version adds "and its affiliates"). ByteDance owns CapCut. A video-editing app for strangers could be read as competing.

| Kind of work | Try first | Fall back | How sure |
|---|---|---|---|
| Write a script | 2.0 pro or 2.1 turbo | keep on Claude | guess |
| Mark sentences in a transcript | 2.0 mini | 2.0 lite | guess |
| One of 24 small parallel workers | 2.0 mini | 2.0 lite | guess |
| Choose among workflows | 2.0 mini or lite | 2.1 turbo | guess |
| Answer in a fixed form (JSON) | 2.1 turbo, 2.0 lite, 2.0 mini (catalog lists them) | 2.0 pro is not listed for it | maker's page |
| Keep a long instruction exactly | not known | test against Claude | no data |
| Plan shots tied to word seconds | 2.1 turbo | 2.0 pro | guess |
| Write drawing code to a strict form | 2.1 turbo | keep on Claude | weak: see "Quality" |
| Judge stills | 2.0 lite or 2.1 turbo | 2.0 pro | guess |
| Take a reference video apart (picture and sound) | 2.0 lite (hears the sound) | 2.0 mini | can it: maker's page; how well: unknown |
| Call tools in the chat assistant | 2.1 turbo | 2.0 pro | guess |

## How sure

| Part | How sure |
|---|---|
| BytePlus prices, model list, video and sound handling, countries, data rules | read on the maker's own page, 24 Dec 2026 |
| Volcengine prices | read on the maker's own page (no date shown on it) |
| Terms about competing | **search result only**; the legal pages did not load. Versions differ |
| Quality and speed | thin: a few snippets, no independent test of the app's work |

## Models and prices

### Outside China: BytePlus ModelArk (US dollars per million tokens, standard)

Source: [pricing page](https://ai.byteplus.com/ark/region:ap-southeast-1/docs/model-pricing), [model list](https://ai.byteplus.com/ark/region:ap-southeast-1/docs/model-list), [release log](https://ai.byteplus.com/ark/region:ap-southeast-1/docs/model-release-announcement), read 24 Dec 2026.

| Model id | Listed | In / cached / out | Longer prompts (128-256K) | Flex (slower, cheaper) | Batch | Context / largest answer | Takes | JSON schema listed |
|---|---|---|---|---|---|---|---|---|
| `dola-seed-2-1-turbo-260628` | Jul 2026, possibly stale | 0.50 / 0.10 / 2.50 | same price to 256K | 0.25 / 0.10 / 1.25 | none listed | 256K / 256K | text, picture, video | yes |
| `seed-2-0-pro-260328` | release log: Feb 2026 (id date March), stale | 0.50 / 0.10 / 3.00 | 1.00 / 0.20 / 6.00 | 0.25 / 0.10 / 1.50 | none listed | 256K / 128K | text, picture, video | **no** |
| `seed-2-0-lite-260428` | May 2026, stale | 0.25 / 0.05 / 2.00 | 0.50 / 0.10 / 4.00 | 0.125 / 0.05 / 1.00 | same as flex | 256K / 128K | text, picture, video, **sound** | yes |
| `seed-2-0-mini-260428` | May 2026, stale | 0.10 / 0.02 / 0.40 | 0.20 / 0.04 / 0.80 | 0.05 / 0.02 / 0.20 | same as flex | 256K / 128K | text, picture, video, **sound** | yes |
| `seed-2-0-code-preview-260328` | Apr 2026, a preview | 0.50 / 0.10 / 3.00 | 1.00 / 0.20 / 6.00 | none listed | none listed | 256K / 128K | text, picture, video | no |

- All five: tool calling yes, thinking yes. Cache storage costs $0.0083 per million tokens per hour (standard).
- Sound is priced apart: lite $3.75 in, mini $1.50 in (standard, up to 128K). About 6.25 tokens per second of sound ([page](https://ai.byteplus.com/ark/region:ap-southeast-1/docs/audio-understanding)).
- Lite has a "Fast" tier at double price.
- No peak or off-peak price for Seed. No end date for any price was found.
- BytePlus also sells DeepSeek and GLM models there (for example `deepseek-v4-1-flash-261214` from $0.15 / $0.60). Those belong on their own maker pages.

### Inside China: Volcengine Ark (yuan per million tokens, standard)

Source: [price page](https://docs.volcengine.com/docs/82379/1544106), read 24 Dec 2026.

| Model | In / cached / out | Sound in | Low-priority or batch | Sold on BytePlus? |
|---|---|---|---|---|
| Seed 2.2 turbo (`doubao-seed-2-2-turbo-261215`), new 15-16 Dec | 3.00 / 0.15 / 15.00 | 45.00 | 1.50 / 0.15 / 7.50 | not found |
| Seed Evolving (same price row) | 3.00 / 0.15 / 15.00 | 45.00 | not separately found | not found |
| Seed 2.1 pro | 6.00 / 1.20 / 30.00 | not taken | 3.00 / 1.20 / 15.00 | not found |
| Seed 2.1 turbo (up to 256K) | 3.00 / 0.60 / 15.00 | not priced | 1.50 / 0.60 / 7.50 | yes |
| Seed 2.1 lite | 0.80 / 0.16 / 2.70 | 12.00 | 0.40 / 0.16 / 1.35 | not found |
| Seed 2.0 pro (0-32K; dearer above) | 3.20 / 0.64 / 16.00 | not taken | 1.60 / 0.64 / 8.00 | yes |
| Seed 2.0 lite (0-32K) | 0.60 / 0.12 / 3.60 | 9.00 | 0.30 / 0.12 / 1.80 | yes |
| Seed 2.0 mini (0-32K) | 0.20 / 0.04 / 2.00 | 3.00 | 0.10 / 0.04 / 1.00 | yes |

- Seed 2.2 turbo: 1,024K context, 256K answer, takes text, picture, video, sound ([hol.org](https://hol.org/blog/bytedance-seed-2-2-ark-batch), not the maker).
- For scale only, at about 7 yuan to a dollar (my assumption, not checked): 2.1 turbo is about the same as BytePlus ($0.43 / $2.14); 2.0 mini output is cheaper in China; 2.0 lite input is cheaper in China up to 32K.
- There is also a Character model and a Translation model. Not looked at.

### What a job costs (our arithmetic from the BytePlus prices)

| Job | mini | lite | 2.1 turbo | 2.0 pro |
|---|---|---|---|---|
| One agent step: 8,000 tokens in, 3,000 out | $0.002 | $0.008 | $0.012 | $0.013 |
| One still picture (1,280 tokens at the default "high") | $0.0001 | $0.0003 | $0.0006 | $0.0006 |
| 60 s of video, picture only (about 23,000 tokens) | $0.0023 | $0.0058 | $0.012 | $0.012 |
| Its sound (about 375 tokens) | $0.0006 | $0.0014 | not taken | not taken |

Thinking is extra output, so real steps cost more. In the app's money, $0.01 = 10 credits.

## Video input

Source: [BytePlus video page](https://ai.byteplus.com/ark/region:ap-southeast-1/docs/video-understanding), [Volcengine video page](https://docs.volcengine.com/docs/ark/video-understanding?lang=zh), [picture page](https://ai.byteplus.com/ark/region:ap-southeast-1/docs/image-understanding). Both makers' pages agree.

- The video is cut into still frames: **1 per second** by default, settable 0.2 to 5.
- Up to **384 tokens a frame** by default (can be lowered to 64). At least 16 frames, at most 1,280.
- At most **81,920 tokens per video**.
- File: 50 MB by link or inline; 512 MB by upload (2 GB with their storage). Uploads kept 7 days by default.
- There is no separate video price: the tokens are billed as ordinary input.
- At 1 frame a second, fast cuts inside a second can be missed. For a 30-60 s short, set 2-5 frames (2 to 5 times the cost, up to the cap).
- Pictures: "high" (default) 1,280 tokens; "xhigh" up to 5,120.

## Thinking, JSON, speed

| Question | Found |
|---|---|
| Can thinking be switched off? | Yes through `thinking: disabled`, but "some models always think" ([page](https://ai.byteplus.com/ark/region:ap-southeast-1/docs/1449737)). Which Seed models: not found |
| Is thinking billed? | It counts inside the answer's length limit. An explicit price line was not found; assume billed as output |
| Strict JSON schema | `strict: true` enforces the shape, but the maker calls the feature **beta** and warns about production use ([page](https://ai.byteplus.com/ark/region:ap-southeast-1/docs/1958523)) |
| Speed | Only 2.1 turbo: 31 to 45 tokens a second on [OpenRouter](https://openrouter.ai/compare/bytedance-seed/seed-2-1-turbo) (reseller; search result only). Slow: 3,000 tokens takes about 70-100 s. Other models: not found |

## Quality: what independent measurements say

| Source | What it says | Weight |
|---|---|---|
| [Arena web-design board](https://arena.ai/leaderboard/code/webdev/overall), people voting | Seed 2.1 **pro preview** (not sold abroad): 8th at launch in June (1539), 48th in a later view (1517), 68th cited for 18 Nov (1519) | search results only; snapshots differ |
| Arena text board | Dola Seed 2.0 pro, score 1456 (11 Nov). Its rank was reported in a garbled way | search result only |
| [Artificial Analysis](https://artificialanalysis.ai/models/creators/bytedance_seed) | Lists no score for Seed 2.x; its top ByteDance model is the old Seed Code, 17 (estimated) | search result only; page did not open |
| [arXiv 2612.11833](https://arxiv.org/abs/2612.11833) (Xu, Huang, Dec 2026) | ByteDance's flagships trail US leaders; scores had to be estimated from ByteDance's own tables, which the authors discount | abstract only |
| [A UI-clicking test](https://github.com/web-infra-dev/midscene/pull/3515) | 2.2 turbo 82.5% (165 of 200) | one small test, not our work |

- **Not found for any Seed model:** instruction following (IFBench, IFEval), tool calling (BFCL, tau-bench), video understanding (Video-MME), pictures (MMMU) by an independent measurer, coding on SWE-bench or Terminal-Bench, Design Arena, vals.ai.
- **The maker says** (its own [2.0 model card](https://arxiv.org/pdf/2607.00248), seen in a search result): better at following instructions than 1.8, behind Claude at coding, and it can invent precise facts and citations. The last two matter for drawing code and for scripts.
- ByteDance published no benchmarks for 2.2 ([hol.org](https://hol.org/blog/bytedance-seed-2-2-ark-batch)).

## Where it can be reached

| Way | Notes |
|---|---|
| BytePlus ModelArk (`ark.ap-southeast.bytepluses.com`) | The real route for us. Servers: Johor and Dublin |
| Volcengine Ark | Overseas **individuals cannot verify**; company verification or BytePlus ([page](https://docs.volcengine.com/docs/account-related/basic-introduction?lang=zh)). Another help page mentions passports: the maker's pages disagree |
| [OpenRouter](https://openrouter.ai/bytedance-seed) (reseller) | 2.1 turbo $0.50 / $2.50, 2.0 lite $0.25 / $2, same as BytePlus; also 2.0 mini and code. No 2.1 pro or 2.2 seen |
| [TrustedRouter](https://trustedrouter.com/providers/byteplus) (reseller) | about 5.5% dearer; claims no zero-data-retention |
| Open weights | None for these models. Only an old small one (Seed-OSS-36B) |

**Countries** ([list](https://ai.byteplus.com/ark/region:ap-southeast-1/docs/availability)): Vietnam is listed. The **United States and mainland China are not**. Models tagged "Restricted" are excluded. Whether our app, run from Vietnam, may serve a US customer through it was **not found**. This must be asked, because customers are "anywhere".

## Terms: use inside a sold product, and CapCut

All of this is paraphrase. The BytePlus legal pages did not load, so it rests on search results.

| Document | Gist |
|---|---|
| [Customer Agreement](https://docs.byteplus.com/en/docs/legal/docs-customer-agreement), 3.5 (another result numbers it 5-4) | No use "for competitive purposes", including building a product that competes with BytePlus. It also binds **your end users**. BytePlus keeps the right to build things that compete with yours |
| [Acceptable Use Policy](https://docs.byteplus.com/en/docs/legal/docs-acceptable-use-policy) | No using outputs to train or copy rival models (BytePlus **and affiliates**). An older version also bans any commercial offering that competes with BytePlus. Do not strip AI labels; tell users they face AI |
| [AI Services terms](https://docs.byteplus.com/en/docs/legal/AI-Services-terms) | You own the output, with no promise it is original or non-infringing. You follow the AI-labelling laws. You give end users privacy notices and get consent |

- A sold product with end users is clearly expected by these terms. No ban on that was seen.
- **CapCut:** no clause naming CapCut was found. CapCut's own [terms](https://web-sg.capcut.com/clause/terms-of-service?lang=en) (15 April 2026) govern CapCut users, not API customers, and have no competitor clause. The risk is only the BytePlus wording above. Ask BytePlus in writing, or have a lawyer read the current versions.

## What happens to data sent

[BytePlus data page](https://ai.byteplus.com/ark/region:ap-southeast-1/docs/BytePlus_ModelArk_Data_Processing):

- Not used to train BytePlus's models without your permission.
- May be processed in Malaysia, Indonesia and/or the EU.
- Anything the safety filter catches is kept **180 days** in Malaysia.
- How long ordinary requests are kept, and a zero-retention option: not found.
- There is a [reward programme](https://docs.byteplus.com/en/docs/modelark/collaboration-reward-program) that gives free tokens in exchange for your data. Do not join it with customers' material.
- Volcengine's data rules were not read.

## Anthropic-compatible endpoint (pointing the `claude` program at it)

| Item | Found |
|---|---|
| Does it exist? | Yes. BytePlus has a Messages API ([page](https://ai.byteplus.com/ark/region:ap-southeast-1/docs/1449737)). Pay-per-use address `.../api/compatible` ([integration page](https://docs.byteplus.com/en/docs/modelark/integrate-third-party-tools), search result only). Coding Plan address `.../api/coding` ([page](https://ai.byteplus.com/ark/region:ap-southeast-1/docs/coding-plan-personal-ai-claude-code)) |
| Coding Plan | $10 (Lite) or $50 (Pro) a month (search result). **Not for our app:** the quota is for coding tools, not API calls; other use may get the account suspended ([page](https://ai.byteplus.com/ark/region:ap-southeast-1/docs/coding-plan-personal-plan-overview)). Its model list has no 2.1 turbo |
| What Anthropic says | It does not support routing Claude Code to non-Claude models through any gateway ([docs](https://code.claude.com/docs/en/llm-gateway)) |
| Tried by us? | No |

## Where sources disagree

| Point | One side | Other side |
|---|---|---|
| Is 2.1 pro sold abroad? | BytePlus list and price page: no | Some third-party pages speak as if Seed 2.1 (pro) were generally available, at converted dollar prices |
| Seed Evolving price | Volcengine price page: 3 / 15 yuan | A model-square search result: 6 / 30 |
| 2.2 turbo date | 15 Dec (listed on Ark) | 16 Dec (announced) |
| Foreigners on Volcengine | Account page: overseas individuals not supported | Other help pages: passport check, 1-3 days |
| Competing clause | Some versions name affiliates | The Customer Agreement result does not |
| JSON schema on 2.0 lite | Maker's list: yes | A third-party library says build 260428 rejects it (search result). **Test before relying** |

## What could not be reached or was not found

- BytePlus legal pages (they load empty), so every terms point needs reading by a person.
- Arena pages refused the reader; Artificial Analysis page did not open.
- Volcengine model list and release notes (cut off), so China ids and limits are incomplete.
- Not reachable from here by rule: YouTube, TikTok, Reddit, X, Discord.

## What is still missing

1. A yes or no from BytePlus: may a video-editing app, sold from Vietnam, with US users, use ModelArk?
2. Our own test: the app's real skills through mini, lite, turbo and pro. Above all: long instructions kept, JSON accepted by the program, drawing code that runs, stills judged.
3. Real token counts and speed from that test, with thinking off and on.
4. Whether 2.1 pro or 2.2 turbo will come to BytePlus.
5. Payment from Vietnam (card accepted?) and rate limits for a new account.
