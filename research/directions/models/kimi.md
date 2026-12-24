# Which of Moonshot's current Kimi models can do which of the app's kinds of work, at what price?

**Answer.** Three models matter. Only two of them can be bought through the API today.

- **Kimi K3.2 Flash** (out 22 December 2026) is the cheap one: $0.30 per million tokens in, $1.20 out. It scores level with Moonshot's flagship in an independent test. But the API says "contact sales" for now. Today it is only in Moonshot's own chat and coding apps.
- **Kimi K3.1 Pro** is the one to use through the API: $2 in, $10 out. It can do all the app's written work and judge stills. It is slow (about 33 tokens a second) and always thinks first.
- **Kimi K3** is the older one: $3 in, $15 out. There is no reason to pick it over K3.1 Pro, except that its web-design votes are slightly higher.

| Kind of work | First choice (our reading, not tested) | What stands behind it |
|---|---|---|
| Write a script | K3.1 Pro | No independent test of script writing found |
| Mark sentences, choose a workflow, 24 small workers | K3.2 Flash, once the API opens. Until then K3.1 Pro at "low" | Price; general score. No test of these jobs |
| Plan shots tied to word seconds | K3.1 Pro | Forced answer form. No test of the job |
| Drawing code to a strict form | K3.1 Pro or K3 | Strong human votes on web design. No test of animation-kit code |
| Look at stills and judge | K3.1 Pro or Flash | Good on a picture-reasoning test, a little behind the best |
| Take a reference video apart | Only the OpenAI-style API takes video. Sound seems not to be heard | Maker's pages disagree with other pages. Must be tried |
| Keep a long instruction exactly | **Unknown** | No instruction-following score found for any of the three |
| Fixed-form answer (JSON) | K3.1 Pro, K3 | Maker says the form is enforced |
| Chat assistant with tools | K3.1 Pro | One independent agent test is good, but see "Where it fails" |

**Three things that can stop the whole idea**
1. **Paying.** The maker's help page lists only WeChat Pay and Alipay for individual top-ups. A card from Vietnam: not found. ([billing help](https://www.kimi.ai/help/kimi-api/api-billing-and-finance))
2. **Data.** By default Moonshot may train on what is sent. Strangers' scripts and pictures would go to it.
3. **Politics.** In July 2026 the US government accused Moonshot of copying Anthropic's model and spoke of sanctions. Moonshot denied it. No sanction was found. (Search results only, possibly stale.)

## How sure

| Point | How sure |
|---|---|
| Flash price, limits, features | Read on the maker's pages |
| K3 price | Read on the maker's blog |
| K3.1 Pro price | Independent site and several blogs agree. The maker's price table would not load |
| Data terms, licences | Read on the maker's pages (through a summarising reader, not word by word) |
| Which model for which job | A guess from general tests. Nothing was run by us |

## The models and prices

All read 24 December 2026. US dollars per million tokens. Tax not included. One price for any length; no off-peak price found.

| | K3.2 Flash | K3.1 Pro | K3 |
|---|---|---|---|
| API name | `kimi-k3.2-flash` | `kimi-k3.1-pro`, `kimi-k3.1-pro-highspeed` | `kimi-k3` |
| Released | 22 Dec 2026 | 23 or 24 Oct 2026 | 16 Jul 2026 |
| In | 0.30 | 2.00 (highspeed 4.00) | 3.00 |
| Cached in | 0.006 | 0.20 | 0.30 |
| Out | 1.20 | 10.00 (highspeed 20.00) | 15.00 |
| Writing to cache (5 min / 1 hour) | 0.30 / 0.60 | 2 / 4 (blogs only) | not found |
| Batch (answers later) | not listed | 60% of normal | 60% of normal |
| API open? | **Contact sales** | Yes, after $1 top-up | Yes, after $1 top-up |
| Reads at once / longest answer | 1M / 1M (default 131k) | same | same |
| Pictures | Yes | Yes | Yes |
| Video (maker's docs) | Yes | Yes | Yes |
| Sound | Not stated | Not stated | Not stated |
| Tool calling | Yes | Yes | Yes |
| Strict JSON form | Yes | Yes | Yes |
| Thinking off? | No. low to max, default max | No. low, high, max, default max | No. low, high, max, default max |
| Thinking billed? | Yes (counts as tokens) | Yes | Yes |
| Speed, tokens a second | about 250 (second-hand, one Chinese outlet's closed test) | 33 (Artificial Analysis); highspeed 2 to 3 times faster (maker) | about 52 (Artificial Analysis) |
| Open weights | Promised "in the coming weeks" | Out | Out |

Sources: [Flash page](https://platform.kimi.ai/docs/guide/kimi-k3-2-flash-quickstart.md), [Flash blog](https://www.kimi.com/blog/kimi-k3-2-flash), [K3.1 Pro page](https://platform.kimi.ai/docs/guide/kimi-k3-1-pro-quickstart.md), [K3 blog](https://www.kimi.com/blog/kimi-k3), [release dates](https://www.kimi.com/blog/kimi-k3-1), [batch](https://platform.kimi.ai/docs/pricing/batch.md), [Artificial Analysis Pro](https://artificialanalysis.ai/models/kimi-k3-1-pro), [K3](https://artificialanalysis.ai/models/kimi-k3), [speed of Flash](https://neurohive.io/en/news/kimi-k3-2-flash-moonshot-benchmarks-pricing/) (reseller of news, not the maker).

**Older models** (K2.6, K2.7 Code): closed to new accounts, to be retired late December 2026. Do not use them. ([model list](https://platform.kimi.ai/docs/models.md))

**Pictures and video, how they cost.** As input tokens. The number depends on size; video depends on size and on how many frames are picked. No fixed price per picture is given. Pictures up to 4K, video up to 1080p, all videos in one request at most 8 minutes 20 seconds. Pictures are sent as data or as an uploaded file, not as a web address. ([vision guide](https://platform.kimi.ai/docs/guide/use-kimi-vision-model.md))

**What one agent step might cost** (our arithmetic, assuming 8,000 tokens in and 4,000 out, thinking included, nothing cached; 1,000 credits = $1):

| Flash | K3.1 Pro | K3 |
|---|---|---|
| about 7 credits | about 56 credits | about 84 credits |

The real figure depends on how long it thinks. Flash writes a lot: see below.

## Independent measurements

**General score** (Artificial Analysis):

| | Flash | K3.1 Pro | For scale |
|---|---|---|---|
| Intelligence Index | 44 ([page](https://artificialanalysis.ai/models/kimi-k3-2-flash); news said 43) | 43 at max, 34 at high | Claude Opus 5.6: 65 ([i-scoop](https://www.i-scoop.eu/kimi-k3-2-flash/)) |
| Cost per test task | $1.64 | $4.55 | |
| Words written per task (output tokens) | 297k; typical 134k | 80k; typical 133k | |
| Picture reasoning (MMMU-Pro) | 83% | 84% | maker says Opus 5.5 gets 87.7 ([SiliconANGLE](https://siliconangle.com/2026/12/22/moonshot-launches-kimi-k3-2-flash-the-companys-first-small-model-for-everyday-work/)) |
| "Does not make things up" rate | 69% | 63% | higher is better |
| Terminal-Bench 4.1 (agent coding) | 59% | 69% | |

So Flash is not simply 8 times cheaper in use. In that test it was about 3 times cheaper per task.

**Design by human votes** (Design Arena, copied by GenMagic, checked 23 December):

| Board | K3 | K3.1 Pro | Leader |
|---|---|---|---|
| [Website](https://genmagic.co/benchmarks/da-website) | 1396, 5th | 1377, 11th | GPT-6.3 Astra 1437 |
| [UI component](https://genmagic.co/benchmarks/da-ui) | 1332, 10th | 1345, 7th | Claude Fable 5.2 1387 |

Flash: on WebDev Arena 5th of 176, with few votes so far ([neurohive](https://neurohive.io/en/news/kimi-k3-2-flash-moonshot-benchmarks-pricing/), second-hand). These are web pages, not animation code.

**Video.** The maker says K3 scored 90.0 on Video-MME with subtitles (July, possibly stale). No independent video score found.

## Where it fails or worries

- **Flash, the maker's own list:** answers too long, thinks too long at max, sometimes reads files outside its task. ([blog](https://www.kimi.com/blog/kimi-k3-2-flash))
- **K3, the maker's own list** (July, possibly stale): makes decisions on the user's behalf when a task is unclear; quality gets "highly unstable" if the earlier thinking is not sent back or the model is switched into a session mid-way. It says to write tight limits into the instructions. ([blog](https://www.kimi.com/blog/kimi-k3))
- **K3.1 Pro:** slow to start. At max, about 170 seconds before the first word of the answer in the Artificial Analysis test.
- **Strict JSON, the maker's own warnings:** the answer may come wrapped in code marks; complex forms (`oneOf`, `$ref`) may not be followed; only its own dialect of JSON Schema is safe. The same page also says K3.1 Pro and K3 handle those reliably. So: try our forms first. ([page](https://platform.kimi.ai/docs/guide/response_format.md))
- **Users:** complaints are mostly about plan limits running out fast, not about quality (Hacker News, first third of [the thread](https://news.ycombinator.com/item?id=50212065) read).

## Agent swarms, SKILL.md, the Claude program

- **Swarm:** up to 300 helpers at once, in Kimi's own product, on paid plans. It uses several times more of the plan. It is not stated to be in the API. The app has its own crews, so it does not need it. ([help](https://www.kimi.com/help/agent/agent-swarm))
- **SKILL.md:** yes. Kimi Code reads skills with `name` and `description`, from `.kimi-code/skills/` and `.agents/skills/`. `.claude/skills/` is not listed; an extra folder can be set. ([docs](https://moonshotai.github.io/kimi-code/en/customization/skills))
- **Anthropic-compatible endpoint:** yes, `https://api.moonshot.ai/anthropic`. Moonshot publishes a [guide for Claude Code](https://platform.kimi.ai/docs/guide/claude-code-kimi.md) (it uses K3). Its limits ([reference](https://platform.kimi.ai/docs/api/messages.md)): pictures yes; **video not listed**; JSON form yes; strict tools not listed; cache marks only at the top level.
- **Anthropic says** it "doesn't support routing Claude Code to non-Claude models through any gateway". ([docs](https://code.claude.com/docs/en/llm-gateway)) It may work, but nobody answers for it.

## Where to get it, and the terms

- **Own service:** api.moonshot.ai. A Vietnamese help page says it works worldwide (search result only). The terms bar only sanctioned places and persons. No Vietnam rule found.
- **Resellers:** OpenRouter lists K3.1 Pro with about 30 providers, some cheaper in and some more than twice as dear ([reseller page](https://openrouter.ai/moonshotai/kimi-k3.1-pro)). These include Amazon Bedrock and Azure. Flash was not listed.
- **Inside a sold product:** allowed. You may put the service in your app for your users. You may not resell the service itself. You answer for the content. Singapore law. ([terms](https://platform.kimi.ai/docs/agreement/modeluse.md), 30 July 2026)
- **Open weights (K3.1 Pro, K3):** free to use in a product. A separate deal is needed only for a business that sells model access and earns over $20M in 12 months. An app with the model hidden inside its features does not count as that. Over 100 million monthly users or $20M a month, the model's name must be shown. ([licence](https://huggingface.co/moonshotai/Kimi-K3.1-Pro/blob/main/LICENSE)) At 2.8 trillion parameters (about 1.56 TB), no PC of ours can run it.

**Data sent to Moonshot**

| Question | What the pages say |
|---|---|
| Trained on? | Yes by default, including prompts, pictures and videos |
| Can one opt out? | **The two pages differ.** [Privacy policy](https://platform.kimi.ai/docs/agreement/userprivacy.md) (25 Nov 2026): write to them to opt out. [Terms](https://platform.kimi.ai/docs/agreement/modeluse.md) (30 Jul): restrictions need an enterprise arrangement or separate written agreement |
| Where stored? | No country named. "May be" outside yours |
| How long? | "As long as necessary". No number |
| Keep nothing (zero retention)? | By arrangement with sales. Does not cover batch or uploaded pictures and videos ([page](https://platform.kimi.ai/docs/guide/zero-data-retention.md)) |

## Where sources disagree

| Question | One side | Other side |
|---|---|---|
| Does it take video? | Maker's API docs and blogs: yes | Model card of K3.1 Pro on [Hugging Face](https://huggingface.co/moonshotai/Kimi-K3.1-Pro) and Artificial Analysis: text and pictures only |
| Flash score | 44 on the Artificial Analysis page | 43 in the news |
| Design Arena, K3.1 Pro on UI parts | 7th, 1345 (page opened) | 1st, 1392 (older, search result only) |
| K3.1 Pro speed | 33 tokens a second (page opened) | 73 to 77 at launch (blogs) |
| Who bills | Terms: Moonshot AI PTE. LTD., Singapore | Billing help: invoices from Beijing Moonshot, 6% tax |

## What could not be reached

The maker's price tables and rate-limit tables load by script and came out empty. Design Arena itself was not opened (it moved address). Reddit, X and YouTube are walls.

## What is still missing

- Any score for **following a long instruction** (IFBench, IFEval) or for tool calling (tau-bench, BFCL).
- The date Flash opens in the API, and whether sales would open it for a small app.
- A way to pay from Vietnam with a card, on the maker's platform.
- Rate limits: can 24 workers run at once on a $1 or $20 account?
- Whether the video input hears sound. Third-party pages suggest it does not.
- A trial of our own: one script, one shot plan and one drawing file on K3.1 Pro, set beside Claude. Perhaps under $2 by the arithmetic above. This is the owner's choice. It means sending our material to Moonshot.
