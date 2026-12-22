# A product ad made with generated footage

Studied 2026-12-22, from the web only. No service was called, no account made, no media downloaded; I read about the
example films and did not watch them. How sure each finding is: **[several]** several sources, **[one]** one source,
**[mine]** my own inference. **(s)** means I saw it in a search summary and did not open the page itself. Many pages on this subject are
written by companies selling the tools; I say so where it matters. Prices are of today and move every few weeks.

## 1. The kind of video

A shop or brand has a product, a few photos and a few lines of brief, and no footage. The result is an ad of 6 to 30
seconds in tall, square and wide. It is made of 4 to 10 short shots, a few words, music, often a voice, and an end card.
It has one job: make a stranger understand and want ONE thing about the product, without saying or showing anything untrue.

| Example | What it shows us |
|---|---|
| [Kalshi, NBA Finals ad, 2025](https://www.npr.org/2025/06/23/nx-s1-5432712/ai-video-ad-kalshi-advertising-nba-finals) | One maker, 2 to 3 days, under $2,000 of generation. 300 to 400 tries for 15 usable clips. Its wild scenes needed no exact product, so errors read as jokes. [several] (s) |
| [Wistia, "Complete Control"](https://wistia.com/learn/production/ai-generated-ad-campaign) | A company tells its own numbers: 2 weeks, under $10,000, over 2,500 pictures and over 600 clip tries, then normal editing. Square, tall and wide versions. [one] |
| [Coca-Cola, "Holidays Are Coming", 2025](https://www.adsoftheworld.com/campaigns/holidays-are-coming-ai-generated-2025-christmas-ad) | The big-studio end: about two months. Tries are reported as 70,000 clips by one source and 5,000 by another, so do not trust either number. Public reaction was mixed. [several] (s) |
| [Higgsfield Marketing Studio templates](https://higgsfield.ai/creator-hub/help-center/tools-and-workflows/how-do-i-use-marketing-studio-to-create-video-ads) | The "one button" kind: product picture or shop link in, a finished ad out. Closest to what a small shop buys today. [one, the maker] |
| [WiggyDog robot puppy, banned in the UK, 2026](https://www.asa.org.uk/rulings/uab-commercecore-g25-1321974-uab-commercecore.html) | The warning. The ad showed puppies that looked real; the toy does not look or act like that, and the brand had no proof. 22 complaints, ruled misleading. [one, the regulator] |

What separates the good ones:
- **One idea that needs no small print.** Weak ones list features over pretty shots. [mine, and close to
  [Higgsfield's own advice](https://higgsfield.ai/blog/ai-product-videos-no-studio): one feature or benefit per video]
- **The product is the same object in every shot**: shape, colour, cap, label, size in the hand. [several]
- **The brand comes early and stays.** Google's own guide: start in the action, tight framing, brand early, ask for an
  action at the end ([ABCDs](https://support.google.com/google-ads/answer/14783551)) (s). TikTok: the proposition within 3 seconds, the hook within
  6, tall, captions, a clear call at the end ([TikTok](https://ads.tiktok.com/help/article/creative-best-practices)). [several]
- **Nothing shown that the product cannot do.** This is the difference between an ad and a banned ad.

## 2. How makers make it today

### The steps
| # | Step | Who and with what | Time and tries | Quality decided? |
|---|---|---|---|---|
| 1 | Brief: product, buyer, one message, proof, formats, deadline | Client and strategist. One agency tool gathers it from the shop's address ([AE Studio](https://ae.studio/case-studies/ai-video-production-smb-advertising)) | hours | Yes: a missing fact here becomes a false claim |
| 2 | Concept and script: several directions, one chosen | Writer, often with a chatbot. Accetturo (Kalshi) used Gemini and ChatGPT for jokes, script and shot list ([interview](https://www.aol.com/filmmaker-behind-ai-generated-kalshi-080501748.html)) | hours to a day | **Yes, most of all** |
| 3 | Product pictures: clean, front-facing, label readable, several sides | Phone photo turned into a studio picture; label cropped flat; one change per step; small logo repairs by hand in Photoshop ([talk, July 2026](https://runneth.com/library/talk/how-to-make-ai-product-photography-that-doesn-t-look-fake-nano-banana-pro-gpt/)) | four new pictures in 23 minutes in the talk | Yes: the clip can only be as true as its first picture |
| 4 | Storyboard of STILLS, signed before any clip is made | Pictures made with an image model, laid on one sheet, marked by the director or client ([invideo](https://invideo.io/faq/how-do-you-get-creative-director-approval-on-ai-video/)) | cents per picture | **Yes: the cheapest place to be wrong** |
| 5 | Clips from the approved stills | Kling, Seedance, Veo and so on, short prompt that names only the movement | see the next table | Yes, by choosing, not by asking |
| 6 | Edit | Premiere, CapCut, After Effects. Often 1 to 3 good seconds of each clip [mine; invideo reports about 5 of every 15 seconds] (s) | hours | Yes: pace hides faults |
| 7 | Sound | Voice service, licensed music, effects; some use the clip model's own sound | an hour or more | Yes |
| 8 | Versions | 9:16, 1:1, 16:9; 6, 15, 30 seconds; other openings. TikTok advises 3 to 5 different creatives per ad group (s) | an hour | Some |
| 9 | Client approval | Best practice: script, stills, final. The AE Studio system shows clients only the final | days, waiting | Prevents paid rework |

### How many tries a shot takes
| Source | Tries for one kept shot |
|---|---|
| Kalshi, text only, 2025 | 20 to 27 clips [several] (s) |
| Wistia, 2025 | over 600 clips for one ad; kept number not given [one] |
| invideo's own production, 2026 | about 4 (164 made, 41 kept) [one, a vendor] (s) |
| [DomoAI's advice](https://domoai.app/blog/ai-product-videos-without-warping-the-product) for product shots | 4 to 6 takes [one, a vendor] |
| [A test of nine products on Kling 3.0](https://ofox.ai/blog/kling-3-0-first-last-frames-product-ads/) | with first AND last picture given, all nine ended nearer the wanted picture. It still failed in its own way: a sealed candle opened its lid in the middle and closed it again [one, measured] |

I design for **4 takes per shot when first and last pictures are approved**, and stop at 6. This is my planning number, not a fact.

### Keeping the product the same
Causes of drift [one vendor, agrees with several others]: the model does not know a label is a label; more movement means more invented
frames; bottles bend their label, pouches are worst. What works:
1. A real, sharp front photo, never a written description. An approved still made from it is the first frame.
2. A last frame too, so the model travels between two true pictures.
3. Small movement: slow push in, still camera, light moving over the product, turns of 15 degrees or less. No full spins,
   no fast zoom into the label, no side that no photo shows.
4. The **composite**: generate the world without the product, lay the real cut-out photo on it. The label cannot melt.
5. Look at the first frame, the middle and the last. The candle above passes at both ends and fails in the middle.

Keeping a **person** the same: one approved sheet of an invented person (front, side, three-quarter, close) used as reference in every shot.

### The services, as tools
"API" means a program can call it, so a tool of the app could. All API services work the same way: send an order, get a
number back, ask every few seconds, fetch the file before it is deleted.

**Clips**

| Service | Goes in | Comes out | How a tool calls it | Price of a 5-second shot | Wait | Limits, refusals | Owner and ads | Goes wrong most |
|---|---|---|---|---|---|---|---|---|
| **Higgsfield API** (one key, 50+ models of others: Kling, Seedance, Wan, MiniMax, PixVerse, LTX) | by model: text, picture, first and last frame, references | by model | [Yes](https://docs.higgsfield.ai/docs/help/faq): key, Python or web calls, an [estimate call](https://docs.higgsfield.ai/docs/concepts/billing-and-retention.md). Prepaid, $5 least, [stops at zero](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-the-higgsfield-api.md) | [from](https://higgsfield.ai/blog/higgsfield-api) $0.37 (Seedance 2.5), $0.56 (Kling 3.0), $1.00 (Wan 3.0) | [Kling 8 s: 77 s at 720p, 191 s at 1080p](https://higgsfield.ai/blog/how-long-ai-video-generation-takes) (s) | failed and refused orders are not charged; files kept 7 days; money expires after a year | claims no ownership; "ads, and client work" allowed; **may train on what you send and make** ([terms](https://higgsfield.ai/terms-of-use-agreement)) | as the model used |
| **Higgsfield Marketing Studio, video** | product picture or shop link, template, invented presenter | up to 15 s ad with voice and sound | **Not by API** (pictures only). By its web page, or its connection for agents ([MCP](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp)), with a plan's credits | [whole 15 s ad: 90 to 107.5 credits, $4.41 to $5.27](https://higgsfield.ai/blog/ai-product-videos-no-studio) | not found | a wrong video can only be made again, not changed | as above | voice and pacing vary (its own words) |
| **Runway API** (own models, and Kling, Seedance, Veo, Gemini, Hailuo, Wan) | [by model](https://docs.dev.runwayml.com/guides/models/) | by model, 3 to 45 s, to 4K | [Yes](https://docs.dev.runwayml.com/guides/pricing/): 1 credit = $0.01 | $0.60 Gen-4.5; $0.60 Kling 3.0 Pro silent; $1.18 Kling 4.0 1080p | not found | first level: 1 job at a time, 50 a day, [$100 a month](https://docs.dev.runwayml.com/usage/tiers/); a picture or text **refused at the door is still charged** ([codes](https://docs.dev.runwayml.com/errors/task-failures/)) | claims no ownership, commercial use free, trains on it, wants "Powered by Runway" shown in apps ([terms](https://runway.com/terms-of-use)) | logos and laid-over text in the input make jobs fail (its own docs) |
| **Kling** (3.0, 4.0, 4.5 preview) | text; first, middle, last frames (up to 10); up to 10 pictures, 7 "elements" ([guide](https://kling.ai/document-api/api/usage-guide/kling-4-0.md)) | 3 to 30 s, 720p to 4K; own sound possible | Yes, its own API, or through others | [silent 3.0: $0.42 at 720p, $0.56 at 1080p; 4.0: $1.18; 4.5: $0.33 rough, $1.23 full](https://kling.ai/document-api/pricing/base/video.md) | 1 to 3 min (above) | may add subtitles or music unless told not to; a bought pack is not refunded | output is yours, commercial use not restricted, **does not train on API data** ([terms](https://kling.ai/document-api/guides/protocols/paid-service.md)) | label text, lids that open, product cut off at the bottom |
| **Seedance** (2.0, 2.5, 2.6) | text, pictures, clips, sound as references | 4 to 30 s, 480p to 4K, own sound | BytePlus, Runway, Higgsfield | Runway: $1.50 at 720p, $3.40 at 1080p (2.5) | 2 to 4 min (s) | **refuses any uploaded picture with a real face**, unless that person has verified and agreed; offers invented faces ([BytePlus](https://docs.byteplus.com/docs/en/modelark/seedance-portrait-asset-guide.md)) | not read | not found, beyond the general faults |
| **Google**: Gemini Omni 1.2 Flash; Veo 3.1 | text, frames, references (Veo: up to 3 pictures) | Veo: 4, 6 or 8 s, always with sound | Yes. The Veo preview models were due to [close on 22 Oct 2026](https://aistudio.google.com/docs/veo); Omni replaces them; Runway still lists Veo 3.1 | [Omni: $0.35 at 720p, $0.52 at 1080p](https://aistudio.google.com/docs/pricing); Veo via Runway: $1.00 silent, $2.00 with sound | Veo: 11 s to 6 min | refused clips not charged (Veo); adults only from pictures; invisible mark in every file; files kept 2 days | not read | not found |
| **Luma** Ray 3.2 | text, frames, a clip to edit or reshape | 5 or 10 s, to 1080p | [Yes](https://docs.agents.lumalabs.ai/guides/pricing/) | 100 credits at 720p, 400 at 1080p; the dollar value depends on the plan | not found | reshapes a clip to another format (paid per second) | not read | not found |
| **Pika** 2.5 | text, first and last picture | 5 to 10 s | Unclear: sources disagree on API and price | $0.20 at 720p by one guide, about $1 by another | not found | | not read | not found |
| **Sora** | | | **Do not design on it.** OpenAI announced the end of the app for 26 April and of the API for [24 September 2026](https://help.openai.com/en/articles/20001152-what-to-know-about-the-sora-discontinuation) (s) | | | | | |

**First pictures**

| Service | Goes in and out | Price | Note |
|---|---|---|---|
| Nano Banana 3 (Google; also in Runway) | text and pictures in; 1K to 8K out | [$0.034 at 1K, $0.05 at 2K, $0.11 at 4K](https://aistudio.google.com/docs/pricing) | made for changing a picture while keeping the object |
| GPT Image 2 (OpenAI; also in Runway) | text and pictures in | $0.01 to $0.41 through Runway | often used for the look, then another model for the exact product [one] (s) |
| Higgsfield Marketing Studio Image, Soul | product picture in, ad picture out | from $0.006 and $0.003 | on the Higgsfield API |

**Presenters (invented people who talk)**

| Service | API | Price | Rules that matter |
|---|---|---|---|
| HeyGen | Yes | sources disagree: $0.60 to $7.20 a minute (s) | custom faces and voices only with the person's clear consent; no politics ([policy](https://www.heygen.com/moderation-policy)). Its rule on paid ads: not found |
| Synthesia | not checked | not checked | its [policy](https://www.synthesia.io/legal/acceptable-use-policy) bars its stock presenters in paid social ads without written consent (s): **so not for ads** |
| Creatify | Yes | 5 of its credits per 30 s (s) | shop link to ad |
| Arcads | only on a dear plan, by reviewers | about $11 a video (s) | hides its prices |

**Sound**

| Source | API | Price | May it be in a paid ad? |
|---|---|---|---|
| Google voice (the app has it) | Yes | about $30 per million letters for the Chirp 3 HD voices (s): cents per ad | "in your applications or media" under its terms (s); ads are not named. Likely yes [mine] |
| ElevenLabs voice | Yes | about $0.02 per 1,000 letters on its v3 model through Runway: under a cent per ad | paid plans: commercial use (s) |
| TikTok's Commercial Music Library | in TikTok | free | ads on TikTok only: ["Commercial Uses outside of TikTok are not permitted"](https://www.tiktok.com/legal/page/global/commercial-music-library-user-terms/en) |
| YouTube Audio Library | no | free | not settled: one vendor says paid ads are not clearly covered (s) |
| A track bought with an ad licence | no | from about $29 a track at one vendor (s) | yes, if the licence names paid ads, all platforms and client work |
| Eleven Music, Google Lyria (music made by a service) | Yes | Lyria: $0.08 to $0.10 a song | Eleven: commercial use except TV and film; its small plans are for individuals ([terms](https://elevenlabs.io/eleven-music-model-specific-terms)); older accounts had ads forbidden (s) |
| The clip model's own sound | with the clip | Kling 3.0 at 1080p: $0.17 a second instead of $0.11 | owned like the clip, but sound changes at every cut |

A word on Higgsfield itself: in February 2026 its X account was suspended and there were public complaints about its
marketing and billing ([The Register](https://www.theregister.com/2026/02/06/higgsfield_ai_job_loss/) and others) (s). A prepaid API balance of a few dollars limits that risk; a yearly plan does not.
