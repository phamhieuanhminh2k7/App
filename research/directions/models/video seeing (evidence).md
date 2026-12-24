# Which models take a video with its sound, what a minute costs, and how well do they say WHAT happens WHEN?

**Answer (24 December 2026)**

- **Picture and sound together, file taken directly:** Google Gemini, OpenAI GPT-6.3 Astra (only that OpenAI model), Alibaba Qwen Omni, ByteDance Doubao Seed (some models), and among downloadable models Nemotron 3 Nano Omni and Qwen3-Omni.
- **Claude takes no video and no sound.** It only takes still pictures. Video means: our code cuts out frames, and a transcript replaces the ears.
- **A minute is cheap at the normal setting:** about 0.2 to 2 US cents on Gemini, about 0.6 to 6 cents on Qwen, about 20 to 40 cents on Astra.
- **None of them watches every frame.** They look at 1 or 2 pictures a second by default. A one-frame flash or a short stutter is normally never seen.
- **"What happens" is good and getting better. "When, to the fraction of a second" is weak.** No independent study gives the error in seconds. Gemini's own time format is whole seconds (MM:SS).
- **Poor at:** naming faults in generated video, exact counting, naming editing techniques and camera moves, judging sound against picture.
- So a model can say roughly what a video shows and in what order. Exact cut points, word times, flashes and stutters need code (measurement), not a model's eyes. (This last line is my reading, not a measurement.)

**How sure**

| Claim | How sure |
|---|---|
| Who takes video, sampling rates, prices (Gemini, OpenAI, Qwen, Claude, Nova, MiniMax) | read on the maker's own page |
| Cost per minute | my own sums from those figures; not tried. Real bills can differ |
| Kimi, GLM, Seed cost per minute | partly or not found |
| Weakness at exact timing, faults, counting | several independent studies agree; most tested models one generation older than today's |
| How large the timing error is in seconds | not found |

---

## 1. Who takes a video file

All pages read 24 December 2026. "fps" means pictures the model looks at per second of video.

| Maker, model | Video file taken? | Sound heard with picture? | fps default / most | Longest video |
|---|---|---|---|---|
| Google Gemini (4 Carbon, 4 Neon, Helium, 4 Hydrogen, 3.8 Flash, 3.5 Flash-Lite) | yes | yes | 1 / 24 | about 3 h at low detail, 1 h at high |
| OpenAI GPT-6.3 Astra | yes (upload, then the model reads parts of it with a tool) | yes | not stated (examples use 2) | not stated |
| OpenAI Sol, Terra, Luna | no video tool (our own frames as pictures only) | no | - | - |
| Claude (all) | **no** | **no** | only the frames we send; most 600 pictures in one request | - |
| Qwen 3.8 Omni Flash, 3.5 Omni | yes | yes | 2 / stable up to 15 (maker says) | 2 h (3.8), 1 h (3.5) |
| Qwen VL (e.g. qwen3-vl-plus) | yes | not stated on the page | 2 / 10 | not found |
| ByteDance Doubao Seed 2.x | yes | yes, on models that support audio (list not read) | 1 / 5 | set by size: 16 to 1,280 frames |
| Moonshot Kimi K3, K3.1 Pro | yes | not stated | not stated ("key frames") | 500 s per request |
| Z.ai GLM (4.6V, 5V line) | yes by third-party pages; the price page does not say | not found | not found | 200 MB (third party) |
| MiniMax (M-series) | yes | unclear: the page does not say the track is processed | 2 / 5 | 30 min |
| Amazon Nova 2 Lite | yes | **no** (maker says tracks are not processed) | 1 / cannot be raised | over 16 min it looks less often (960 frames total) |
| TwelveLabs Pegasus 1.6 (video-only specialist) | yes | not checked | not stated | not found |
| Open: Nemotron 3 Nano Omni (April 2026, possibly stale) | yes | yes | not found | not found |
| Open: Qwen3-VL | yes | no audio | 2 | - |
| Open: Gemma 4 26B/31B (third-party blog) | yes | no | 1 | 60 s |

Links:
- Gemini: [video guide](https://aistudio.google.com/docs/video-understanding), [detail levels](https://aistudio.google.com/docs/media-resolution), [models](https://aistudio.google.com/docs/models)
- OpenAI: [video guide](https://developers.openai.com/api/docs/guides/tools-video-understanding)
- Claude: [vision page](https://platform.claude.com/docs/en/build-with-claude/vision) (images only; an animated file shows only its first frame), [models](https://platform.claude.com/docs/en/about-claude/models/overview) (text and image input)
- Qwen: [Omni](https://www.alibabacloud.com/help/en/model-studio/qwen-omni), [VL](https://www.alibabacloud.com/help/en/model-studio/vision)
- Seed: [video guide, Chinese](https://docs.volcengine.com/docs/ark/video-understanding?lang=zh)
- Kimi: [vision guide](https://platform.kimi.ai/docs/guide/use-kimi-vision-model)
- GLM: [third-party discussion](https://huggingface.co/zai-org/GLM-5.3-Flash/discussions/53)
- MiniMax: [API page](https://platform.minimax.io/docs/api-reference/text-anthropic-api)
- Nova: [AWS guide](https://docs.aws.amazon.com/nova/latest/nova2-userguide/using-multimodal-models.html)
- Open: [Nemotron paper](https://arxiv.org/html/2604.24954v1), [Gemma comparison, blog](https://botmonster.com/ai/gemma-4-vs-qwen-3-5-vs-llama-4-open-model-comparison-2026/) (seen in a search result only)

## 2. What one minute of video costs (input only; the question and the answer cost extra)

**Gemini**, normal detail, 1 fps: 60 x (70 picture + 25 sound tokens) = **5,700 tokens**. High detail: 60 x (280 + 25) = 18,300.

| Model | $ per million in | Sum for 1 minute | Cost |
|---|---|---|---|
| 3.5 Flash-Lite | 0.30 | 5,700 x 0.30 / 1,000,000 | $0.0017 |
| 3.1 Flash-Lite (sound priced apart) | 0.25 / 0.50 | 4,200 x 0.25 + 1,500 x 0.50 | $0.0018 |
| 3.8 Flash (until 31 Dec) | 0.75 | 5,700 x 0.75 | $0.0043 |
| 3.8 Flash (from 1 Jan 2027) | 1.50 | 5,700 x 1.50 | $0.0086 |
| Helium, 4 Hydrogen | 1.50 | 5,700 x 1.50 | $0.0086 |
| 4 Neon | 3.00 | 5,700 x 3.00 | $0.017 |
| 4 Carbon | 4.00 | 5,700 x 4.00 | $0.023 |
| Most one can ask: 24 fps, high detail, 4 Neon | 3.00 | (1,440 x 280 + 1,500) = 404,700 x 3.00 | $1.21 |

[Gemini prices](https://aistudio.google.com/docs/pricing).

**GPT-6.3 Astra** ($8 per million in). The guide shows 4 frames of 768x432 = about 1,616 tokens, so about 404 a frame. Sound is 1,200 tokens a minute.

| Setting | Sum | Cost |
|---|---|---|
| 1 fps | (60 x 404 + 1,200) = 25,440 x 8 | $0.20 |
| 2 fps | (120 x 404 + 1,200) = 49,680 x 8 | $0.40 |

Every re-read of the same part is billed again. [Prices](https://developers.openai.com/api/docs/pricing).

**Claude**, frames we cut ourselves, 768x432 = 28 x 16 = 448 tokens each, 60 frames (1 fps) = 26,880 tokens. No sound.

| Model | Sum | Cost |
|---|---|---|
| Haiku 5.5 | 26,880 x 0.10 | $0.0027 |
| Sonnet 5.6 | 26,880 x 2 | $0.054 |
| Opus 5.6 | 26,880 x 4 | $0.11 |

[Claude prices](https://platform.claude.com/docs/en/about-claude/pricing).

**Qwen**, 2 fps, largest frame size (640 tokens per pair of frames), sound 7 tokens a second: picture 60 x 640 = 38,400, sound 420. Smaller frames cost less.

| Model | Sum | Cost |
|---|---|---|
| 3.8 Omni Flash | 38,820 x 0.15 (no separate sound price listed) | $0.0058 |
| 3.5 Omni Flash | 38,400 x 0.40 + 420 x 3 | $0.017 |
| 3.5 Omni Plus | 38,400 x 1.40 + 420 x 11 | $0.058 |

[Qwen prices](https://www.alibabacloud.com/help/en/model-studio/model-pricing) (international, Singapore).

**Others**

| Model | Sum | Cost per minute |
|---|---|---|
| Nova 2 Lite (no sound) | maker: 8,640 tokens per 30 s, so 17,280 x $0.30 to 0.33 (price from third parties) | about $0.0055 |
| TwelveLabs Pegasus 1.6 | $1.75 per hour / 60, plus $7.50 per million out ([page](https://www.twelvelabs.io/pricing)) | $0.029 |
| Seed 2.2 turbo | picture 3 yuan per million, sound 45 yuan ([page](https://docs.volcengine.com/docs/ark/model-pricing?lang=zh)); tokens per frame and per second of sound not firmly found | not worked out |
| Kimi K3.1 Pro | $2 per million ([third party](https://benchlm.ai/moonshot/api-pricing), 22 Dec); tokens per frame not published | not found |
| GLM-4.6V | $0.30; 4.6V-FlashX $0.04; 4.6V-Flash free ([page](https://docs.z.ai/guides/overview/pricing)); tokens not found | not found |
| MiniMax M4 / M3.1-Flash | $0.80 / $0.15 ([page](https://platform.minimax.io/docs/guides/pricing-paygo)); tokens not found | not found |

## 3. How well they say what happens and when (independent measurements)

### General "what happens, in what order"

[TVBench](https://huggingface.co/datasets/FunAILab/TVBench), by the benchmark's authors, snapshot 19 December 2026. Multiple-choice questions that need the order of frames. 2 fps. No human score on that page.

| Model | Score (%) |
|---|---|
| GPT-6.3 Astra (video file) | 91.2 |
| Gemini 4 Neon | 88.9 |
| Gemini 4 Carbon | 87.4 |
| GPT-6.1 Sol (frames as pictures) | 86.7 |
| Gemini 3.8 Flash | 82.6 |
| Qwen3.8-Flash-Next, thinking / not thinking | 79.1 / 64.7 |
| Gemini 3.5 Flash-Lite | 66.8 |

Claude is not in it. Harder test, [Video-MME-v2](https://arxiv.org/html/2604.05015v1) (April 2026, possibly stale): humans 90.7, best model then (Gemini 3 Pro) 49.4. With sound it scored 49.4, without 38.2: **hearing matters**.

### Saying WHEN (finding the seconds of an event)

The usual score is "overlap": how much the stretch the model names covers the true stretch. 100 is exact. For scale (my arithmetic): on a 3 second event, the right length but 1 second late scores 50.

| Test | Result | Source |
|---|---|---|
| Events inside videos of 76 minutes | Gemini 3.5 Flash 11.5, Gemini 2.5 Flash 5.3, GPT-5.4 1.3 (near total failure) | [EMNLP 2026](https://aclanthology.org/2026.emnlp-main.2112/), figures read in [Mind the Floor, Dec 2026](https://arxiv.org/html/2612.11940) |
| Short home videos (Charades) with cleaned-up answers | Gemini 2.5 Pro 52.8 (34.6 on the old, faulty answers) | [TimeLens, Dec 2025](https://arxiv.org/html/2512.14698), possibly stale, seen partly in a search result |
| TVGBench: share of answers with at least half overlap | Gemini 2.5 Pro 24% | Mind the Floor table, possibly stale |
| Warning about the tests themselves | Guessing from the question alone, **with no video**, scores 34 on Charades | Mind the Floor |

- **Error in seconds: not found** for any frontier model. No paper I reached reports it.
- Small practitioner reports, not measurements (all seen in a search result only): Gemini gave a time of 3:37 on a video 2:22 long ([pull request](https://github.com/showchoo/vrc-club-charts/pull/147)); in one NASA video 3.8 Flash was generally within 2 seconds ([blog](https://note.com/tsugiito_design/n/nb2444a4d2b4f?hl=en)); times in audio drifting after about 60 s ([forum](https://discuss.ai.google.dev/t/bug-gemini-3-flash-and-3-1-pro-progressive-timestamp-drift-in-audio-transcription/129501)).
- No frontier model of the newest generation (Gemini 4, Astra) was found in a "when" test.

### Fast motion, flashes, stutters

- Plain arithmetic: a 30 fps video looked at 1 fps leaves 29 of 30 frames unseen. A one-frame flash has about 1 chance in 30 to be seen. Even Gemini's maximum of 24 skips some frames.
- Google says so itself: at 1 fps, rapid motion and quick scene changes may be missed.
- [Time Blindness](https://arxiv.org/html/2505.24867) (2025, possibly stale): words hidden purely in movement; people 98%, Gemini 2.5 Pro and GPT-4o 0%.
- Small fast motion on MotionBench / FAVOR-Bench / TOMATO: **no score for today's models found**. The original [MotionBench](https://www.semanticscholar.org/paper/MotionBench:-Benchmarking-and-Improving-Video-for-Hong-Cheng/77d906259dd8a00ebb4a498a78c999a61721a538) finding (under 60% for video models then) is old.

### Judging generated or edited video

| Test | Result |
|---|---|
| [Artifact-Bench](https://arxiv.org/html/2605.18984) (May 2026, possibly stale): faults in AI-made video | Gemini 3.1 Pro: "is something wrong?" 74% (a coin gets 50). "What is wrong?" **9.8%**, people 80%. Small local faults and changes across frames are missed |
| [SyncReward-Bench](https://arxiv.org/html/2610.16338) (12 Oct 2026): is the sound in step | untrained open omni models pick the better of two 59 to 71% of the time (coin 50). Gemini and Astra not measured |
| [Video game glitches](https://arxiv.org/html/2604.07818) (April 2026) | weak: small open models find-score 9 to 22 of 100 (up to 40 with a multi-step helper). Only old commercial models tested |
| Beats of music against cuts | **not found** |
| Stutter or dropped frames, named | **not found** |

### Counting

[CountVideoBench](https://arxiv.org/html/2610.28356) (Oct 2026): count 5 to 50 still objects while the camera moves. Exactly right: Gemini 3.1 Pro 27.6%, GPT-5.4 25.7%, people 90.8%. GPT-5.4 within 10% of the truth: 70.5%.

### Small text in video

[MME-VideoOCR](https://arxiv.org/pdf/2505.21333) (2025, possibly stale, seen in a search result only): best was Gemini 2.5 Pro at 73.7%; most models under 60% on following text that changes. Nothing for today's models found. Higher detail costs about 3 to 4 times more on Gemini.

### Cuts and editing style

- [VEBench](https://arxiv.org/html/2605.03276v1) (May 2026, possibly stale): Gemini 2.5 Pro 40% overall, naming the editing technique 35%, placing it in time overlap 11 of 100; GPT-4o 0. Cuts that depend on sound were hardest.
- [ShotBench](https://arxiv.org/html/2506.21356v2) (2025, possibly stale): camera movement was close to guessing (about 25%).
- Finding where cuts are: no head-to-head of a chat model against a cut-finding program was found. Research on [cut detection](https://arxiv.org/pdf/2604.24762) compares dedicated programs (TransNetV2 and newer), not chat models.

## Where sources disagree

| Point | One says | The other says |
|---|---|---|
| Gemini tokens | video guide: 66 a frame (258 high), 32 a second of sound | detail page, for Gemini 3 and 4: 70 (280 high), 25. I used these. The difference is small at normal detail |
| Motion | studies above: today's weak spot | a lab's post: motion questions went from about 70% to 100% with Gemini 4 Neon and GPT-6.2 Sol ([post on X](https://x.com/haoailab/status/2127880881822114286), seen in a search result only, cannot be opened; one narrow test) |
| Gemini 4 video scores | TVBench has them | a news page says Google published no video or sound scores ([AGI Hunt](https://agihunt.info/en/p/1a256ffba81a3adb485a61167c7), search result only) |
| MiniMax default fps | maker: 2 | a third-party guide: 1 |
| Gemini "agentic" video mode | Google says up to 88% fewer tokens and about 7% better on long videos | no independent check found |

## What could not be reached or is still missing

- Any timing error in seconds, for any model.
- Any newest-generation model (Gemini 4, Astra) on timing, faults, counting, text or editing tests. Claude on any of these.
- Whether Kimi, GLM and MiniMax hear the sound track; their tokens per frame.
- Seed: which models hear, and tokens per second.
- File size limits for Gemini; length limit for Astra.
- YouTube, Reddit, X and Discord cannot be read from this PC.
- **The cheapest way to settle "when":** our own test. A few short clips with known times (a cut, a flash, a stutter, a beat), sent to Gemini 3.8 Flash, one Gemini 4 and Astra, and the error counted in seconds. It would cost cents. Not done here.
