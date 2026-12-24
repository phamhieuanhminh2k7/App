# Which of OpenAI's current models can do which of the app's kinds of work, at what price?

## The answer

- **All the text work can be done by OpenAI models.** Which one does it *well enough* is **not known**: nobody has measured our kinds of work, and we ran nothing.
- **Cheapest: GPT-6 Luna**, $0.10 in and $0.50 out per million tokens. A candidate for the simple, repeated jobs (mark sentences, fill a form, one of 24 small workers, choose a workflow). Outside tests rank it low on hard work.
- **Middle: GPT-6.1 Terra** ($1 / $5) and **GPT-6.2 Sol** ($2 / $10). Candidates for scripts, shot plans, drawing code, a long instruction.
- **Top: GPT-6.3 Astra** ($8 / $40). The only one that **watches video files and hears sound** (beside OpenAI's live voice models). Also first in an outside web-page-building vote.
- **Forced answer form (JSON schema): yes, enforced.** Tool calling: yes.
- **Open weights:** only the old gpt-oss-120b and 20b (August 2025). No newer ones found.
- **Codex:** reads SKILL.md files, and runs without a screen (`codex exec`, an SDK). It looks in `.agents/skills`, **not** `.claude/skills`. In a product sold to strangers, plan on an API key, not on people's ChatGPT plans.

My reading of the fit (a guess from price and general tests, **not** a measurement of our work):

| Kind of work | Try first | Then, if not good enough |
|---|---|---|
| Mark sentences; fixed form; choose a workflow; 24 small workers | Luna | Terra |
| Write a script; plan shots on word seconds; take a reference video apart (from stills) | Terra | Sol |
| Keep a long instruction exactly; chat assistant with tools | Terra | Sol |
| Drawing code to a strict form | Sol | Astra |
| Judge stills | Terra | Sol |
| Watch the finished video with its sound | Astra | none at OpenAI |

## How sure

| Claim | How sure |
|---|---|
| Prices, sizes, features, data terms | Read on the maker's own pages, 24 December 2026, through a summarising reader |
| Speed and general scores | Outside measurers, mostly one of them (Artificial Analysis) |
| Which model fits which of our jobs | A guess |

## The models (facts from the maker)

Prices in dollars per million tokens, normal speed, requests up to 272,000 tokens. 1,000 credits = 1 dollar. [Pricing page](https://developers.openai.com/api/docs/pricing)

| Model (API id) | Out on | In | Cached in | Out | Batch (in / out) | Takes | Thinking off? |
|---|---|---|---|---|---|---|---|
| `gpt-6.3-astra` | 11 Dec 2026 | 8.00 | 0.40 | 40.00 | 4 / 20 | text, pictures, sound, video by a tool | no "none" listed |
| `gpt-6.2-sol` | 17 Nov 2026 | 2.00 | 0.10 | 10.00 | 1 / 5 | text, pictures | no |
| `gpt-6.1-terra` | 26 Oct 2026 | 1.00 | 0.05 | 5.00 | 0.50 / 2.50 | text, pictures | yes |
| `gpt-6-luna` | 22 Sep 2026 | 0.10 | 0.01 | 0.50 | 0.05 / 0.25 | text, pictures | yes |
| `gpt-5.4-mini` (older) | 17 Mar 2026 | 0.75 | 0.075 | 4.50 | 0.375 / 2.25 | text, pictures | [not checked] |
| `gpt-5.4-nano` (ends 1 Apr 2027) | 17 Mar 2026 | 0.20 | 0.02 | 1.25 | 0.10 / 0.625 | text, pictures | yes |

Dates: [changelog](https://developers.openai.com/api/docs/changelog). Model pages: [Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra), [Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol), [Terra](https://developers.openai.com/api/docs/models/gpt-6.1-terra), [Luna](https://developers.openai.com/api/docs/models/gpt-6-luna), [nano](https://developers.openai.com/api/docs/models/gpt-5.4-nano). The older `gpt-5-nano` shut on 11 December ([list](https://developers.openai.com/api/docs/deprecations)).

Also on the price list, not in this table: `gpt-6.2-astra`, `gpt-6-astra`, `gpt-6.1-sol`, `gpt-6-sol`, the 5.6 family and older. None looks worth choosing over the rows above for price.

**Shared by the four GPT-6 rows**
- Context 1,050,000 tokens (input at most 922,000). Largest answer 128,000. The 5.4 small ones: 400,000 context (nano: input at most 272,000).
- Answers are text only. No video, voice or music comes out of these models.
- Over 272,000 input tokens: the whole request costs 2x in, 1.5x out.
- Writing to the cache costs extra (1.25x the input price for 30 minutes, 2.5x for 12 hours). Reading it is 90 to 95% cheaper.
- **Thinking is billed as output**, even though you do not see it ([guide](https://developers.openai.com/api/docs/guides/reasoning)).
- Other tiers: "Fast" 2x. "Flex" half, but not for Astra or Sol 6.2. "Background" (answer within 2 or 8 hours) 30 or 40% off.
- JSON schema is **enforced**, not only asked for; a refusal or a cut-off answer must still be handled ([guide](https://developers.openai.com/api/docs/guides/structured-outputs)).
- Luna: tools work in the older "Chat Completions" doorway only with thinking off. Use the "Responses" doorway.

**Pictures, sound, video**
- A full upright still (1080x1920) is about 2,448 tokens: about 2 cents on Astra, 0.5 on Sol, 0.25 on Terra, 0.025 on Luna. The rule is published for other GPT-6 and 5.6 models, so for these it is an estimate ([guide](https://developers.openai.com/api/docs/guides/images-vision)).
- Sound: Astra only, 1,200 tokens a minute (about 1 cent), 20 minutes a recording ([guide](https://developers.openai.com/api/docs/guides/audio-understanding)).
- Video: Astra only, billed as the pictures and sound it chooses to look at ([guide](https://developers.openai.com/api/docs/guides/tools-video-understanding)).

**What one agent's turn might cost** (my sum: 6,000 tokens in, 2,000 out, no cache; thinking can make "out" several times larger)

| Luna | Terra | Sol | Astra |
|---|---|---|---|
| 1.6 credits | 16 credits | 32 credits | 128 credits |

## Open weights

| Model | Licence | Needs | Price at hosts (resellers) |
|---|---|---|---|
| gpt-oss-120b (Aug 2025) | Apache 2.0 | one 80 GB graphics card | $0.03 / $0.15 up to $0.35 / $0.75 ([OpenRouter](https://openrouter.ai/openai/gpt-oss-120b), reseller) |
| gpt-oss-20b (Aug 2025) | Apache 2.0 | 16 GB of memory | [not found] |

[Model card](https://huggingface.co/openai/gpt-oss-120b): it lists tool calling and structured output. **Possibly stale** (16 months old). No outside score for our kinds of work. Whether it takes pictures: not stated on the page read.

## What outsiders measured

[Artificial Analysis](https://artificialanalysis.ai/models/releases/gpt-6-2-sol), read 24 December 2026. "Index" is their general score (higher is better). Speed is tokens a second on OpenAI's own service.

| Model | Index, low to max thinking | Speed | Wait before the answer starts |
|---|---|---|---|
| [Astra 6.3](https://artificialanalysis.ai/models/releases/gpt-6-3-astra) | 39 to 61 | about 50 | 2 s (low), 16 s (high), 3 min (max) |
| Sol 6.2 | 36 to 54 | about 65 | 2 s, 15 s, 100 s |
| [Terra 6.1](https://artificialanalysis.ai/models/releases/gpt-6-1-terra) | 25 to 47 | about 60 | 4 s, 14 s, 3 min |
| [Luna 6](https://artificialanalysis.ai/models/gpt-6-luna) | 9 to 24 | 115 to 145 | 1 to 2 s (off or low), 9 s, 53 s |

**Building web pages, people voting** (the nearest test to our drawing code). Code Arena WebDev as copied by [llmlearner](https://llmlearner.com/rankings/code-arena-webdev), a third party; Arena's own page refused the reader. Claude is shown for scale.

| Model | Score | Place of 105 |
|---|---|---|
| GPT-6.3 Astra | 1949 | 1 |
| Claude Opus 5.5 | 1818 | 3 |
| Claude Sonnet 5.5 | 1772 | 5 |
| GPT-6.2 Sol | 1752 | 11 |
| GPT-6.1 Terra | 1689 | 19 |
| Claude Haiku 5.5 | 1594 | 43 |
| GPT-6 Luna | 1578 | 47 |

**Luna on hard work** ([vals.ai](https://www.vals.ai/models/openai_gpt-6-luna)): coding in a terminal 13.6% (53rd of 75), coding with pictures 37.5% (25th of 27), building small apps 65.3% (41st of 64).

**By our kinds of work**

| Kind of work | Outside measurement for these models |
|---|---|
| Keep a long instruction (IFBench) | not found |
| Tool calling (tau-bench, BFCL) | not found |
| Judge pictures, watch video (MMMU, Video-MME) | not found |
| Writing a short script | not found |
| Drawing code | only the web-page vote above |

**Known failures.** A search summary of one early review ([4sysops](https://4sysops.com/archives/gpt-6-2-astra-and-sol-review-benchmarks-and-early-tester-bashing/); the page itself did not open) reports that Astra and Sol 6.2 follow instructions poorly, and that Sol often stops too early. Weak evidence, but it hits what we need most. Astra's faults with video and sound are in `research/ASTRA.md`.

## `research/ASTRA.md`: is it still true?

It is two days old. **It still holds** on what was checked again: prices, batch half, video and sound going in and only text coming out, 20 minutes and 100 MiB of sound, 1,200 sound tokens a minute, no stated top length for video, data not used for training, 30-day logs. Its outside tests of hearing and timing were not checked again.

**What to change or add**

| In the note | Now |
|---|---|
| "Whether your app may drive a ChatGPT plan: not found" | Found: see "Sign in with ChatGPT" below. A hosted or paid app must ask to join a waiting list |
| Does not mention live video | `gpt-live-1.2` (18 December) takes live video in a voice talk. That is not for reading finished files |
| "Astra" alone as the option | `gpt-6.2-astra` costs the same; 6.3 is newer. Cheaper models still cannot take video or sound files |
| Limits of the first paid level | The $500 a month is confirmed ([limits](https://developers.openai.com/api/docs/guides/rate-limits)); the per-minute number was not rechecked |

## Codex: skills, and running it inside a product

| Question | Answer |
|---|---|
| Reads SKILL.md? | Yes. Needs `name` and `description`. Looks in `.agents/skills` (project), `~/.agents/skills`, `/etc/codex/skills`. `.claude/skills` is not listed ([page](https://learn.chatgpt.com/docs/build-skills.md)). It follows linked folders |
| Picks a skill by itself? | By name or when named with `$skill`. Since CLI 0.176.0 descriptions are left out of the first list by default, so **name the skill in the request** |
| Without a screen? | Yes: `codex exec`, with `--json` (events) and `--output-schema` (forced form). Default is read-only ([page](https://learn.chatgpt.com/docs/non-interactive-mode.md)) |
| From a program? | SDK in TypeScript and Python, and an "app-server" ([page](https://learn.chatgpt.com/docs/codex-sdk)). The program is Apache 2.0 ([code](https://github.com/openai/codex)) |
| As OpenAI's service? | "Agents API": the Codex engine run by OpenAI. Marked beta in its examples, data kept only in the United States, no zero-retention ([page](https://developers.openai.com/api/docs/guides/agents-api)) |
| Which login? | API key is what OpenAI recommends for automation, billed per token ([page](https://learn.chatgpt.com/docs/auth)) |
| Do our skills work as they are? | Not tried. The file form matches; the folder and the tool names differ |

**Sign in with ChatGPT** (the user's own plan pays): [terms](https://openai.com/policies/sign-in-with-chatgpt-terms/), [guide](https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt).
- Allowed at launch for open-source projects, personal apps run locally, and selected private apps. **Paid or hosted apps: join a waiting list first.**
- A user must be able to use their plan in your app **without paying you**. That clashes with a paid product.
- No pooling or sharing of one person's plan. Requests run on the user's own machine, or a remote one only they control.

## Where it can be reached, and the rules

- **Where:** OpenAI's own API; also Amazon Bedrock, Google Vertex and Azure (their own prices).
- **Countries:** Vietnam **is** supported. China and Hong Kong are not on the list; using it from an unlisted place risks the account ([list](https://help.openai.com/en/articles/5347006-openai-api-supported-countries-and-territories)). Customers in such places are a problem for a product.
- **Spending levels:** $5 bought gives up to $500 a month; $100 gives $5,000; $500 gives $200,000 ([limits](https://developers.openai.com/api/docs/guides/rate-limits)).
- **In a sold product:** allowed. You may build it into your app for your users; you answer for what they do; you own the output; you may not resell your account or keys, or use output to build a rival AI model; minors need a parent's consent ([services agreement](https://openai.com/policies/services-agreement/), from 1 January 2026).
- **Your data:** not used for training unless you opt in. Abuse logs up to 30 days. The "Responses" doorway also keeps the talk 30 days unless switched off (`store: false`). Zero retention needs OpenAI's approval ([page](https://developers.openai.com/api/docs/guides/your-data)).
- **Where stored:** can be chosen by eligible organisations, +10%. Singapore stores only. In Asia-Pacific, work done locally exists in Japan, India and Australia, for Luna only ([page](https://developers.openai.com/api/docs/guides/data-residency.md)).
- **Pointing the `claude` program at it:** no Anthropic-style doorway from OpenAI was found. It would need a translator in between, and Anthropic says it **does not support** sending Claude Code to non-Claude models ([page](https://code.claude.com/docs/en/llm-gateway)).

## Where sources disagree

| Point | One says | Another says |
|---|---|---|
| Luna's index | 24 at max thinking (Artificial Analysis release table) | 23 at "xhigh" (same site, search summary; the table says 21) |
| Luna, building small apps | 65.31%, 41st of 64 (vals.ai score table) | 81.65%, 15th of 103 (the same page's news text) |
| Arena scores | Sol 6.2 at 1752, 11th (llmlearner) | 7th or 8th on other dates and copies (search only) |
| Price of gpt-oss-120b on Groq | $0.33 / $0.71 (OpenRouter today) | $0.15 / $0.60 (several trackers, search only) |

## What could not be reached

- Arena's own leaderboard page (refused). The 4sysops review and a news page about Sign in with ChatGPT (refused).
- Artificial Analysis's per-model instruction-following scores (not on the page read).
- The end of the changelog and of the structured-output guide (long pages), so limits on schema size are not known here.

## What is still missing

- **The one thing that settles it:** run our own jobs (one skill of 1,000 to 2,500 words, its real material) on Luna, Terra and Sol and count failures. It would cost cents to a few dollars.
- How much thinking each job needs. It decides the real bill more than the price list does.
- Speed and pass rate with 24 workers at once.
- How well any of them follows our long instructions, and writes to our drawing kit.
- Whether a paid app of this size gets onto the Sign in with ChatGPT list.
