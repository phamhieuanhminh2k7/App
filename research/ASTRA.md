# GPT-6.3 Astra as the one that watches and listens (read 22 December 2026)

Nothing here was tested by us. All of it was read on public pages. Astra came out on 11 December 2026, so it is 11 days old.

Marks: **[OpenAI]** = OpenAI's own page. **[Test]** = someone outside OpenAI tried it. **[Not found]** = no answer found. **[Mine]** = my sum or my reading.

## The answer in short

- It can watch a video and hear its sound. It answers in text only. It makes no voice, no video, no music. [OpenAI](https://developers.openai.com/api/docs/models/gpt-6.3-astra)
- It does not watch every picture. It picks moments, looks, and can go back. So it can miss things.
- It fits best as a **first checker** and a **finder of moments**. It does not fit as the final judge of sound.
- One Short costs about 0.3 to 0.6 dollars to watch (300 to 600 credits). [Mine]
- **Your app's rule says recordings never leave this PC.** With Astra, frames and sound go to OpenAI. You have to decide that first.

## 1. Seeing

| Question | Answer | From |
|---|---|---|
| How is a video given to it? | Through a tool called `video_read`. Two ways. **A:** upload the file to OpenAI, and OpenAI reads it. **B:** the file stays on the PC, and the app cuts out the pictures and sound that Astra asks for | [OpenAI guide](https://developers.openai.com/api/docs/guides/tools-video-understanding) |
| How many pictures a second? | Astra chooses, per stretch of time. OpenAI's example asks for 2 a second. No default or top number is stated | [OpenAI guide](https://developers.openai.com/api/docs/guides/tools-video-understanding) |
| What size are the pictures? | The request names a size (and in way B a crop). OpenAI's example is 768x432. No top size stated for video | same |
| Can the app limit this? | Way B: the app makes the pictures, so it can. Way A: no setting is described | same; [Mine] |
| Can it go back for a closer look? | Yes: a short stretch again, with more pictures a second | [OpenAI launch](https://openai.com/index/introducing-gpt-6-3-astra/); [Test](https://flaviocopes.com/gpt-6-3-astra/) |
| Small text on screen? | Sometimes. OpenAI warns it can miss small text, even when asked for more detail | [OpenAI help](https://help.openai.com/en/articles/20001708-analyze-uploaded-videos-with-video-understanding) |
| Follow one thing from picture to picture? | OpenAI says it can see motion. It also warns of missed fast motion. In one test it caught a red error box that showed for 0.4 seconds, after being told of a bug report | [OpenAI](https://openai.com/index/introducing-gpt-6-3-astra/), [Test](https://flaviocopes.com/gpt-6-3-astra/) |
| Longest video | [Not found]. No number is stated | |
| Largest file | ChatGPT: 512 MB, MP4 or WebM. API: [Not found] in the video guide | [OpenAI help](https://help.openai.com/en/articles/20001708-analyze-uploaded-videos-with-video-understanding) |
| How exact are the times? | OpenAI: can be wrong. Tests: from a few tenths of a second to about 2 seconds off (details below) | see below |

**Times in tests**

| What was checked | How close | From |
|---|---|---|
| A beep and an error box, 14-second clip | Confirmed frame by frame | [Test](https://flaviocopes.com/gpt-6-3-astra/) |
| Chapter points, 2 min 39 s video | Within 0.5 s (one person's video, retold by a blog) | [Test](https://kongchang.com/en/articles/gpt-6-3-astra-hands-on-blind-test-catches-audio-video-desync-from-raw-audio) |
| A moment in a screen recording | Said 24.0 s, the log said 23.2 s | [Test](https://www.atlascloud.ai/blog/tips/gpt-6.3-astra-video-understanding) |
| A spoken request, 45-second call | 23 to 25 s, true 24.7 s | [Test](https://news.sulat.com/2026/12/12/audio-understanding/) |
| Cue points in a music track | 1 to 2 seconds early | [Test](https://sonicfield.org/gpt-6-3-astra-can-hear) |

For cutting video, do not trust its times to the frame. Let it point to the moment, then let code find the exact frame. [Mine]

## 2. Hearing

It gets the sound itself, not only a written copy of the words. [OpenAI](https://developers.openai.com/api/docs/guides/audio-understanding)

| Can it hear... | Answer | From |
|---|---|---|
| Words | Yes. Very good in an outside benchmark (98 of 100 on speech recognition) | [Test](https://arxiv.org/html/2612.22854) |
| Who speaks | No built-in speaker naming. Labels can be wrong | [OpenAI](https://developers.openai.com/api/docs/guides/audio-understanding) |
| Tone of voice | OpenAI says it picks up changes in tone. How well: not measured by OpenAI | [OpenAI](https://openai.com/index/introducing-gpt-6-3-astra/) |
| Background sounds, effects | Yes. A short test got siren, beeps and noise in order, within a few tenths of a second | [Test](https://news.sulat.com/2026/12/12/audio-understanding/) |
| Sound events in harder tests | Finding *when* each sound happens scored only 67 of 100 | [Test](https://arxiv.org/html/2612.22854) |
| Music | Weak on detail: 62 of 100 on questions about recorded music; almost cannot write down notes | [Test](https://sonicfield.org/gpt-6-3-astra-can-hear), [Test](https://arxiv.org/html/2612.22854) |
| Silence, pauses | One user report of a long pause marked correctly. No real test | [Test, second hand](https://flaviocopes.com/gpt-6-3-astra/) |
| Loudness | [Not found]. Do not use it to measure loudness. Free `ffmpeg` does that exactly | |
| Left and right (stereo) | [Not found] | |
| Music sitting under a voice | [Not found] as a test. It should be able to say music is there. Whether it is *too loud*: unknown | [Mine] |
| Sound effect landing on a cut | Partly. It matched a beep to an error box, and found late subtitles by ear. In another test it missed a small sound delay | [Test](https://flaviocopes.com/gpt-6-3-astra/), [Test](https://kongchang.com/en/articles/gpt-6-3-astra-hands-on-blind-test-catches-audio-video-desync-from-raw-audio), [Test](https://creatormagic.ai/blog/gpt-6-3-astra-video-audio-tests/) |
| Does the voice sound natural? | [Not found] as proof. A company matched human judges on *pronunciation* in 204 of 215 clips. That is not naturalness. One outside post says it is no better than reading the words at telling real voices from made ones (seen only in a search summary) | [OpenAI](https://openai.com/index/introducing-gpt-6-3-astra/), [post](https://x.com/matthen2/status/2131514751708795026) |
| Is the sound good? | [Not found]. Your ear stays the judge | |

**How long a sound:** 20 minutes per recording, 100 MiB per uploaded file, and at most 64 MiB of unpacked sound in one request. A longer one is cut into pieces. A 21-minute file was refused in a test. [OpenAI](https://developers.openai.com/api/docs/guides/audio-understanding), [Test](https://news.sulat.com/2026/12/12/audio-understanding/)

## 3. Price

| Per 1 million tokens | Request up to 272,000 tokens | Longer request (whole request costs this) |
|---|---|---|
| What goes in | $8 | $16 |
| The same thing again (cached) | $0.40 | $0.80 |
| What comes out | $40 | $60 |
| Batch (answer later) | half | half |

[OpenAI pricing](https://developers.openai.com/api/docs/pricing). No extra fee for video. Sound counts as 1,200 tokens a minute (about 1 cent). One picture of 768x432 is about 404 tokens (about 0.3 cent). [OpenAI](https://developers.openai.com/api/docs/guides/tools-video-understanding). A full 1080p picture would be about 2,448 tokens (about 2 cents) [Mine, from the rule OpenAI lists for GPT-6 Astra](https://developers.openai.com/api/docs/guides/images-vision).

**Three jobs.** [Mine] The length of the answer is my guess. The real cost depends on how much Astra chooses to look.

| Job | How | Sum | Dollars | Credits |
|---|---|---|---|---|
| 60 s Short, once | sound + 1 picture a second | (24,240 + 1,200) x $8 + 2,000 out x $40 | $0.28 | 280 |
| same | sound + 2 pictures a second | (48,480 + 1,200) x $8 + $0.08 | $0.48 | 480 |
| same | plus one closer look: 3 s at 10 a second | + 12,120 x $8 | $0.58 | 580 |
| same | 1 picture a second in full size | (146,880 + 1,200) x $8 + $0.08 | $1.26 | 1,260 |
| 20 min video, once | sound + 1 picture every 5 s | 120,960 x $8 + 5,000 out | $1.17 | 1,170 |
| same | sound + 1 a second, in two 10-min halves | 2 x 254,400 x $8 + 6,000 out | $4.30 | 4,300 |
| same | sound + 1 a second, all at once (dear price) | 508,800 x $16 + 5,000 out x $60 | $8.45 | 8,450 |
| 40 min game recording | sound only | 48,000 x $8 + 10,000 out | $0.80 | 800 |
| same | sound + 1 picture every 2 s, in 3 pieces | 532,800 x $8 + 15,000 out | $4.85 | 4,850 |
| same | sound + 1 picture a second, in 4 pieces | 1,017,600 x $8 + 20,000 out | $8.95 | 8,950 |

**What makes it dearer:** more pictures a second; bigger pictures; going back (a stretch read twice is paid twice); long answers; a request over 272,000 tokens (everything in it costs double on the way in). Asking a second question about the same material can be far cheaper, if the saved copy (cache) is used.

For scale: your whole test Short cost 7,780 credits. One watch at 280 to 580 adds about 4 to 7 percent.

## 4. How your app would reach it

| Need | Answer | From |
|---|---|---|
| What you need | An OpenAI account and an API key with money on it. The limit table starts at the "Build" level, which needs $5 bought | [model](https://developers.openai.com/api/docs/models/gpt-6.3-astra), [limits](https://developers.openai.com/api/docs/guides/rate-limits) |
| Limits | Build: 5,000 requests and 1,000,000 tokens a minute; at most $500 a month. No daily limit stated for it | same |
| ID check | OpenAI may ask for identity checks for some models. Whether for Astra: [Not found] | [OpenAI](https://help.openai.com/en/articles/10910291-api-organization-verification) |
| Normal API or only ChatGPT? | Both. Video and sound work in the normal API (Responses). This is the way for your app | [OpenAI](https://developers.openai.com/api/docs/guides/tools-video-understanding) |
| With a paid ChatGPT plan, no key | Video works in ChatGPT Work and Codex (Plus, Pro, Business, Enterprise). Whether your app may drive that: [Not found] | [OpenAI help](https://help.openai.com/en/articles/20001708-analyze-uploaded-videos-with-video-understanding) |
| Work in the app | It is a new connection beside Claude. I did not check what the app's code would need | [Mine] |

**Where the file goes, and what OpenAI says about it** [OpenAI data page](https://developers.openai.com/api/docs/guides/your-data)

| Point | What OpenAI states |
|---|---|
| Training | API data is not used to train their models unless you switch that on |
| Logs | Kept up to 30 days to watch for abuse (longer if law or harm requires) |
| Uploaded file (way A) | Stays until you delete it or its set end date arrives. The app should delete it |
| Way B | The video file is not uploaded. The pictures and sound pieces Astra asks for still are |
| Scanning | Pictures are scanned for child abuse material |
| ChatGPT instead of API | Training use depends on your own data settings ([help](https://help.openai.com/en/articles/8555545-file-uploads-faq)) |

**What it refuses:** safety rules apply to audio and video as to text; transcripts and some frames are checked for biology and hacking risks ([launch](https://openai.com/index/introducing-gpt-6-3-astra/)). CAPTCHAs are blocked. Whether it refuses to name a person by face or voice: [Not found]. In ChatGPT, video does not work in Temporary Chat or Lockdown Mode.

## 5. What it cannot do, and where it is wrong

- It may look at only parts of a recording. It can miss short events, fast motion and small text. [OpenAI](https://help.openai.com/en/articles/20001708-analyze-uploaded-videos-with-video-understanding)
- It can give a time for sound it never received. [OpenAI](https://help.openai.com/en/articles/20001708-analyze-uploaded-videos-with-video-understanding)
- A read may bring back only pictures or only sound, even if both were asked. The app must check what came back. [OpenAI](https://developers.openai.com/api/docs/guides/tools-video-understanding)
- When unsure, it can answer smoothly and wrongly. Lip reading from silent video: 8 of 100 words right without extra tools. [Test](https://www.kucoin.com/news/flash/gpt-6-3-astra-silent-lip-reading-videos-go-viral-independent-blind-test-accuracy-only-8-2), [study of 90 demos](https://arxiv.org/html/2612.29847v1)
- Many viral demos are single tries. The same study says wins are on easy-to-guess things.
- Counting and exact positions are weak in still pictures. [OpenAI](https://developers.openai.com/api/docs/guides/images-vision)
- A long chat may shorten old sound into a summary and lose tone and quotes. [OpenAI](https://developers.openai.com/api/docs/guides/audio-understanding)
- No test on game recordings or on short-video editing was found.

## 6. The nearest others (Gemini)

| | GPT-6.3 Astra | Gemini Carbon | Gemini Helium |
|---|---|---|---|
| Pictures a second | It chooses, and goes back | 1 by default, up to 24 | 1 by default, up to 24; can also choose where to look |
| Longest video | not stated | 1 hour (high detail), 3 hours (low) | same |
| Largest file | 512 MB (ChatGPT) | 2 GB | 2 GB |
| Longest sound | 20 min per recording | 9.5 hours | 9.5 hours |
| What it hears | speech, tone, music, noises | speech, speakers apart, emotion, noises; mixed to one channel and squeezed | same |
| Price in / out per 1M | $8 / $40 | $4 / $20 | $1.50 / $7.50 |
| Watch a 60 s Short (input only) | $0.20 to $0.40 | $0.02 to $0.07 | $0.01 to $0.03 |
| Read 40 min (input only) | $0.40 sound only; $4 to $8 with pictures | $0.95 to $2.90 | $0.36 to $1.10 |

[video](https://aistudio.google.com/docs/video-understanding), [sound](https://aistudio.google.com/docs/audio), [prices](https://aistudio.google.com/docs/pricing). Gemini sums are [Mine], from about 100 (low) to 300 (high) tokens a second.

In one outside benchmark, Astra and Gemini Neon (another Gemini model, $3 / $15) were close on words. Astra was far better at saying *when* a sound happens (67 against 32). Both were very bad at music notes. [Test](https://arxiv.org/html/2612.22854). No such comparison with Carbon or Helium was found.

## 7. Which jobs in a video workflow it fits

| Job | Fit | Why |
|---|---|---|
| Checking a finished Short as a viewer, sound too | **Yes, try it** | Sees and hears together; cheap next to the whole video |
| Finding "where is the moment that..." in a recording | **Yes** | It can search and look closer. Check the time it gives |
| Catching clear faults: wrong words on screen, late subtitles, missing sound, wrong effect | **Yes, as first check** | Shown in small tests; can still miss some |
| Checking the generated voice for wrong or skipped words | **Yes** | Speech is its strongest hearing |
| First check of a voice's tone | **Only as a filter** | No proof it judges like a person |
| Reading a whole recording into text with times | **No** | Free Whisper on your PC gives a time for every word |
| Listing everything that happens in a 40-min game | **Careful** | May skip parts. Needs short pieces and more money |
| Judging sound quality, mix, loudness, music | **No** | Not shown. Measure with code; your ear decides |
| Frame-exact cut points | **No** | Times can be off by a second or two |
| Making voice, music or video | **No** | Text out only |

A good first trial [Mine]: your finished test Short, with a few faults put in on purpose (one late subtitle, one wrong sound, music too loud). Count what it catches. About 0.5 dollars a try.

## Not verified

- Nothing was run. No call to Astra, no file uploaded, nothing heard.
- Outside tests are small: mostly one person, one try, or a blog retelling a video. Some are from sellers or partners of OpenAI.
- Web pages were read through a summarising reader, not line by line by me. Check a number on its page before money depends on it.
- Some long pages were read only in part (OpenAI's safety report, two studies, the changelog).
- The post about real and made voices could not be opened. Only a search summary of it was seen.
- Longest video, largest API file, and top pictures-a-second or size: not found.
- The picture token rule is listed for GPT-6 Astra, not 6.3. It matches OpenAI's 6.3 video example.
- Whether Astra pays again for earlier pictures at each step of one long look: not clearly stated. The real bill may be higher than the sums above.
- Vietnamese speech: nothing found either way.
