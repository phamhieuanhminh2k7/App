# Which Anthropic models can do which of the app's work, and at what price? (maker page, read 24 December 2026)

## The answer

**Prices, per million tokens (about 750,000 words of old count, 555,000 of the new count). 1 dollar = 1,000 of the app's credits.**

| Model | In | Out | Its place (my reading, not tried on our work) |
|---|---|---|---|
| Haiku 5.5 (`claude-haiku-5-5`) | $0.10 | $0.50 | Marking sentences, choosing a workflow, fixed-form answers, the 24 small workers. 20 times cheaper than Sonnet, clearly weaker. |
| Sonnet 5.6 (`claude-sonnet-5-6`) | $2 | $10 | The normal worker: script, shot plan, drawing code, judging stills, the assistant. |
| Opus 5.6 (`claude-opus-5-6`) | $4 | $20 | The hard jobs: taking a reference video apart, new kinds, hard drawing code, long strict instructions. |
| Fable 5.2 (`claude-fable-5-2`) | $8 | $40 | No reason seen to use it. Opus 5.6 scores higher and costs half. |

**Selling to strangers**

| Way | Allowed? |
|---|---|
| Strangers run on the owner's Claude subscription | **No.** |
| Your app offers "sign in with Claude", or keeps their login | **No**, unless Anthropic approved it. |
| Strangers sign in to the untouched `claude` program with their own subscription, on a product that runs it | The Claude Code page says yes. The Agent SDK page says no "claude.ai login or rate limits" without approval. **Unclear: ask Anthropic before building on it.** |
| You use your own API key in your own code (plain Claude API) and charge customers | **Yes** (Commercial Terms). |
| You run the `claude` program in your product on YOUR key and charge customers credits | **No, as the Claude Code page is written**: you "may not pay for, resell, or intermediate Claude usage" for end users. Needs a separate agreement. |
| The `claude` program in your product, each customer with their OWN API key | Yes, on the conditions listed below. |

The important point: the app today drives the `claude` program and shows credits. That pair does not fit a sold product as written. A sold product where you pay the model bill should call the Claude API itself (or get Anthropic's written yes). This is my reading of their pages, not legal advice.

## How sure
- Prices, limits, terms: read on Anthropic's own pages (one source each, the maker).
- Quality: one independent measurer (Artificial Analysis), on general tests, not on our kinds of work.
- "Which model for which work": **a guess** from those, until tried with our own skills.

## Price table (Anthropic's pricing page, read 24 Dec 2026)
https://platform.claude.com/docs/en/about-claude/pricing

| Model | Released | In | Cache read | Cache write 5 min / 1 h | Out | Batch in / out (half price, answers later) |
|---|---|---|---|---|---|---|
| Fable 5.2 | not found (retires not before 9 Nov 2027) | $8 | $0.20 | $10 / $16 | $40 | $4 / $20 |
| Opus 5.6 | 21 Dec 2026 (Artificial Analysis) | $4 | $0.20 | $5 / $8 | $20 | $2 / $10 |
| Sonnet 5.6 | 21 Dec 2026 (same) | $2 | $0.10 | $2.50 / $4 | $10 | $1 / $5 |
| Haiku 5.5, request up to 100,000 tokens | 7 Oct 2026 | $0.10 | $0.01 | $0.125 / $0.20 | $0.50 | $0.05 / $0.25 |
| Haiku 5.5, request over 100,000 | same | $0.50 | $0.05 | $0.625 / $1 | $2.50 | $0.25 / $1.25 |
| Haiku 4.5 (old) | not found | $1 | $0.10 | $1.25 / $2 | $5 | $0.50 / $2.50 |

- "Cache" = the same long instructions sent again cost almost nothing.
- Batch is for the plain API, not the `claude` program as the app uses it.
- Haiku 5.5 counts about 30% more tokens than Haiku 4.5 for the same text. It is still far cheaper.
- "US only" processing costs 1.1 times. Fast mode: Opus 5.6 $8 / $40.
- No end date is printed for any of these prices.

**What one agent turn costs (example numbers I chose: 5,000 tokens in, 2,000 out, no cache).** The `claude` program adds its own text, so real turns cost more.

| Opus 5.6 | Sonnet 5.6 | Haiku 5.5 | Haiku 4.5 |
|---|---|---|---|
| 60 credits | 30 credits | 1.5 credits | about 15 credits |

## Pictures, video, sound
- All four current models take pictures. **None takes video or sound** (input is text and pictures). The app must send stills and a transcript.
- A picture costs width/28 x height/28 tokens, each rounded up. https://platform.claude.com/docs/en/build-with-claude/vision

| One upright still | Tokens (Opus, Sonnet, Haiku 5.5) | Opus 5.6 | Sonnet 5.6 | Haiku 5.5 |
|---|---|---|---|---|
| 1080 x 1920 | 2,691 | 10.8 credits | 5.4 | 0.27 |
| 540 x 960 (half size) | 700 | 2.8 credits | 1.4 | 0.07 |

Haiku 4.5 shrinks big pictures: at most 1,568 tokens. Limit: 600 pictures a request.

## Features and limits
https://platform.claude.com/docs/en/models/overview

| | Fable 5.2 | Opus 5.6 | Sonnet 5.6 | Haiku 5.5 |
|---|---|---|---|---|
| Context / largest answer | 1M / 128K | 1M / 128K | 1M / 128K | 1M / 128K |
| Tool calling | yes | yes | yes | yes |
| Strict JSON to a schema | enforced | enforced | enforced | enforced |
| Thinking off? | no | no | no | yes, at effort "high" or lower |
| Default effort (API) | high | medium | medium | medium |

- Thinking is billed as output, shown or not. Effort (low, medium, high, xhigh, max) is the dial for cost. https://platform.claude.com/docs/en/build-with-claude/thinking/pricing
- Strict JSON: enforced, but "in rare cases" may not match; a refusal or cut-off can also break it. Text lengths are not enforced. https://platform.claude.com/docs/en/build-with-claude/structured-outputs
- Speed and size of answers (Artificial Analysis, read 24 Dec; https://artificialanalysis.ai/models/claude-sonnet-5-6 , .../claude-opus-5-6 , .../claude-haiku-5-5):

| | Score low / medium / high / max | Tokens (word pieces) a second | Seconds before the answer starts, medium |
|---|---|---|---|
| Opus 5.6 | 59 / 59 / 61 / 65 | 120 to 128 | about 10 |
| Sonnet 5.6 | 46 / 49 / 54 / 59 | 156 to 170 | about 10 |
| Haiku 5.5 | 17 / 22 / 26 / 34 | 226 to 256 | about 10 |

"Score" is their overall index (higher is better). It tests knowledge work and code, not video work.
Cost per test task there: at max Opus $11.54, Sonnet $7.96, Haiku $2.28. Lower: Opus low $1.42, Sonnet high $1.40 (their article: https://artificialanalysis.ai/articles/claude-opus-5-6-and-sonnet-5-6 ). So Opus on low can do better than Sonnet on high for the same money. Worth a try.

## Each kind of work
No independent test was found for any of these kinds as we do them. The middle column is a guess.

| Kind of work | My guess: cheapest to try first | What is known |
|---|---|---|
| Write a script | Sonnet 5.6 | Nothing independent on short video scripts. |
| Mark sentences in a transcript | Haiku 5.5 | The maker names classifying and extracting as its job. |
| Plan shots on the seconds of words | Sonnet 5.6 | Nothing found. Check the numbers by code. |
| Drawing code to a strict form | Sonnet 5.6, Opus for hard ones | Maker: Haiku well behind on command-line coding (39% vs 71% for Sonnet 5.5, Terminal-Bench 4.0). Opus 5.6 can write animated explainers (maker). |
| Judge stills | Sonnet 5.6 | Maker: chart reading Haiku 46% vs Sonnet 5.5 62%. No independent picture test found. |
| Take a reference video apart (from stills) | Opus 5.6 | No video input at all. |
| Choose among workflows | Haiku 5.5 | "Routing" is named by the maker. |
| Keep a long instruction exactly | Sonnet or Opus | Maker: use "high" effort on Haiku when this matters. |
| Fixed form (JSON, marked text) | Haiku 5.5 with strict JSON | Enforced by the API. |
| Tools in a chat assistant | Sonnet 5.6; Haiku to try | See the failures below. |
| 24 small parallel workers | Haiku 5.5 | "Subagents" is named by the maker. |

**Where Haiku 5.5 is known to fail (maker's own guide)** https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-haiku-5-5
- At low effort with a long instruction it can stop early or skip a check.
- With thinking off and JSON output it can skip a tool call it needs.
- It may report code as done without running it.
- A chat bot may drop its rules when a user keeps pushing.
- If a skill asks it to write out its reasoning, the request may be **refused**. Read our skills for that before using it.
- A refused request has no automatic second model.

Instruction following, independent: only a weak figure, IFBench 54.6% at medium (seen in a search result only, from a collecting site; place 43 of 50 there). Treat as a warning to test, not as fact.
Vals AI (search result only, via a blog): on its tax and legal agent tests both 5.6 models scored BELOW the 5.5 ones. Newer is not better at everything.

## The app today (read in the code, not run)
- `engine/flow_skill.py` line 26 already accepts `haiku` for an agent of a workflow. The assistant's setting offers only Sonnet and Opus (`CLAUDE.md`). So "cannot choose Haiku" is only partly true.
- `engine/flow_work.py` line 492: an agent with nothing set gets `sonnet` at effort **high**, above Anthropic's default of medium. That is money.
- In the `claude` program, `haiku` means Haiku 5.5 on Anthropic's own service, but Haiku 4.5 through Amazon, Google or Microsoft. https://code.claude.com/docs/en/model-config

## Where it can be reached, and countries
- Anthropic's API; also Amazon Bedrock, Google Cloud, Microsoft Foundry, Claude Platform on AWS. No open weights (no running it yourself).
- Vietnam: supported. China, Russia, Iran, North Korea: not. Any country not listed is unsupported (list dated 12 Nov 2026). https://www.anthropic.com/supported-countries
- "Anthropic-compatible endpoint": this IS the original. The `claude` program needs no redirecting.

## The terms, with links
| What it says (paraphrased) | Where |
|---|---|
| Developers building products should use API keys. No offering Claude.ai login, no sending users' requests through Free/Pro/Max logins, no collecting or keeping their tokens. An end user may sign in to the unmodified program with their own subscription. | https://code.claude.com/docs/en/legal-and-compliance |
| Running Claude Code inside your product: accept Commercial Terms; do not modify the program or remove any sign-in way; do not pay for, resell or sit between the user and their usage; do not use "Claude Code" as your name or logo. | same page |
| Without prior approval, no claude.ai login or plan limits in third-party products, Agent SDK included. The SDK's licence is the Commercial Terms, also when it powers products for your customers. | https://code.claude.com/docs/en/agent-sdk/overview |
| You may use the services to power products for your customers. No reselling the service itself without approval; no competing product. No training on your content. | https://www.anthropic.com/legal/commercial-terms |
| Subscription (consumer terms, dated 8 Oct 2025): do not share your login; no automated access except by API key or where Anthropic allows; no reselling. | https://www.anthropic.com/legal/consumer-terms |
| A chat bot or agent talking to the public must say it is AI. Extra rules if under-18s can use it. A qualified person must answer for high-risk advice. (dated 8 Dec 2026) | https://www.anthropic.com/legal/aup |
| Max plan includes $100 of API credit a month (Ultra $200) since 7 Oct 2026. It covers the API and Agent SDK, **not** Claude Code. Credits may not be transferred or sold. Useful for trials, not a base for customers. | https://platform.claude.com/docs/en/about-claude/api-credits-for-subscribers , https://www.anthropic.com/legal/credit-terms |

## What happens to data sent
- API (commercial): not used for training without your express permission. Deleted within 30 days; flagged content up to 2 years, safety scores up to 7 years. https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data (dated 1 Jul 2026, **possibly stale**)
- Opus 5.6 and Fable 5.2 **require** 30-day keeping (no "zero keeping" for most). Sonnet and Haiku are not on that list. https://platform.claude.com/docs/en/manage-claude/api-and-data-retention
- Subscription (how the app runs today): content may be used for training unless switched off in account settings (consumer terms). A stranger's footage on the owner's account would fall under that.
- Where stored: processing is worldwide by default; "US only" costs 1.1 times. Where the stored copy sits: not read.

## Where sources disagree (both shown)
1. **The `claude` program in a product.** The Agent SDK page: Commercial Terms cover powering products for your customers. The Claude Code page: running Claude Code in your product forbids paying for your users' usage. The SDK runs the Claude Code program, and neither page says which wins.
2. **Subscriptions in third-party apps.** The developer pages forbid it without approval. The help centre says "third-party app usage still draw from subscription limits" (note of 15 Jun 2026; page dated 30 Oct 2026), as if it happens. That is about a person's own use of their plan, not a permission to sell on it. https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan
3. **That billing may change.** A plan to move SDK and `claude -p` use to a separate credit was announced for 15 Jun 2026 and then paused "for now". It can come back.
4. **Haiku speed:** Artificial Analysis page 256 tokens a second at max; other sites quoting it say 181 to 238.

## What could not be reached, or was not read
- No independent measurement of: script writing, sentence marking, shot timing, drawing code for a small kit, judging video stills, following a 2,500-word skill.
- IFBench, BFCL, tau-bench, MMMU, Design Arena for the 5.6 models: not found.
- Rate limits (how many requests a minute a new account gets): not read. It matters for 24 workers and for many customers.
- Where data is stored at rest: not read.
- YouTube, Reddit, X, Discord: walls.

## What is still missing
- **A trial of our own:** the same agent turns on Haiku 5.5, Sonnet 5.6 (low and medium) and Opus 5.6 (low), with our real skills, judged by the app's checks. It would decide more than anything on this page.
- **A question to Anthropic sales:** may this app, sold to strangers, run the `claude` program on the maker's key with credits, or on the customer's own subscription?
- The owner's choice (not made here): customers bring their own key or plan (you pay nothing for models; harder for a stranger to start; no phone-first ease) or you pay and sell credits (easy to start; you carry the bill and abuse; on today's pages you must leave the `claude` program or get a written yes).
