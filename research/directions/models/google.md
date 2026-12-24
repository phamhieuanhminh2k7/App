# Which Google Gemini models can do which of the app's kinds of work, and at what price?

**Answer.** Google no longer sells by the names "Pro, Flash, Flash-Lite" at the top. The newest family is **Gemini 4** (Carbon, Neon, Helium).

| The app's work | Model to try first | Price per million tokens, in / out | Why, and how sure |
|---|---|---|---|
| Write a script, plan shots to the seconds, write drawing code, choose a workflow, keep a long instruction, chat with tools | **Gemini Helium** at "high" | $1.50 / $7.50 | Newest, good general score, fast for its class. Not tried on our work: a guess |
| The hardest of the above, if Helium fails | **Gemini 4 Neon** | $3 / $15 | Highest Google score, slower to answer: a guess |
| Mark sentences, 24 small parallel workers, simple fixed forms | **Gemini 3.5 Flash-Lite** or **3.1 Flash-Lite** | $0.30 / $2.50 or $0.25 / $1.50 | Cheap and very fast, but weak in general tests: a guess |
| Look at stills, take a reference video apart | **Helium** (takes pictures, video and sound itself) | $1.50 / $7.50 | That it takes them: read on Google's page. How well it judges a picture: **not measured by anyone I found** |
| Open model on your own machine or a reseller | **Gemma 4 31B** | about $0.17 / $0.40 (resellers) | Google sells no paid Gemma. Small and clearly weaker: a guess for our work |

**Four things that matter before choosing**
1. **The free tier cannot carry a sold product.** Google uses what you send to improve its products, people may read it, and customers in Europe and the UK need the paid tier.
2. **Google's terms forbid an app "likely to be accessed by" people under 18.** A short-video app for strangers must deal with this.
3. **The thinking level changes the model more than the name does.** Helium scores 25 at "low" and 55 at "xhigh". Thinking is billed, and Helium cannot be fully switched off.
4. **The `claude` program cannot simply be pointed at Gemini.** Google has no Anthropic-style endpoint, and Anthropic does not support it. Google's own `agy` program does read `SKILL.md` files.

**How sure:** prices, limits and terms were read on Google's own pages on 24 December 2026. "Which model for which work" is **a guess** from general tests. Nobody has tested these models on work like ours, and we have not run them.

---

## 1. The models (facts, Google's pages, read 24 December 2026)

Links: [pricing](https://aistudio.google.com/docs/pricing), [models](https://aistudio.google.com/docs/models), [release notes](https://aistudio.google.com/docs/changelog). Old `ai.google.dev` addresses now send you there.

| Model, API id | Released (2026) | In / cached in / out, $ per million | Batch or Flex in / out | Context / largest answer | Free tier |
|---|---|---|---|---|---|
| Carbon `gemini-4-carbon` | 10 Nov | 4.00 / 0.20 / 20.00 | 2 / 10 | 1M / 65k (more with "long decode") | no |
| Neon `gemini-4-neon` | 18 Nov | 3.00 / 0.15 / 15.00 | 1.50 / 7.50 | same | no |
| Helium `gemini-helium` | 18 Dec | 1.50 / 0.075 / 7.50 | 0.75 / 3.75 | same | yes |
| Hydrogen `gemini-4-hydrogen` (Helium replaces it) | 12 Nov | 1.50 / 0.075 / 7.50 | 0.75 / 3.75 | 1M / not checked | yes |
| 3.8 Flash `gemini-3.8-flash` | 2 Sep | 0.75 / 0.075 / 3.75 **until 31 Dec**, then 1.50 / 0.15 / 7.50 | half | 1M / not checked | yes |
| 3.5 Flash-Lite `gemini-3.5-flash-lite` | July (possibly stale) | 0.30 / 0.03 / 2.50 | 0.15 / 1.25 | 1M / 65k | yes |
| 3.1 Flash-Lite `gemini-3.1-flash-lite` | date not found | 0.25 / 0.025 / 1.50 (sound in 0.50) | 0.125 / 0.75 | not checked | yes |
| 3.1 Pro `gemini-3.1-pro-preview` (still "preview"; the only "Pro" left) | date not found | 2 / 0.20 / 12 up to 200k; 4 / 0.40 / 18 above | half | not checked | no |
| 2.5 Flash-Lite `gemini-2.5-flash-lite` | 2025 (stale) | 0.10 / 0.01 / 0.40 | 0.05 / 0.20 | not checked | **only for people who used it before** |
| Gemma 4 (E2B, E4B, 12B, 26B, 31B) | April (12B later); possibly stale | Google API: free only, **no paid tier** | none | 128k small, 256k larger / not found | only free |

- There is also a "Priority" price, about 1.8 times the normal one. No peak and off-peak prices.
- "Gemini 2.5 Pro" and "2.5 Flash" are retired; calls go to 3.8 Flash and 3.5 Flash-Lite. Gemini 4 Argon now goes to Carbon.
- Keeping a cache: from 12 January 2027 Gemini 4 charges 1.25 times the input price to **write** it (you can opt out).
- Gemini 4 caches only by itself, only from **4,096 tokens** up, then 95% off ([caching](https://aistudio.google.com/docs/caching)). One of our skills alone may be shorter than that and get no discount.
- Separate models exist for transcribing (`gemini-transcribe-1`, $0.0019 a minute of sound plus $0.0013 for the text), for pictures, video making, speech and music. Not looked at here.

**What can it do** (from each model's page: [Helium](https://aistudio.google.com/docs/models/gemini-helium), [Carbon](https://aistudio.google.com/docs/models/gemini-4-carbon), [Neon](https://aistudio.google.com/docs/models/gemini-4-neon), [3.5 Flash-Lite](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite))

| | Carbon, Neon, Helium, 3.5 Flash-Lite |
|---|---|
| Takes pictures, video, sound, PDF | yes |
| Gives | text only |
| Calls tools | yes |
| Strict JSON form | yes (see section 3) |

**Thinking** ([page](https://aistudio.google.com/docs/thinking)). No full "off". Thinking is billed as output, and the answer's size limit also counts it: a low limit can give a cut-off answer you still pay for.

| Model | Levels (default in bold) |
|---|---|
| Carbon | low, **medium**, high |
| Neon | low, medium, **high**, xhigh |
| Helium | minimal, low, medium, **high**, xhigh |
| 3.8 Flash | low, **medium**, high |
| 3.5 and 3.1 Flash-Lite | **minimal**, low, medium, high |

## 2. What pictures, video and sound cost in

Google's own pages **disagree**. Count with Google's token counter before trusting any of these.

| | [Media resolution page](https://aistudio.google.com/docs/media-resolution) (Gemini 3 and 4) | [Tokens page](https://aistudio.google.com/docs/tokens) | [Video page](https://aistudio.google.com/docs/video-understanding) |
|---|---|---|---|
| One picture | low 280, medium 560, high (default) 1,120, ultra high 2,240 | 258 if small, else 258 per 768x768 tile | not said |
| One video frame | 70 (low and medium are the same), high 280 | - | 66 low, 258 otherwise |
| One second of video | (1 frame a second) | 263 in one place; about 100 or 300 in another | about 100 or 300 |
| One second of sound | 25 | 32 | 32 |

- Video is sampled at **1 frame a second** by default; it can be set up to 24. Fast cuts can be missed. No figure for how exact its timestamps are.
- "Agentic" video (Helium does this by default) picks what to look at. Google says 60 seconds is usually 1,500 to 3,000 tokens; on short clips it can cost more.
- Size: 2 GB a file; about 3 hours of video at low resolution.

**Our own arithmetic** (assumed sizes, not measured). 1,000 credits = $1.

| Job | Helium | 3.8 Flash now / from January | 3.5 Flash-Lite |
|---|---|---|---|
| One agent call: 5,000 tokens in, 4,000 out with thinking | about 38 credits | 19 / 38 | 12 |
| Looking at 10 stills at high (input only) | about 17 | 8 / 17 | 3 |
| Reading a 60 s video, static low (input only) | about 9 | 5 / 9 | 2 |

The same call on Neon is about 75 credits, on Carbon about 100. High thinking can use far more than 4,000 tokens.

## 3. Strict JSON answers ([page](https://aistudio.google.com/docs/structured-output))

- The **shape** is forced: types, required fields, lists of allowed words, number limits, list lengths.
- **Silently ignored:** text length limits (`maxLength`), "unique items", `allOf`. No error is given. Our program must check these itself.
- A very complex form is refused with an error.
- Forced JSON together with tools is a "preview" feature, on Gemini 3 and 4.
- A correct shape can still hold wrong content (Google says so).

## 4. Free tier against paid tier ([terms](https://aistudio.google.com/docs/terms), dated 23 March 2026)

| | Free | Paid |
|---|---|---|
| What you send is used to train and improve | **yes** | no |
| People may read it | **yes** (unlinked from your account) | terms do not mention it |
| How long it is kept | not stated | "a limited period", to catch abuse; length not stated |
| Where | not stated | may be stored or cached in any country |
| Sold to users in Europe, UK, Switzerland | **not allowed** | allowed |
| Grounding with Google Search | 500 a day, shared | 5,000 a month free, then $14 per 1,000; kept 30 days |

Also in the terms: under-18 ban (above); no building competing models; you answer for what your app produces.

**Limits** ([rate limits](https://aistudio.google.com/docs/rate-limits), [billing](https://aistudio.google.com/docs/billing))
- Limits are per project, not per key, and not guaranteed.
- Google's page **no longer prints** requests per minute or per day for the text models; you see yours in AI Studio. Third-party sites say anything from 20 to 1,500 free requests a day for Flash (seen in search results only). Treat free-tier volume as **not found**.
- Paid tiers: Tier 1 from about $5, spend cap $250 a month and **$10 in any 10 minutes**; Tier 2 after $100 paid, cap $2,000; Tier 3 after $1,000, cap $20,000 or more. For a product with many users, Tier 1 is small.

**Countries** ([list](https://aistudio.google.com/docs/available-regions)). Vietnam is listed. China, Hong Kong and Russia are not; your app may only be offered in listed places.

**Where else.** Google's cloud platform ("Agent Platform", formerly Vertex) sells them too, possibly at other prices (not checked). The models are not open; only Gemma is.

## 5. Independent measurements

**Artificial Analysis** ([Google page](https://artificialanalysis.ai/models/creators/google), [Helium](https://artificialanalysis.ai/models/gemini-helium), [Neon](https://artificialanalysis.ai/models/gemini-4-neon); read 24 December). A mixed general score, not our work.

| Model and level | Score | Words-pieces a second | Wait before the answer starts |
|---|---|---|---|
| Neon xhigh | 59 | 131 | 56 s |
| Carbon high | 55 | 86 | 66 s |
| Helium xhigh | 55 | 239 | 27 s |
| Helium high | 50 | 236 | 16 s |
| Helium medium | 40 | 227 | 8 s |
| Helium low | 25 | 212 | 3 s |

3.5 Flash-Lite: 332 a second, answer after about 4.5 s, no overall score ([page](https://artificialanalysis.ai/models/gemini-3-5-flash-lite)).

**vals.ai** ([Helium](https://www.vals.ai/models/google_gemini-helium)), work-like tasks at high thinking: overall 63.6%, place #12 of 41; Claude Sonnet 5.5 is #5 and Claude Opus 5.6 is #3 on the same list. Building small web apps from scratch ("Vibe Code Bench"): 74.9%, #20 of 64. The page itself says #10 in its text and #12 in its table.

**Code Arena, web pages** (people vote; seen in search results only): Neon about 1759, Claude Sonnet 5.5 about 1771. Google says Helium has 1755.

**By kind of work**

| Kind of work | What independent sources say |
|---|---|
| Keep a long strict instruction | Nothing found for Gemini 4. Older: Gemini 3 Flash about 78% on a rule-following test (IFBench; secondary list; stale). Gemma 4 31B: 75.6% ([page](https://artificialanalysis.ai/models/gemma-4-31b)) |
| Code to a strict form | Only the general coding and web figures above |
| Judge stills | Nothing found. Studies of other vision models as design judges call them inconsistent and biased (stale) |
| Take a video apart | Nothing independent for Gemini 4 |
| Say "I don't know" instead of inventing | When unsure, made something up in about 14% of cases (Neon), 18% (Helium), 27% (3.5 Flash-Lite), 55% (3.8 Flash): our subtraction from Artificial Analysis figures |
| Script writing, marking a transcript | Nothing found |

**Where it is known to fail** (single users' reports, not measurements)
- 7 December: `gemini-3.8-flash` called an unrelated tool instead of saying it had none, 1 time in 10 ([forum](https://discuss.ai.google.dev/t/gemini-3-8-flash-intermittently-calls-an-unrelated-tool-when-no-matching-tool-exists-should-decline/210248)). No answer from Google.
- 13 November and 3 December: Hydrogen ran ahead without waiting, brought back dropped things ([forum](https://discuss.ai.google.dev/t/gemini-hydrogen-ui-issues-instruction-following-and-long-context-reliability/200270)).
- Very long tool arguments (over about 1,000 characters) failing with no output: a developer's blog, model version unclear (search result only).
- Google says Helium does fewer unasked things than Hydrogen: **the maker says**, from internal tests ([announcement](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-helium/)).

## 6. `claude`, Gemini CLI and `SKILL.md`

- **Gemini CLI was replaced by Antigravity CLI (`agy`)** on 18 June 2026 for free and Google One users (search result of the Gemini CLI docs; page not opened). What happened for paid API keys: not checked.
- **`agy` reads `SKILL.md`** ([Antigravity docs](https://antigravity.google/docs/skills?amp=), read today). Folders: `.agents/skills/<name>/` in the project, `~/.agents/skills/` for the whole PC. It sees names and descriptions first and opens a skill when it seems to fit. Limits: a file read returns at most 800 lines or 46,080 bytes; a preloaded skill is cut at 24,000 bytes; all skills and tools listings share 20,000 tokens. Our skills of 1,000 to 2,500 words fit. Claude-only extras inside a skill are another matter and were not tested.
- **OpenAI-style endpoint** exists, in beta: `https://generativelanguage.googleapis.com/v1beta/openai/` ([page](https://aistudio.google.com/docs/openai)).
- **Anthropic-style endpoint:** none found on Google's side. A translating proxy (for example LiteLLM) can stand between (third-party guides, search only). Anthropic says it "doesn't support routing Claude Code to non-Claude models through any gateway" ([page](https://code.claude.com/docs/en/llm-gateway)).

## 7. Choices that are yours, with their sacrifice

| Choice | You gain | You give up |
|---|---|---|
| Stay with Claude only | One program, skills work as they do now | Built-in video and sound reading, cheaper workers |
| Gemini only for seeing and hearing (reference videos, stills) | It takes video and sound directly, cheaply | A second bill, a second set of terms, your own connection code |
| Gemini for everything | One price list, fast | The `claude` program; every skill must be tested again |
| Gemma on own hardware | Data stays with you, no price per token | Quality; a strong graphics card; your upkeep |
| Free tier | No money | Privacy, Europe, any real volume |

## Where sources disagree
- Tokens for pictures, video and sound: Google against Google (section 2).
- Speed of the same model: it moves between snapshots (Carbon seen at 57 to 93 a second).
- vals.ai: Helium #10 or #12 on one page.
- Arena scores differ between copying sites; arena.ai itself was not opened.

## Could not be reached or not found
YouTube, Reddit, X, Discord (walls). Free-tier request limits and paid per-minute limits for text models. How long paid data is kept. Release date of 3.1 Flash-Lite and 3.1 Pro on Google's pages. Cloud platform prices. Whether a Google AI subscription may power a sold product (not checked; plan on an API key).

## What is still missing
1. **A trial on our own work.** Give Helium (high and xhigh), Neon and Flash-Lite the same five real tasks as Claude: a script, a shot plan, drawing code, a still to judge, a reference video. This is the only way to know "well enough".
2. A count of real tokens for one still and one minute of our video.
3. Whether our skills run unchanged in `agy` or through the API.
4. An independent rule-following score for Gemini 4.
5. What to do about the under-18 rule.
