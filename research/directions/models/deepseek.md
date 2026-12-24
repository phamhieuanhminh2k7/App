# Which of DeepSeek's current models can do which of the app's kinds of work, at what price?

**The answer.** DeepSeek has two models today. **`deepseek-flash`** (V4.1 Flash, 14 December 2026) is the one to try: it is the newer of the two, it sees pictures, it is very cheap ($0.15 to $0.30 per million tokens in, $0.60 to $1.20 out) and it can call tools. **`deepseek-v4-pro`** (13 August 2026) costs 3 to 7 times more, cannot see pictures, and I found nothing that makes it worth that for our work.

Flash is a **candidate** for the simple and repeated jobs (marking sentences, choosing a workflow, small parallel workers) and worth a test for scripts, shot plans, drawing code and tool chat. It **cannot watch video**, so it cannot take a reference video apart from the video itself (only from stills and a transcript). Judging stills is possible but unproven. **Nobody has measured it on our kinds of work.** Two weak points matter most: a strict form is not promised on the usual route, and on DeepSeek's own service the data goes to China. The same model can be rented from Western companies at about the same price or less.

**How sure**
- Prices, limits, features: read on the maker's own pages on 24 December 2026.
- Western host prices: read on each host's page, except Azure and Google (weak).
- "Which work it can do": **my judgement** from general tests. Nothing was run.

## 1. The models (DeepSeek's own service)

Prices in US dollars per million tokens. 1,000 app credits = $1.

| | `deepseek-flash` | `deepseek-v4-pro` |
|---|---|---|
| Exact version | DeepSeek-V4.1-Flash-1214 | DeepSeek-V4-Pro-0813 |
| Released | 14 Dec 2026 (first V4.1 Flash: 10 Sep) | 13 Aug 2026 (possibly stale) |
| In, new text: quiet hours / busy hours | 0.15 / 0.30 | 0.66 / 1.32 |
| In, repeated text (cache hit): quiet / busy | 0.003 / 0.006 | 0.022 / 0.044 |
| Out: quiet / busy | 0.60 / 1.20 | 1.98 / 3.96 |
| Batch discount | not found | not found |
| End date for these prices | none given ("may change") | none given |
| Context (in and out together) | 1M | 1M |
| Largest answer | 384K | 384K |
| Pictures | **yes** | **no** (replaced by "[Unsupported Image]") |
| Video / sound into the model | no / not found | no / not found |
| Tool calling | yes | yes |
| JSON | yes (see 3) | yes (see 3) |
| Thinking | on by default, can be switched off | same |
| Requests at once | 2,500 | 500 |
| Speed, tokens a second (Artificial Analysis) | 186 to 211 | about 86 to 88 |
| Wait before the first answer word, thinking on | 28 to 33 s | 55 to 57 s (2 s with thinking off) |

- **Busy hours** are 01:00-04:00 and 06:00-10:00 UTC, Monday to Friday, except Chinese public holidays. In Vietnam that is **08:00-11:00 and 13:00-17:00**, the working day. For US customers the US daytime is quiet hours.
- **A picture** costs at most 1,024 tokens: about $0.00015 in quiet hours, $0.0003 in busy ones (my arithmetic). Larger pictures are shrunk to about 1300 x 1300. Up to 600 pictures a request. So fine detail in a still may be lost.
- **Separate services, not the model:** speech to text $0.116 per hour of audio ($0.058 at a "limited-time" discount, no end date found); text to speech $0.45 per 10,000 characters ($0.225 discounted); web search $0.75 per 1,000.
- **Thinking is paid for.** The thinking words are counted inside the answer's tokens (the field names say so; no sentence states it plainly).
- Old names `deepseek-v4-flash` and `deepseek-v4-flash-vision-exp` are retired and now lead to V4.1 Flash.

**What one agent step might cost** (my arithmetic, not measured: 6,000 tokens in, 3,000 out): Flash about **3 credits** quiet, 5 busy. Pro about **10** quiet, 20 busy. Real use can be higher: Flash writes about twice as many tokens as similar open models (Artificial Analysis).

Sources: [pricing](https://api-docs.deepseek.com/quick_start/pricing), [change log](https://api-docs.deepseek.com/updates), [pictures](https://api-docs.deepseek.com/guides/vision), [thinking](https://api-docs.deepseek.com/guides/thinking_mode), [limits](https://api-docs.deepseek.com/quick_start/rate_limit), [AA Flash](https://artificialanalysis.ai/models/deepseek-v4-1-flash), [AA Pro](https://artificialanalysis.ai/models/deepseek-v4-pro). All read 24 Dec.

## 2. Which work (my judgement, to be tested)

| Kind of work | Flash | What speaks for and against |
|---|---|---|
| Mark sentences in a transcript | likely good | easy, cheap; switch thinking off |
| Choose among existing workflows | likely good | easy |
| 24 small parallel workers | likely good | 2,500 at once; very cheap |
| Fixed answer form (JSON) | works with a checker and a retry | see 3 |
| Keep a long instruction exactly | **unknown** | good on a "skills" test; no long-instruction score found |
| Tool calls in a chat assistant | worth a test | strong agent scores; 30 s wait with thinking on |
| Write a script | **unknown** | no independent writing test found |
| Plan shots on the seconds of words | unknown | no matching test |
| Drawing code to a strict form | worth a test | mid-to-good web-code ranking; nothing on our kit |
| Look at stills and judge them | **unproven** | only the maker's picture scores; Pro cannot |
| Take a reference video apart | **no** from the video; partly from stills plus transcript | no video input |

Independent measurements found:

| Who | What | Result |
|---|---|---|
| [Artificial Analysis](https://artificialanalysis.ai/models/deepseek-v4-1-flash), Dec 2026 | Intelligence Index v5.1.1, Flash 1214 | 40 (most thinking), 37 (high) |
| same | Facts it does not know (AA-Omniscience) | 39% accuracy; non-hallucination rate 36% |
| [same, Pro](https://artificialanalysis.ai/models/deepseek-v4-pro) | the same test | 45% accuracy; non-hallucination rate **6%**: it seldom admits it does not know |
| [vals.ai](https://www.vals.ai/models/deepseek_deepseek-v4.1-flash), read 24 Dec (exact build tested: unclear) | SkillsBench (working from skill files, close to our case) | 69.8%, **1st of 39** |
| same | SWE-bench Multimodal (code tasks with pictures) | 46%, 10th of 27 |
| same | Terminal-Bench 4.0 (long hard computer work) | 20%, 46th of 75 |
| [Code Arena web ranking](https://benchmarklist.com/benchmarks/arena_ai_code/) (a copy by a third party, seen in a search result, 19 Dec) | people's votes on web pages; Flash **1017**, not 1214 | rank 31, about 1657 |

Known complaints: [Hacker News thread](https://news.ycombinator.com/item?id=50889013) (read in part): one user says DeepSeek 4.1 makes things up a lot; another that it is more a coding model; another that DeepSeek models follow instructions **better** than GLM. Some "ignores my style rule after a while" comments there are about open models in general.

## 3. Strict answers: the weak spot

- **Usual chat route:** only "JSON mode". The shape is **not** enforced. The page itself warns the answer can come back empty. [JSON page](https://api-docs.deepseek.com/guides/json_mode)
- **Strict tool calling:** exists, marked **Beta**, on a separate address (`https://api.deepseek.com/beta`), every tool must be marked strict. It cannot limit text length or list length. [tool page](https://api-docs.deepseek.com/guides/tool_calls)
- **"Responses" route:** accepts a JSON schema. The page does not say how strictly it is enforced. [reference](https://api-docs.deepseek.com/api/create-response)
- **Anthropic-style route:** strict is not mentioned. Forcing a named tool gives an error while thinking is on.
- For the app: keep the program that checks every answer and asks again.

## 4. Pointing the `claude` program at it

- **Yes, DeepSeek has an Anthropic-style address:** `https://api.deepseek.com/anthropic`. Their [Claude Code guide](https://api-docs.deepseek.com/quick_start/agent_integrations/claude_code) gives the settings. Names starting `claude-opus` go to V4 Pro; `claude-sonnet` and `claude-haiku` go to Flash. [compatibility page](https://api-docs.deepseek.com/guides/anthropic_api)
- Pictures work there with Flash. Cache markers are ignored (the discount for repeated text is automatic on DeepSeek's side; a user in the thread above says it matches Claude Code's way badly; a DeepSeek employee disputes how much that matters).
- **Anthropic says it does not support** routing Claude Code to non-Claude models through any gateway. [their page](https://code.claude.com/docs/en/llm-gateway) Whether this is allowed for a sold product under Anthropic's terms: **not checked**.

## 5. Selling it to strangers: terms, data, countries

**DeepSeek's own service** ([terms](https://cdn.deepseek.com/policies/en-US/deepseek-open-platform-terms-of-service.html), in force 29 April 2026; [privacy](https://cdn.deepseek.com/policies/en-US/deepseek-privacy-policy.html), 10 Feb 2026; both possibly stale)
- Building it into your own product is allowed. DeepSeek gives you whatever rights it has in the answers.
- You **must tell your users** the content is made by AI, and give them your own privacy rules.
- Chinese law; no service to countries under broad sanctions.
- Data is stored **in China**. Kept while the account exists, or longer.
- **Training on what you send:** the privacy policy says personal data is used to train, with an opt-out by email (privacy@deepseek.com). The same policy says it does **not** cover your customers' data in your app. The terms say nothing clear either way. **No zero-retention promise.** Treat it as "may be used".

**The same model at Western hosts** (the weights are free to use, MIT licence, [model card](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214); 763 billion parameters, far too big for this PC). No busy-hour prices.

| Host | In / cached / out, $ | Data | Sure? |
|---|---|---|---|
| [DeepInfra](https://deepinfra.com/deepseek-ai/DeepSeek-V4.1-Flash) | 0.14 / 0.004 / 0.42 (slower "flex": 0.112 / 0.0034 / 0.336) | zero retention, [no training, content not logged](https://docs.deepinfra.com/account/data-privacy); server country not stated | host's page; which build: not stated |
| [Together](https://www.together.ai/pricing) (1214) | 0.24 / 0.0048 / 0.96 | [zero retention by default, training only if you opt in](https://docs.together.ai/docs/privacy-and-security); DeepSeek models run in North America | host's page |
| [Fireworks](https://docs.fireworks.ai/serverless/pricing) | 0.30 / 0.006 / 1.20 | [open models: not stored](https://docs.fireworks.ai/guides/security_compliance/data_handling) (except their Batch and Responses routes); a US-only version costs more | host's page |
| Microsoft Azure | 0.30 / 0.006 / 1.20 | not found | search result only, page refused |
| Google Vertex | 0.30 / 0.03 / 1.20 | not found | reseller listing only |
| [OpenRouter](https://openrouter.ai/deepseek/deepseek-v4.1-flash) (reseller) | from 0.03 / - / 0.30, 28 offers up to 0.58 / - / 2.40 | differs per host | reseller |

V4 Pro at Together, US only: $1.65 / $0.1625 / $4.95.

Whether these hosts enforce strict forms, or have an Anthropic-style address: **not found**. Cheaper hosts may run a squeezed copy of the model with lower quality: not measured here.

**Bans** (mostly government devices; blogs, not official texts)
- Italy: the DeepSeek **app** was blocked for the public (January 2025).
- United States: federal agencies and their contractors must remove DeepSeek (order published 20 October 2026); many states on state devices. No ban found on private companies.
- Australia, Taiwan, Czech Republic, South Korea: government restrictions. Korea paused public downloads in 2025, then resumed.
- Germany: a regulator asked app stores to remove it; they did not.
- **Vietnam: no ban found.** This is "not found", not a legal check.

Source: [overview, 20 Oct 2026](https://madrobot.blog/2026/10/20/is-deepseek-banned-countries-us-uk-india-australia-canada/). Some business customers may refuse a Chinese model even when a US host runs it (my guess).

## 6. The owner's choices, each with what it costs

| Choice | What you give up |
|---|---|
| DeepSeek's own service | data goes to China; no no-training promise; double price in Vietnamese working hours |
| Flash at a Western host | a separate company to depend on; maybe an older build; strict-answer and picture behaviour must be tested again; no Anthropic-style address confirmed |
| Flash for cheap jobs only, Claude for the rest | two providers, two sets of terms, two bills |
| No DeepSeek | the cheap price |

## Where sources disagree

| Point | One says | Another says |
|---|---|---|
| Training on API data | third-party sites: the terms (clause 4.3) let DeepSeek use inputs and answers | the page I read today has no clause 4.3 and no such sentence; others say "unclear" |
| AA index of Flash 1214 | AA model page: 40 | [news report](https://cryptobriefing.com/deepseek-v4-1-flash-1214-intelligence-index/): 41; older builds are quoted as 45 on what seem to be other index versions |
| Switching thinking off, Anthropic route | thinking page: `reasoning.effort: none` | compatibility page: `thinking.type: disabled`. Test it |
| DeepInfra price | its page: 0.14 / 0.42 | a tracker: 0.098 / 0.294 "promotion" |
| Together price | first reading of its page: 0.24 / 0.0048 / 0.96 | second reading of the same page, same day, by the page's editor: 0.30 / 0.006 / 1.20. The dearer one is used in `WHICH FOR WHAT.md` |
| Azure | Microsoft blog (seen in search): 0.30 / 1.20 | a tracker says Azure planned to retire it on 15 December; unconfirmed |

## Could not be reached
arena.ai (refused, so no Vision ranking), Microsoft's Azure blog (refused), Reddit, X, Discord, YouTube (walls).

## What is still missing
- A test on **our** work: one script, one shot plan, one drawing-code job, a set of stills, a long skill to follow. It would cost a few cents and settle most of section 2.
- Scores for long strict instructions (IFBench) and for pictures by anyone other than the maker: not found.
- A writing-quality measure: not found.
- Server country at DeepInfra; data terms at Azure and Google; how a customer in Vietnam pays DeepSeek.
- Whether a newer "V4.1 Pro" is coming: nothing dated found. Flash is called the smallest of its new family, so expect change.
