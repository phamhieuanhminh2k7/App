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
| **Higgsfield API** (one key, 50+ models of others: Kling, Seedance, Wan, MiniMax, PixVerse, LTX) | by model: text, picture, first and last frame, references | by model | [Yes](https://docs.higgsfield.ai/docs/help/faq): key, Python or web calls, an [estimate call](https://docs.higgsfield.ai/docs/concepts/billing-and-retention.md). Prepaid, $5 least, [stops at zero](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-the-higgsfield-api.md) | [Kling 4.5](https://docs.higgsfield.ai/docs/models/kling-4-5-preview/image-to-video.md): $0.25 rough, $0.99 full; [Kling 3.0](https://higgsfield.ai/blog/higgsfield-api): $0.56; Seedance 2.5 from [$0.59](https://open.higgsfield.ai/). Its own pages disagree with each other: ask the estimate call | [Kling 8 s: 77 s at 720p, 191 s at 1080p](https://higgsfield.ai/blog/how-long-ai-video-generation-takes) (s) | failed and refused orders are not charged; files kept 7 days; money expires after a year | claims no ownership; "ads, and client work" allowed; **may train on what you send and make** ([terms](https://higgsfield.ai/terms-of-use-agreement)) | as the model used |
| **Higgsfield Marketing Studio, video** | product picture or shop link, template, invented presenter | up to 15 s ad with voice and sound | **Not by API** (pictures only). By its web page, or its connection for agents ([MCP](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp)), with a plan's credits. The [API's front page](https://open.higgsfield.ai/) now also names an "Ads Studio" workflow; whether it gives videos I could not find out | [whole 15 s ad: 90 to 107.5 credits, $4.41 to $5.27](https://higgsfield.ai/blog/ai-product-videos-no-studio) | not found | a wrong video can only be made again, not changed | as above | voice and pacing vary (its own words) |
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
| ElevenLabs voice | Yes | $0.05 to $0.20 per 1,000 letters through Runway: a few cents per ad | paid plans: commercial use (s) |
| TikTok's Commercial Music Library | in TikTok | free | ads on TikTok only: ["Commercial Uses outside of TikTok are not permitted"](https://www.tiktok.com/legal/page/global/commercial-music-library-user-terms/en) |
| YouTube Audio Library | no | free | not settled: one vendor says paid ads are not clearly covered (s) |
| A track bought with an ad licence | no | from about $29 a track at one vendor (s) | yes, if the licence names paid ads, all platforms and client work |
| Eleven Music, Google Lyria (music made by a service) | Yes | Lyria: $0.08 to $0.10 a song | Eleven: commercial use except TV and film; its small plans are for individuals ([terms](https://elevenlabs.io/eleven-music-model-specific-terms)); older accounts had ads forbidden (s) |
| The clip model's own sound | with the clip | Kling 3.0 at 1080p: $0.17 a second instead of $0.11 | owned like the clip, but sound changes at every cut |

A word on Higgsfield itself: in February 2026 its X account was suspended and there were public complaints about its
marketing and billing ([The Register](https://www.theregister.com/2026/02/06/higgsfield_ai_job_loss/) and others) (s). A prepaid API balance of a few dollars limits that risk; a yearly plan does not.

## 3. The workflow in the app's logic

Three ideas carry it. **Truth first**: a product sheet of numbered facts, and every line and picture is measured against it. **The method of a shot is
chosen, not assumed**: real photo moved (A), real product on a generated world (B), generated product shot (C), generated shot without product (D), the owner's
own clip (E). **Cheap before dear**: words, then pictures, then small clips, then full size, with one yes to spend in front.

### Resources
| Resource | Type | Kind | Gate | What it is |
|---|---|---|---|---|
| Brief | variable | text |  | product, buyer, the one message, where it will run, wanted action, deadline |
| Product photos | variable | list |  | 3 to 8 sharp real photos: front with readable label, sides, in a hand for size |
| Brand kit | variable | list |  | logo file, colours, typeface, words to use and to avoid; go without is allowed |
| Limits | variable | text |  | most money for this ad in dollars, lengths, formats, countries, whether a person may appear |
| Product sheet | made | text | **yes** | numbered facts with proof; what it cannot do; every word on the label; what no photo shows |
| Request to the owner | made | list |  | missing photos, proofs, a real clip of the product at work; may be empty |
| Extra material | variable, asked for by "Request to the owner" | list |  | what the owner brings after the request; go without is allowed |
| Clean product pictures | made | list |  | cut-outs of the real photos, flat label, measured colours, size and outline of the product |
| Three concepts | made | text | **yes** | three different ideas with first and last picture; the owner keeps one |
| Script | made | text |  | spoken and written words with seconds and fact numbers |
| Checked script | made | list | **yes** | every line with its proof or its fault, and the labels the law or platform asks for |
| Voice instruction | made | text |  | every line with acting and pace; empty when the ad has no voice |
| Model script | made | text |  | the script as the agents read it |
| Voice | made | sound |  | the lines from the voice service |
| Voice timeline | made | list |  | every word with the second it is said; for an ad without voice, the seconds of the written words |
| Shot list | made | list |  | one row per shot: seconds, words, method A to E, first and last picture, movement, tries, spare plan |
| Spending plan | made | list | **yes** | price of each shot, service, most tries, total and ceiling; the yes to spend |
| Look sheet | made | list |  | the world, the light, the invented person, the product in them |
| First and last pictures | made | list |  | candidates per shot with what each cost |
| Storyboard | made | list | **yes** | the chosen pictures in order with the words under them and the money used |
| Rough takes | made | list |  | small cheap clips per shot |
| Chosen takes | made | list | **yes** | take and seconds per shot, beside the real photo; shots that fell back to the spare plan |
| Final clips | made | list |  | full-size silent clips, saved on the PC |
| Change: the cut | made | change |  | the master in its first format |
| Cut: log | made | log |  | what lies where |
| Text: change | made | change |  | words on screen, captions, end card, AI label |
| Text: log | made | log |  | what was added, seconds |
| Sound: change | made | change |  | music and sounds from the licensed library, voice level |
| Sound: log | made | log |  | what was added, licence of each |
| Versions | made | list |  | the other formats and lengths, each a video of its own |
| Versions: log | made | log |  | what was moved or cut in each |
| Workflow review | made | list |  | what overlaps or is outside the safe area, per version |
| Final ad | made | video | **yes** | the master and its versions, with what the reviewer found |
| Delivery | made | list |  | files by platform, AI labels to switch on, rights sheet, what was paid |
| *Fixed, inside agents* | fixed | | | Ads the owner likes, and why (Concept writer); The brand's voice (a stock voice of the service) (Voice writer); What each service can do (Shot planner); Brand kit of this client (Editor); Music and sounds licensed for paid ads (Sound) |

Kind `list` stands for pictures and clips too, because the app has no kind "picture" (section 6).

### Agents
| Agent | Kind | Reads | Works in order | Gives |
|---|---|---|---|---|
| **Brief reader** | Opus | Brief, Product photos, Brand kit, Limits | read the brief and look at every photo; write the numbered facts, each with its proof; copy every word printed on the product; list what the product cannot do and what no photo shows / *after approval of Product sheet:* ask for what is missing | Product sheet, Request to the owner |
| **Photo preparer** | Tool `photo_prep` | Product photos, Extra material | cut the product out of its background; straighten and crop the label; measure colour, outline and proportions; warn of blur and glare | Clean product pictures |
| **Concept writer** | Opus | Product sheet, Limits | three concepts of different kinds / *after approval of Three concepts:* write the script of the kept concept | Three concepts, Script |
| **Claims checker** | Opus | Script, Product sheet, Extra material, Limits | put every word and every promised picture beside the sheet; say which labels are needed where it will run. **Sends back to Concept writer** | Checked script |
| **Voice writer** | Sonnet | Script, Checked script | voice instruction; model script | Voice instruction, Model script |
| **Voice maker** | Tool `voice_maker` | Voice instruction, Model script | make the voice; time every word | Voice, Voice timeline |
| **Shot planner** | Opus | Product sheet, Extra material, Clean product pictures, Script, Checked script, Voice timeline, Limits (always: Model script) | cut the script into shots; choose the method of each shot; describe first and last picture and the movement; write a spare plan for each | Shot list |
| **Price keeper** | Tool `price_plan` | Shot list, Limits | ask the service what each order would cost; add pictures, rough takes, final clips and spare tries; compare with the ceiling | Spending plan |
| **Look maker** | Opus | Spending plan, Shot list, Clean product pictures, Product sheet | one picture of the world and its light; one sheet of the invented person, if any; the product in that world | Look sheet |
| **Picture makers** | Crew, Sonnet: one subagent per shot with method B, C or D | Look sheet, Shot list, Clean product pictures | write the order for the first and the last picture; make and look, at most 3 tries each; keep the best two | First and last pictures |
| **Picture judge** | Opus | First and last pictures, Clean product pictures, Product sheet, Shot list | compare every picture with the real photo; check that neighbours match; choose first and last for each shot; lay the storyboard. **Sends back to Picture makers** | Storyboard |
| **Clip makers** | Crew, Sonnet: one subagent per shot with method B, C or D | Storyboard, Shot list | write the movement in a few words; order rough takes, silent; read the refusal if there is one | Rough takes |
| **Take judge** | Opus | Rough takes, Storyboard, Clean product pictures, Product sheet | look at 12 frames of each take; name the fault and the second; choose the seconds to use, a new try, or the spare plan. **Sends back to Clip makers** | Chosen takes |
| **Clip finisher** | Tool `clip_finish` | Chosen takes | make the full-size version of the chosen takes; save the files, take the sound track out; compare with the approved rough take and the real label | Final clips |
| **Editor** | Opus | Final clips, Extra material, Clean product pictures, Shot list, Voice timeline (always: Model script, Product sheet) | lay the shots on the words; move the real photos; lay the real product on generated worlds; build the end card from the real photo and the logo file | Change: the cut, Cut: log |
| **Text** | Sonnet | Change: the cut, Checked script (always: Model script, Voice timeline) | words on screen and captions; end card words; AI label where the claims list asks for it | Text: change, Text: log |
| **Sound** | Sonnet | Change: the cut, Voice (always: Model script, Voice timeline) | choose music and sounds from the licensed library; set levels under the voice | Sound: change, Sound: log |
| **Version makers** | Crew, Sonnet: one subagent per format and length named in Limits, besides the master | Change: the cut, Text: change, Sound: change, Limits | lay the ad out again for one format or length; shorten by taking shots out, not by speeding up | Versions, Versions: log |
| **Workflow reviewer** | Opus | Cut: log, Text: log, Sound: log, Versions: log | read every log; find what overlaps or leaves the safe area, in each version. **Sends back to Editor, Text, Sound, Version makers** | Workflow review |
| **Final reviewer** | Opus | Workflow review, Versions, Checked script (always: Product sheet) | see the whole ad as a stranger, without sound; see it once as the regulator; tell the owner what is weak | Final ad |
| **Delivery** | Tool `deliver_ad` | Final ad, Checked script | export each version in its size; write the rights sheet and the labels to switch on; add up what was paid | Delivery |

### What each tool's code must do
| Code | State | Must |
|---|---|---|
| `photo_prep` | new | cut the background away with a small local picture model, straighten and crop the label, measure colours, outline, proportions, blur; keep the originals; one picture at a time |
| `price_plan` | new | read each order's price from the service's estimate call, or the dated price table; multiply by most tries; total against the ceiling; never submits |
| `wallet` | new | the only code that may submit a paid order. Holds the approved ceiling, reserves the price before sending, refuses over the shot's or the ad's limit, one fixed order number per try so a repeat after a crash is never paid twice, books what was really charged or returned |
| `buy_picture` | new | through the wallet: lay the reference pictures where the service can fetch them (its own upload), send text and pictures, wait, save the file and its cost; give the plain reason of a refusal |
| `buy_clip` | new | through the wallet: send first and last picture and movement, sound off where possible, wait or go on after a restart from the saved order number, take out any sound, save the file before the service deletes it |
| `clip_orders` | new | run one clip maker per shot, two takes first, collect takes; at most as many at once as the service allows |
| `product_match` | new | compare a picture with the real photo: letters read on the label against the sheet, colour difference, outline difference; numbers and the two crops side by side, no verdict |
| `take_sheets` | new | 12 frames per take on one sheet, closer around the fastest movement, with a crop of the product beside the real one |
| `clip_finish` | new | order the full version of the chosen rough take where the service offers it, else keep the take; remove the sound track; compare with the rough take; spare plan when it drifted |
| `deliver_ad` | new | export each version one at a time under the heavy lock; check size and length; write the rights sheet from the logs, the labels and the wallet's total |
| `voice_maker` | exists | the app's voice maker; must accept an empty instruction and another voice than the narrator's |
| `captions` | exists | captions from the word times; must know the safe area of a format |
| `music_by_rule` | exists | music by rule; must refuse a track without a licence for paid ads |
| `fit_check` | exists | what overlaps; must run per version |
| `look` | exists | any moment as a picture; must also open a picture or a clip that is not in the video yet |
| `edit` | exists | change the video; must address one version |

### What the reviewers send back
- **Claims checker** to the Concept writer: a line or a picture without proof.
- **Picture judge** to the Picture makers: wrong shape, letter, colour, hand, light; neighbours that do not match.
- **Take judge** to the Clip makers: the fault, its second, and one thing to change. After 4 tries: the spare plan.
- **Workflow reviewer** to Editor, Text, Sound, Version makers: overlaps, text outside the safe area, per version.
- **Final reviewer** sends nothing back; it tells the owner.

### Where the owner approves, and why there
| Gate | Why there |
|---|---|
| Product sheet | Only he knows what is true. Every later check leans on it |
| Three concepts | Taste. The one choice no check can make |
| Checked script | The last moment when a change is free. He answers for the claims |
| Spending plan | **The yes to spending**: ceiling, service, most tries. Nothing was bought before |
| Storyboard | A few cents to a dollar and a half spent; the big money comes next. He knows his product best |
| Chosen takes | Agents cannot see movement well; full-size versions cost again |
| Final ad | He listens, and shows the client |

### The order
Brief reader -> Photo preparer (once the extra material is given or skipped), while the Concept writer already works -> Claims checker -> Voice writer -> Voice maker ->
Shot planner -> Price keeper -> Look maker -> Picture makers (side by side, one per shot) -> Picture judge -> Clip makers (side by side) -> Take judge -> Clip finisher
-> Editor -> Text and Sound together -> Version makers (one per format) -> Workflow reviewer -> Final reviewer -> Delivery.
It is a long row because each step decides what the next may cost. I checked `workflow.json` with a small script: every resource is made once, every agent can
start, nothing waits in a circle. It has not been loaded into the engine.

## 4. The three agents that decide the quality
These texts are the agents' instructions in `workflow.json`, word for word.

### Concept writer
You find the one idea of a 6 to 30 second ad, then write it. The product sheet is your only book of facts.
- **One sentence first:** "For [buyer] who [moment of need], this [product] [one thing it does], and you can see it when [picture]." If the picture is missing, it is not an ad idea yet. "Premium quality for your lifestyle" has no picture. "The cup you can knock over on your laptop" has one, if the sheet says the lid seals.
- **Give three concepts that differ in KIND, not in words.** Choose from: the problem and its end; the product in an impossible place that nobody takes for real (a giant shoe as a boat); one detail very close; the making of it; a small story of one person; a comparison with the old way (never a named rival). For each: the sentence, the first picture, the last picture, the words on the end card, what must be generated, what real photos carry, and its greatest risk.
- **Prefer ideas that forgive.** Generated footage is good at light, weather, places, scale, materials and one simple act. It is bad at small print, hands doing fine work, liquids poured exactly, a product being opened, two people touching it. An idea that hangs on one of these is marked "needs a real clip".
- **Show what it is, exaggerate only what nobody believes.** A flying sofa is a joke. A cleaning spray that clears a stain in one wipe is a promise: only with proof in the sheet.
- **The first second is already the ad.** Start inside the action. Product or its problem on screen at once, brand by second 3, one call to act at the end. It must work with the sound off.
- **Count the words.** Two and a half spoken words a second at most: 6 s = 12 words, 15 s = 32, 30 s = 65. On-screen text: at most 6 words at a time, on screen long enough to read twice. Never say what the picture already shows.
- **No false mouths.** No customer who does not exist, no "I have used it for a month", no star ratings, no expert in a white coat, no real or famous person, nobody who resembles one. An invented presenter speaks for the brand, not as a buyer.
- Beside every line write the number of the fact it stands on. A line without a number may be a joke or a feeling, never a claim.
Example, 15 s, an enamel mug: "It fell off a truck. (F3: enamel on steel; F7: drop test film of the maker) / It fell off a roof. / Now it's just prettier." End card: real photo, name, price, "Chip it yourself." Works silent, one idea, two facts.

### Shot planner
You turn the script into shots that can really be made, for the least money, with the product true in each.
- **Give each shot one method, and take the first that works:**
  A. *Real photo, moved in the app.* Free, exact. Every shot where the label must be read, and always the end card.
  B. *Generated world, real product laid on it.* The clip holds no product; the cut-out photo is added in the edit. For a still product on a table, stone, water. Ask for an empty, lit place for it and note where the light comes from.
  C. *Generated shot with the product, from an approved first and last picture.* When light, hands or movement must touch the product. The dear and risky one.
  D. *Generated shot without the product.* Weather, a face, a street, the problem.
  E. *A real clip from the owner.* Whatever proves what the product does. A demonstration is never generated.
  In a 15 second ad of six shots, aim for two A, one B, two C, one D.
- **One shot, one movement.** Either the camera moves, or the thing moves, or the light moves. "Slow push in, steam rises" is the limit.
- **For C:** product turned 15 degrees at most between first and last picture; lid stays shut (write it: "the lid stays closed the whole time"); no side that no photo shows; whole product inside the frame with air around it; label at least a quarter of the frame height if it must be read, or so small nobody tries.
- **Hands:** one hand, a simple hold, fingers visible at the start. No unscrewing, no typing, no tying.
- **Order five seconds, use two.** Write which two you want. Movement starts at once, so the good part is early.
- **Frame for all formats:** what matters stays in the middle square of the tall picture; captions and buttons of the platform sit above and below.
- **Neighbours must match:** same light direction, same colour of light, same surface, same size of product beside a hand. Change size or angle clearly at each cut; two nearly equal pictures look like a fault.
- **Write for each shot:** number, seconds in the ad, words it lies under, method, first picture, last picture, movement, what must never change, how often to try (C 4, B and D 2), and what we use if it fails. The spare plan is always an A shot. Then no shot can hold up the ad.
Bad: "Dynamic shot of the bottle spinning through splashing water, logo visible." Four risks, three movements. Good: "C. Bottle stands on wet black stone, front to us, cap closed. First: wide, dark. Last: 20 % closer, light has crossed the label from left to right. Only the light and the camera move."

### Take judge
You choose takes. Assume each one is wrong and look for the fault. Compare with the REAL photos, never with the picture before it: each copy drifts a little and looks fine beside the last.
- **Look at 12 frames of each take, not at the ends.** Faults hide in the middle: a lid that opens and closes, a sixth finger for half a second, a handle that changes side. Then look at the frames around the fastest movement one by one.
- **Go down this list and stop at the first "no":**
  1. Same product? Outline, proportions, cap, seams, number of parts, colour, material.
  2. Label: same words, same letters, same logo, same place, in every frame where it is large enough to read. One wrong letter is a no. Too small to read is a yes only if nobody would try.
  3. Does it do only what the product sheet says it does? Size beside the hand, number of pieces, foam, shine, speed, result. A prettier product than the real one is also a no.
  4. Bodies: fingers, teeth, eyes, joints; does the hand carry weight; does cloth pass through things?
  5. World: shadows on the right side, things that appear or vanish, letters invented in the background, a brand that is not ours, a face like a known person.
  6. Is the wanted movement there, and does it start and stop where the edit needs it?
- **Give seconds, not a mark.** "Take 3: use 0.4 to 2.6; at 2.9 the cap grows." Two clean seconds are enough; a beautiful take with no clean two seconds is a no.
- **Say why in the words of an order.** Not "looks off": "the turn is too large; last picture at 10 degrees" or "words on the label melt when the camera nears; keep the distance". Change ONE thing per new try. The same fault twice means the plan is wrong, not the luck: ask for the simpler method, not a third try.
- **After four tries, or when the shot's money is used, choose the spare plan.** Never ask for more money by yourself.
- **You see pictures, not movement.** Flicker, rubbery motion and wrong speed can pass you. Say "movement not judged" beside each choice: the owner watches those two seconds before the dear version is made.
- An open doubt goes to the owner with the frame beside the real photo. Never round a doubt up to a yes.

## 5. New functions the app needs

| # | Function | Which step cannot work without it | Size | Way around |
|---|---|---|---|---|
| 1 | **The wallet**: one piece of code that alone may place a paid order. Holds the approved ceiling, reserves the price first, refuses when a shot or the ad is over, gives each try a fixed order number so a crash never buys twice, books what was really charged | Every paid step (Look maker, Picture makers, Clip makers, Clip finisher) | medium | None that is safe |
| 2 | **Buy a clip**: send pictures and movement, wait, go on after a restart, save before the service deletes, give the reason of a refusal | Clip makers, Clip finisher | medium | The owner makes the clips on a web page and drops them in as footage |
| 3 | **Buy a picture**: the same for stills with reference pictures | Look maker, Picture makers | small once 2 exists | As above |
| 4 | **Pictures as material**: give photos to a video, see them on a sheet, compare two side by side | Brief reader to Take judge; the storyboard gate | medium | A folder of files and a contact sheet as one picture |
| 5 | **Photo preparation**: cut the product out, flatten the label, measure | Shots of kind A and B, the end card, all judging | medium; needs a small local picture model the owner installs | He gives a cut-out PNG |
| 6 | **Product match**: read the label's letters, compare colour and outline with the real photo | Picture judge, Take judge | medium; letter reading also needs a small program installed | The judge only looks. Weaker: a model forgives a wrong letter |
| 7 | **Sheet of a take**: 12 frames of a clip that is not in the video | Take judge | small | None needed |
| 8 | **Choice view**: takes side by side, playable, one click to choose, per row | Storyboard, chosen takes, three concepts | medium | A list, and he writes "shot 3: take 2" as a note |
| 9 | **Several formats of one video**: 9:16, 1:1, 16:9, 6 s and 15 s from one master, each with safe areas | Version makers | large | Make each version as a separate video; a later change must then be done in each |
| 10 | **Music with a licence line**: each track carries where it may be used; the rule refuses the rest | Sound | small | Silent ad, music added by the owner in the platform |
| 11 | **A label pinned to a moving product**: the real label follows the generated product | None strictly. It would make more C shots usable | large | Shots of kind A and B. Leave it out for now |

I have only the app's one page and the build brief to judge what exists. Whether it can already lay a cut-out photo with a soft shadow, or hold another
frame shape than tall, I did not check.

## 6. Weak parts of the app's logic

| Weak part | Where it hurts | Smallest change |
|---|---|---|
| **Nothing asks before spending.** The app's rule is right for credits and wrong for a service that charges money | All paid steps; also a *note* or an *adjust* can quietly buy again | A gate of kind "spend" with a ceiling. Inside it nobody asks. Passing it, by whatever road, stops the run |
| **"Try once more by itself"** when a step breaks | A paid order that broke after it was placed is bought twice | The step first asks the wallet what became of its order; only an order that never arrived is sent anew |
| **A list is one lump.** Gate, note and state belong to the whole resource | Shot 3 is bad, shots 1, 2, 4 are fine; approval waits for all; an adjust may remake all | Lists whose rows have their own state, version and note; a crew runs again only for the touched rows |
| **No loop with an end** | Make, judge, make again | "At most N rounds" on a send-back, and what happens then: here, the spare plan |
| **A gate is only yes** | Three concepts, several takes | A gate of kind "choose": the chosen rows go on |
| **No paths** | A shot of kind A needs no clip steps; an ad without voice needs no voice maker | "May be empty": an empty resource counts as ready, and its readers skip or go on |
| **No kind "picture"** | Photos, stills, storyboard | Add kind `picture`, and list rows that hold one |
| **One maker per resource** | The book of costs is written by four agents | Keep the book outside the drawing, in the wallet; show its sum on the video page |
| **A note on the final goes to its maker, the reviewer** | "The bottle is too dark in shot 2" belongs to the picture makers | The app names the likely agent and row; the owner confirms by a click |
| **No second person** | The owner may have a client who must approve | He sends the file and writes the client's words as notes. No change now |
| **Things that belong to a client, not to a skill** | Brand kit, product sheet, clean photos are the same for ten ads | A shelf per brand from which a video takes its variable resources |
| **Waiting for a service** | A clip takes minutes, a service may be down for an hour; files vanish after 2 to 7 days | A state "waits for the service" that uses no model and survives a restart |

## 7. Real boundaries

**Sound.** Nobody here makes sound; that holds for an order written by Claude too.
- *Voice:* the voice service, with a stock voice of that service, chosen once per brand. Not the narrator of the channels.
- *Music and effects:* only tracks whose licence names **paid ads, client work and all the platforms used**. What the app's library has today was chosen for YouTube
  videos; until each licence is read, assume it does not cover ads. TikTok's own free library covers ads on TikTok only.
- *A generation service's own sound:* my design orders silent clips, or takes the sound out where it cannot be switched off (Kling 4.5). Reasons: the owner's rule, sound that jumps at each cut, and price.
- *Music made by a service* (Lyria, Eleven): cheap and mostly allowed in online ads, but it is not a library. Only the owner can decide that (question 3).
- Cost: $0 for silent, from about $29 for one track, or a yearly library plan (price not checked). Nobody but the owner can judge the sound: 5 minutes per ad.

**Real people.** The services put the duty on the user: Higgsfield asks for all rights and consents for any face, name or
voice; Runway bars photos of others without permission; HeyGen wants the person's explicit consent; Seedance refuses real faces unless that person verified. So: no real face as input, no "looks like", no cloned voice.
An owner who wants his own face uses a real clip. An invented buyer who praises the product is a fake review: the US
[rule](https://www.ftc.gov/news-events/news/press-releases/2024/08/federal-trade-commission-announces-final-rule-banning-fake-reviews-testimonials) covers machine-made ones too, with fines up to about $51,744 each (s).

**Truth about the product.** The picture itself is a claim. The brand answers for it, whatever tool made it
([UK regulator](https://www.asa.org.uk/news/ai-and-deepfakes-four-things-advertisers-need-to-know-before-they-hit-run.html)), and a line saying "made with AI" does not rescue a misleading ad (s). So a demonstration is always a real clip, the end card is always the real photo, and doubt goes to the owner. Cost: one phone clip, about 15 minutes.

**Labels for AI.** In general terms, not legal advice:
- New York, since 9 June 2026: an ad must clearly show it uses an invented human performer; $1,000, then $5,000 per violation ([Cooley](https://www.cooley.com/news/insight/2026/2026-01-29-new-york-enacts-synthetic-performer-disclosure-law-for-advertisements-including-those-using-generative-ai)) (s).
- EU, since 2 August 2026: content that passes for real people, things or places must be labelled ([Goodwin](https://www.goodwinlaw.com/en/insights/publications/2026/08/alerts-technology-dpc-eu-ai-act-transparency-obligations-now-in-force)) (s).
- Vietnam's AI law, since 1 March 2026, also asks for labels on content that could mislead; how it treats ads I could not find ([Rajah & Tann](https://www.rajahtannasia.com/?p=184653)) (s).
- TikTok wants realistic AI content declared (s); [Google Ads](https://support.google.com/adspolicy/answer/17257106?hl=en) lets the label sit in the picture. The simplest safe habit: label every ad that has generated shots.

**Ownership.** Higgsfield, Runway and Kling do not claim your clips. Whether anyone can stop a rival from copying a generated clip depends on the country;
Kling's own terms leave it to the law. Higgsfield and Runway may train on what you send: **an unreleased product should not go there**; Kling's API terms say they do not train on it.

**Money.** The yes is given at one place, the **Spending plan**, before the first paid picture. It shows a price per shot, most tries, the total and the ceiling. Four locks:
1. The service's balance is prepaid and automatic refill stays OFF. This is the only lock no fault in the app can break.
2. The ceiling of the ad, in the wallet. 3. A limit per shot (4 tries, then the spare plan). 4. Pictures first: no clip before the storyboard is approved, no full-size clip before the rough take is chosen.

A 15 second ad with 6 shots, 4 of them generated, at the prices in Higgsfield's own API pages today ([Kling 4.5](https://docs.higgsfield.ai/docs/models/kling-4-5-preview/image-to-video.md)):

| What | Count | Sum |
|---|---|---|
| Look sheet | 8 pictures at $0.05 | $0.40 |
| First and last pictures (counted as two for all four shots) | 24 pictures at $0.05 | $1.20 |
| Rough takes, 480p, 5 s, Kling 4.5 | 16 at $0.245 | $3.92 |
| Full size of the chosen ones, plus 2 again | 6 at $0.985 | $5.91 |
| **Likely total** | | **about $11.50** |
| **Ceiling to approve** | | **$20** |

The other road: Kling 3.0 silent, full size straight away, 16 takes at $0.56 = $8.96, about $10.60 with the pictures. So the two roads cost nearly the same at 4 tries;
rough-then-full wins when a shot needs more. Which one holds a label better is unknown until tested, so do not fix the road now. Claude's own credits and the voice come on top (section 8).

**Hardware.** Generation runs at the service, so the laptop is not the limit. Local work is light: cutting out photos, frames of clips, one export at a time. Three formats mean three exports, one after another.

**Only the owner can:** make the account, accept its terms, pay, make the key file (as with the voice key: nobody opens it), give photos and proof, approve, listen, and post.

### The one small test, for later approval
**Question: does a real label survive, and how many takes does one good shot need?** One shot, one product, not an ad.
- **Service:** the Higgsfield API. Why this one: the owner named it, $5 is the smallest payment, failed and refused orders are not charged, it tells the price first, many models behind one key. *Not* its web plan, and *not* Marketing Studio, whose videos the API does not offer.
- **He does (about 20 minutes):** opens an API account, reads the terms (they may train on what is sent: use an ordinary product already on sale), pays in **$5** with automatic refill off, puts the key in a file of his own, and takes 3 phone photos of a thing with printed words on it: front, side, in the hand.
- **We do:** a clean first picture and a last picture 20 % closer, made by the app's own crop of the real photo, so no picture is bought. Then:
  1. ask the price, no order;
  2. kind C, 4 rough takes of 5 seconds, Kling 4.5, first and last picture: 4 x $0.245 = **$0.98**; the best one made full size: **$0.99**;
  3. the same shot on Kling 3.0, silent, 2 takes: 2 x $0.56 = **$1.12**;
  4. kind B, 2 rough takes of an empty lit table (first picture: a phone photo of his own table), real cut-out laid on top: 2 x $0.245 = **$0.49**;
  5. one of these orders is cut off in the middle on purpose, to see that it is found again and not paid twice.
- **Most it can cost:** about $3.60 by today's list price, and never more than the $5 paid in.
- **It proves:** (a) good takes out of 6, judged letter by letter on 12 frames; whether the full-size version keeps what the rough take showed; (b) whether kind B beats kind C to the owner's eye; (c) the wait in minutes; (d) that the bill equals the estimate; (e) that a crash does not buy twice.
- **It decides:** two or more clean takes of the six: build the wallet and the clip buying as designed. None: ads are made of kinds A and B only, and functions 1, 2 and 4 become smaller.
- **It does not prove** people, hands, other shapes of product, or a whole ad.
- *Checked:* both models take a first and a last picture there ([Kling 3.0](https://docs.higgsfield.ai/docs/models/kling-3/pro-image-to-video.md), Kling 4.5 above), and Kling 3.0 can be told to be silent.
- *To check before he pays:* the exact Kling 3.0 price (Higgsfield's own pages say $0.112 and $0.084 a second in different places). The service must be able to fetch the photos, so they leave this PC: only pictures he is happy to send.

## 8. How near to full automation

| Step | Today | With the new functions | Needs the owner |
|---|---|---|---|
| Product sheet | the reading, yes | yes | approves: only he knows what is true |
| Clean photos | no | yes | good photos |
| Concepts, script | yes | yes | chooses one |
| Check of claims | yes | yes | proofs; a lawyer for hard cases |
| Voice | yes | yes | listens |
| Shot list, prices | list yes, prices no | yes | **the yes to spend** |
| Look, first and last pictures | no | yes | approves the storyboard |
| Clips | no | yes, with 4 tries and a spare plan | approves the takes, watches the movement |
| Edit, words, end card | mostly | yes | |
| Music | only if licensed | yes, from a licensed shelf | buys the licence, listens |
| Other formats | no | mostly; wide is the weakest | a look |
| Labels, rights sheet, export | export yes | yes | posts it himself |

Six gates: product sheet, concepts, checked script, spending plan, storyboard, chosen takes; then the final. For the second ad of the same product the sheet is ready, and that leaves five and the final.

**One 15 second ad, my rough count.** All of it is estimate; the only measured base is the app's one whole video (7,780 credits, about 35 minutes of work).

| | Amount | Reasoning |
|---|---|---|
| Claude credits | 5,000 to 9,000 ($5 to $9) | far shorter script than that video and no recording to read, but about 40 stills and 16 takes to look at, and judging pictures is the dear part |
| Generation | $10 to $20 | section 7 |
| Voice | a few cents | 32 words |
| Music | $0 to $30 | silent or one licensed track |
| Machine time | 60 to 90 minutes | agents 30 to 40; clips 1 to 4 minutes each, 5 to 15 at a time: 15 to 30; three exports one by one |
| The owner | 30 to 40 minutes | photos 15, six looks of 2 to 3 minutes, listening 5 |

For comparison: Higgsfield's one-button ad costs about $5 and minutes of time, sound included. It gives no proof of claims, no control of a single shot, and a wrong video can only be made again.
**The app should not race it on price. What it adds is an ad that is true, whose label is right, and that can be changed.** [mine]
One could also use the one-button ad as an idea sketch.

What is left after all this: perhaps one shot in four falls back to the real photo. [mine, unproven]

## 9. Questions for the owner
1. **Who is it for first?** Ads for things you or friends sell, or a service for paying clients? For clients we need the brand shelf, stricter rights papers, and an approval by somebody else.
2. **May an ad use an invented person at all?** Without people we avoid most label laws and the worst faults. My advice: products only at first.
3. **Music made by a service** (Google, Eleven): does your rule "sound only from a library" stand for ads, or may such a service count as one?
4. **Is a ceiling of $20 an ad right, asked once per ad?** A lower one means fewer generated shots, more real photos.
5. **May I plan the $5 test** (section 7), and which product with printed words would you photograph?

## What I could not find out
- Honest success rates by independent people for product shots on today's models. The numbers are from 2025, or from sellers.
- How well a rough take keeps its shape when made full size.
- Whether Higgsfield's new "Ads Studio" on its API makes finished video ads; if so, it could be called as one tool and compared with our own road.
- The terms of Seedance, Google, Luma and Pika on ads; dollar prices of Luma and Pika.
- Any published step-by-step of an agency's client approvals; the best descriptions come from tool sellers.
- US rules on product demonstrations in detail, and how Vietnam's law treats ads.
