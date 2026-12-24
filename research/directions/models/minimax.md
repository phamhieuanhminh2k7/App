# Which of MiniMax's current language models can do which of the app's kinds of work, at what price?

## The answer

MiniMax sells two current language models. A third, older one is still on sale. All three take **text, pictures and video**.

| Model | For the app | Price per million tokens: in / cached / out | One typical step (my sum) |
|---|---|---|---|
| **MiniMax-M4** (3 Dec 2026) | the harder work: plan shots, write drawing code, judge, take a video apart | $0.80 / $0.05 / $3.10 | about 20 credits (2 cents) |
| **MiniMax-M3.1-Flash** (19 Oct 2026) | the cheap work: 24 small workers, sorting, marking, choosing. Every answer must be checked | $0.15 / $0.015 / $0.60 | about 4 credits (under half a cent) |
| MiniMax-M3 (older, listed "legacy") | the only one whose thinking can be switched off | $0.30 / $0.06 / $1.20 | about 8 credits |

"One typical step" = 10,000 tokens in, 4,000 out, nothing cached. Thinking is billed as output and cannot be switched off on M4 and Flash, so a real step may write far more than 4,000.

Four things to know before using it:

1. **No enforced answer form is documented.** Nothing on the maker's pages promises that an answer will match a JSON schema. The app must check every answer and ask again.
2. **The cheap model makes things up.** When M3.1-Flash did not know a fact it guessed almost every time (about 94%, Artificial Analysis).
3. **The monthly plans are for one person, not for a product.** A sold app pays per token.
4. **Nobody has measured the things that matter most to us** (keeping a long instruction exactly, filling a strict form). This needs our own test.

| Kind of work | Model to try | What is known |
|---|---|---|
| Write a script | M4 | no independent writing score found |
| Mark sentences in a transcript | Flash | no direct measurement |
| Plan shots tied to word seconds | M4 | no direct measurement |
| Write drawing code (JS/Python) | M4 | good on web-code votes; middling on hard coding tests |
| Look at stills and judge | M4 or Flash | both about 80% on a picture-understanding test; taste not measured |
| Take a reference video apart | M4 | takes video (up to 30 minutes); quality on video not measured |
| Choose among existing workflows | Flash | risk: guesses instead of saying "none fits" |
| Keep a long instruction exactly | unknown | no measurement found |
| Answer in a fixed form | any, with a checker | not enforced |
| Call tools in a chat assistant | M4 | tools work; you cannot force a named tool |
| One of 24 small parallel workers | Flash | 200 requests a minute allowed |

"Model to try" is my suggestion from the facts below, not a tested result.

## How sure

| Fact | How sure |
|---|---|
| Prices, limits, pictures and video taken, thinking always on | read on the maker's own pages, 24 Dec 2026 |
| Quality scores | one or two independent sources each; some numbers disagree (below) |
| Terms of service | read through a third-party archive (ai.info); the maker's own page showed no text |
| Which model for which work | a guess from the above; nothing was run |

## The models

| | M4 | M4-Highspeed | M3.1-Flash | M3 (legacy) |
|---|---|---|---|---|
| API id | `MiniMax-M4` | `MiniMax-M4-Highspeed` | `MiniMax-M3.1-Flash` | `MiniMax-M3` |
| Released | 3 Dec 2026 | with M4 | 19 Oct 2026 | before Oct (date not found; possibly stale) |
| In / cached / out, $ per million | 0.80 / 0.05 / 3.10 | 1.60 / 0.10 / 6.20 | 0.15 / 0.015 / 0.60 | 0.30 / 0.06 / 1.20 |
| US-hosted price | 1.20 / 0.075 / 4.65 | 2.40 / 0.15 / 9.30 | not offered | not offered |
| Long inputs | one price | one price | one price | above 512k: price doubles |
| Context | 1M | 1M | 1M | 1M |
| Largest answer (default / most) | 128K / 256K | 128K / 256K | 128K / 512K | 64K / 512K |
| Pictures / video | yes / yes | yes / yes | yes / yes | yes / yes |
| Thinking off? | no | no | no | yes |
| Speed, tokens a second (Artificial Analysis) | 95 (also reported: 127 to 151) | maker says 2 to 3 times M4 | 122 | not looked up |
| Wait before the answer starts (same) | 115 s at most effort, 27 s at least | not found | 53 s | not found |

- No peak/off-peak price and no batch discount on MiniMax's own models. Cache write price: not listed. M3's price is marked "permanent 50% off". "Priority" service for M3 costs 1.5 times.
- The same price page sells DeepSeek-Flash (another company's model): $0.30 / $0.006 / $1.20 at peak, half that off-peak. Text and pictures.
- **What a picture or video costs in tokens: not found.** Limits: pictures up to 10 MB (JPEG, PNG, GIF, WEBP); video up to 50 MB by link, 512 MB by file upload, 30 minutes at most; 200 pictures and 20 videos per conversation. A "detail" setting shrinks the longest side to 504, 672 (default) or 1288 pixels.
- Sound going into the language models: not listed. MiniMax sells separate speech-to-text (asr-1.0, $0.38 an hour) and voices (speech-2.8, $60 to $100 per million characters).
- Rate limit: 200 requests and 10 million tokens a minute for each language model.

Sources (read 24 Dec 2026): [prices](https://platform.minimax.io/docs/guides/pricing-paygo), [models](https://platform.minimax.io/docs/guides/models-intro), [comparison table](https://platform.minimax.io/docs/guides/text-models-matrix.md), [request format](https://platform.minimax.io/docs/api-reference/text-chat-openai), [rate limits](https://platform.minimax.io/docs/guides/rate-limits), [release notes](https://platform.minimax.io/docs/release-notes/models).

### Forms and tools

- Tool calling: yes. In the Anthropic-style door only "auto" is allowed: you cannot force the model to use a given tool, which is the usual trick to force a form. [maker](https://platform.minimax.io/docs/api-reference/text-anthropic-api)
- Strict JSON-schema answers: **not documented** (neither `response_format` nor a "strict" switch).

## Plans against pay-as-you-go

| Plan (M Plan) | Price a month | Use, relative to Go |
|---|---|---|
| Go | $22 | 1x |
| Explore | $55 | 3x |
| Build | $132 | 7.5x |
| Scale | $200 | 11.5x |

- Prices come from third-party sites, seen in search results only ([codingplan.org](https://codingplan.org/en/plans/minimax), [usagepricing](https://www.usagepricing.com/tools/pricing-calculator/minimax)). The multipliers are from the [maker](https://platform.minimax.io/docs/guides/pricing-token-plan). The real token amounts are not published.
- Limits are per 5 hours and per week. Unused use is lost.
- The maker says the plan is "designed for individual, interactive developer use" and pay-as-you-go is for production. [FAQ](https://platform.minimax.io/docs/token-plan/faq)
- So: a plan could run the owner's own tests. It should not sit behind strangers' requests. (A user bringing their own plan key is a separate question; no rule on it was found.)

## Agent, skills, and pointing `claude` at it

- **MiniMax Code** is their own agent (desktop, web, phone, command line), used with the same plan. [maker](https://platform.minimax.io/docs/m-plan/minimax-code.md)
- **Skills:** yes. It reads SKILL.md folders, including `.claude/skills`. The maker's page is only a short stub that names this; details come from a [third-party report](https://www.marktechpost.com/2026/10/28/minimax-open-sources-mcode-stack-agent-skills/) (search result). Whether M4 obeys a long skill well is another matter: Vals measured 57.99% on "SkillsBench", 13th of 39.
- **Anthropic-compatible endpoint:** yes, `https://api.minimax.io/anthropic`. MiniMax publishes the settings to run Claude Code on M4. [maker](https://platform.minimax.io/docs/token-plan/claude-code). It takes pictures (and video, "partial").
- **What Anthropic says:** it does not support sending Claude Code to non-Claude models through any gateway. [Anthropic](https://code.claude.com/docs/en/llm-gateway). It may work; if it breaks, that is on us. Whether Anthropic's terms allow it inside a sold product was not checked here.

## Reaching it, countries, weights

- Own service: `api.minimax.io`. US-only door: `api-us.minimax.io` (M4 only). China has a separate site.
- Also sold by others (resellers): OpenRouter lists M4 from MiniMax, Modal and Fireworks at the same price. [OpenRouter](https://openrouter.ai/minimax/minimax-m4)
- **Vietnam:** no list of allowed or banned countries found except sanctions (Iran, Cuba, North Korea, Syria, Crimea, Donetsk, Luhansk). Vietnam is not on it. That is not a promise that payment or sign-up works.

| Model | Weights to download | Licence for commercial use |
|---|---|---|
| M4 | **not out** on 24 Dec as far as found, though the maker calls it "open-weight" | none published for M4 |
| M3.1-Flash | yes, [Hugging Face](https://huggingface.co/MiniMaxAI/MiniMax-M3.1-Flash), 220 billion parameters (needs server hardware, not a PC) | [MiniMax Community License](https://huggingface.co/MiniMaxAI/MiniMax-M3.1-Flash/blob/main/LICENSE): free to sell with it if you show "Built with MiniMax M3.1-Flash" and email them once. Above $20 million a year in revenue you need written permission. Military and harmful uses banned |
| M3 | yes | the same kind of licence, [M3](https://huggingface.co/MiniMaxAI/MiniMax-M3/blob/main/LICENSE) |

## Use inside a sold product, and your data

Terms: company Nanonoble Pte Ltd, Singapore law. "Effective 20 December 2026". [Archive copy](https://ai.info/policies/minimax/open-platform-terms-of-service) (third party).

| Question | What it says (paraphrased) |
|---|---|
| Who owns what goes in and comes out | you do |
| May it be inside your product | use it for your own products; no reselling the service on its own, outside an app you built it into |
| Training other models with its answers | forbidden |
| Do they use your data | they may use inputs and outputs to provide, keep up, **develop and improve** their services. The word "training" is not used, and no opt-out was found |
| Where stored | a data centre in the United States ([privacy policy, archive](https://ai.info/policies/minimax/open-platform-privacy-policy), 2 Dec 2026) |
| How long | no fixed period: "as long as necessary or permitted by law" |
| US-only door | the maker says Zero Data Retention (nothing kept) is on by default there. M4 only, 50% dearer. [maker](https://platform.minimax.io/docs/guides/models-intro) |

Two warnings a customer may raise:

- **November 2026:** a researcher's trap links, sent in prompts to MiniMax models through resellers, were opened by someone 40 to 130 hours later. OpenRouter removed its "nothing is kept" label from those routes. MiniMax had made no public statement; a reseller passed on that MiniMax had content moderation on before 22 October and has since switched on zero retention. [report](https://news.sulat.com/2026/11/21/openrouter-minimax-prompts/)
- **February 2026 (possibly stale):** Anthropic accused MiniMax of copying Claude's answers on a large scale to train its models. No MiniMax answer found. [report](https://www.theregister.com/2026/02/24/anthropic_misanthropic_chinese_ai_labs/) (search result).

## Independent measurements

| Test | M4 | M3.1-Flash | Who, when |
|---|---|---|---|
| Intelligence Index | 43 today (47 at launch) | none shown today (42 or 43 reported at launch) | [Artificial Analysis](https://artificialanalysis.ai/models/minimax-m4), read 24 Dec |
| Picture understanding (MMMU-Pro) | 81% | 79% | same |
| Terminal-Bench 4.1 (command-line jobs) | 58.6% (AA); 44.95% (Vals) | not found | AA; [Vals](https://www.vals.ai/models/minimax_MiniMax-M4) |
| Vals Index (office-type work) | 61.9%, 15th of 41 | 53.8%, 15th of 22 (second-hand) | Vals, Dec and Oct |
| Fixing web code with screenshots (SWE-bench Multimodal) | 58.5%, 5th of 27 | not found | Vals |
| Following skills (SkillsBench) | 58.0%, 13th of 39 | not found | Vals |
| Web pages judged by people (Code Arena WebDev) | 12th of 168 (10 Dec) | not found | [Arena](https://arena.ai/leaderboard/code/webdev/models/minimax-m4-mzi8), search result only; the page refused to open |
| Making things up when it does not know | 42% of unknowns | about 94% | Artificial Analysis |
| Words written per test task | 182k (typical model: 63k) | not shown | same |
| IFBench / IFEval, BFCL, tau-bench, Video-MME, Design Arena | not found | not found | |

Where it is known to fail:

- M4 is wordy and slow to start. The low price per token is partly eaten by the many tokens.
- M4 guesses less than M3 mostly because it now says "I don't know" more often, not because it knows more.
- Flash guesses.
- Long strict instructions, drawing to a small kit, judging stills for taste: **no evidence either way**.

## Where sources disagree

| Point | One says | Other says |
|---|---|---|
| M4 Intelligence Index | 47 (launch reports, [example](https://www.orcarouter.ai/blog/minimax-m4-artificial-analysis-47), search result) | 43 (model page today). Likely a newer version of the index; not confirmed |
| M4 speed | 95 tokens a second (model page) | 127 to 151 (early-December snapshots) |
| M4 licence | Arena shows "MiniMax Community License" on one page | "proprietary" on another; AA says weights not available |
| Strict JSON | OpenRouter lists `response_format` for M4 | maker documents nothing; a [cookbook](https://docs.agno.com/examples/models/minimax/structured-output) says M3 has no native schema mode (search result) |

## What could not be reached

- The maker's own terms and privacy pages (only titles came back).
- The maker's plan price page (no text).
- The Arena page (refused).
- X, Reddit: not tried.

## What is still missing

- Token cost of one picture and of a minute of video.
- A real test of our own: one long skill, one strict form, one drawing-code job, one judging of stills, on M4 and Flash, with the checker counting failures and the real tokens billed.
- Whether an enforced form exists after all (test `response_format`).
- Whether video really works through the Anthropic-style door and inside `claude`.
- Sign-up and payment from Vietnam.
- A written answer from MiniMax on training use of API data and on retention outside the US door.
- Licence and date for M4's weights.
