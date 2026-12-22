# The talking video: a person speaking to the camera

Domain study, 2026-12-22. Signs of how sure I am: **[several]** seen in several sources, **[one]** in one source, **[mine]** my own
conclusion, **[measured]** measured on this PC. I read pages about the examples and tools; I did not watch the videos or try the tools.
Nothing was downloaded.

**In five lines**
- The words are the footage here. Editors read a transcript, choose, order, listen, and only then think about pictures. The app can do this well.
- The first thing the owner approves is not a script but a **cut on paper**: which of the speaker's own sentences stay, in what order.
- One new thing decides everything: **a cut made of words**. Each word has a number and a time in the recording, and a film is a list of those numbers. An agent then *cannot* make the speaker say a word he did not say.
- It can still make him *mean* something else. So code finds every joint, a second agent judges it, and the owner sees all of them on one page.
- An hour of footage costs this laptop about 15 to 30 minutes of speech-to-text. That is bearable. The real limits are hearing (no agent hears tone) and disk space.

---

## 1. The kind of video

Somebody talks: a founder, a customer, a teacher, two people in an interview, a speaker on a stage. The user brings long footage, one or
several cameras, sometimes a separate microphone, sometimes slides. He wants one finished video and often five to ten short clips.

| Example | Kind | What to learn from it |
|---|---|---|
| [Ken Robinson, "Do schools kill creativity?"](https://www.youtube.com/watch?v=iG9CE55wbtY) (TED) | a talk | TED edits [lightly](https://www.ted.com/about/our-organization/ted-talks): the warm-up chatter and too many "um"s go, the meaning is not touched |
| [Patrick Winston, "How to Speak"](https://www.youtube.com/watch?v=Unzc731iCUY) (MIT) | a lecture | one teacher and his board; the content carries it |
| ["So Yeah, We Tried Slack..."](https://www.youtube.com/watch?v=B6zVzWU95Sw) (made by Sandwich) | a customer's story as a video | the customer's doubt comes first. It is a polished production, not a plain testimonial from raw footage |
| [The Diary of a CEO](https://www.youtube.com/@TheDiaryOfACEO) | interview with several cameras | each episode opens with a trailer cut from the talk: [about 90 seconds, a whole small story, changing angles and reactions, tested in versions](https://www.journalism.co.uk/doacs-anthony-smith-on-creating-podcast-trailers/) |
| [OpenSesame's launch](https://x.com/jai_mansukhanii/status/1948398075791253853) | a founder's announcement | sincere words straight to the camera, [script written first](https://speedrun.substack.com/p/how-to-make-a-viral-launch-video) |

**What separates the good ones**
1. **They start where it takes off.** TED tells its organisers to [cut the greeting and open on the most compelling line: 5 to 10 seconds to hold a viewer](https://www.ted.com/participate/organize-a-local-tedx-event/tedx-organizer-guide/video-photography/video/video-editing) [one, and it fits all the others].
2. **One spine.** A long recording holds a [much shorter story](https://www.descript.com/blog/article/how-to-edit-an-interview-video-making-a-captivating-narrative); the rest goes, even when it is good [several].
3. **It still sounds like a person.** NPR's trainers [leave some stammers in](https://www.npr.org/sections/npr-training/2025/05/29/g-s1-65686/how-to-decide-what-to-cut-or-not-in-an-interview) on purpose [read as a search extract].
4. **The sound is clear.** Bad picture is forgiven sooner than bad sound [mine; often said].
5. **The right length for its use.** Lessons: under 6 minutes; people often leave before half of a video longer than 9 ([study of 6.9 million viewings](https://up.csail.mit.edu/other-pubs/las2014-pguo-engagement.pdf)). Testimonials: [around 2 minutes](https://www.heavybit.com/library/article/how-to-film-your-first-customer-testimonial) [several, all advice].
6. **The person is happy to be in it.** NPR: nobody should be surprised by what they hear themselves saying.

---

## 2. How makers make it today

| # | Step | Who, with what | Notes |
|---|---|---|---|
| 1 | Name and sort the files; line up cameras and microphone | assistant; Premiere, Resolve | By a clap, timecode or the shape of the sound. Two devices also **drift apart**: one camera was measured at [33 parts in a million, out of sync after about 8 minutes](https://hackaday.io/project/176196/log/196203); that is 0.12 s in an hour, so one sync point at the start is not enough [several] |
| 2 | Transcript | service, a person, or the editing program | Names and jargon come out wrong [several] |
| 3 | **Read it all and mark every good line**, generously | the editor | [Boruff](https://toddboruff.substack.com/p/my-interview-editing-process), [an accepted answer in Adobe's forum](https://community.adobe.com/questions-729/how-do-you-turn-a-45-minute-multicam-interview-into-a-3-minute-video-without-missing-the-best-parts-1656532) |
| 4 | **Paper edit**: put the lines in order, like cards on a table | the editor, sometimes with the client | Shows what is missing and how long it will be. **The story is decided here** |
| 5 | String the lines together and **watch them** | editing program | A line that reads well may be mumbled, and a flat line may be strong on camera: "transcript for structure, ears for delivery" [several] |
| 6 | **Radio edit**: cut until it works with eyes closed | the editor | Stumbles and pauses go here. **The rhythm is decided here** |
| 7 | Choose cameras | by hand, or by a program that follows who speaks | Story and camera are not chosen at the same time (same forum answer) |
| 8 | Lay pictures over (b-roll) | editor | One editor would [rather keep a jump cut than cover it with a random picture](https://www.nyfa.edu/student-resources/how-to-edit-an-interview-for-a-documentary/) [one] |
| 9 | Names, titles, captions | | TED's rule for its own talks: no text over the talk, slides shown full frame |
| 10 | Sound, colour, music | last, when the picture is fixed [several] | Order for sound: noise, then tone, then level |
| 11 | Approval | the client, most often at rough cut and fine cut; [2 to 4 rounds](https://beverlyboy.com/film-technology/the-revision-cycle-how-feedback-refines-film-and-video/) | One producer gets the [sound bites approved first](https://creativecow.net/?p=791549), before any rough cut [one] |
| 12 | Clips | editor or a clip finder | |

**Time.** No good survey exists. TED: [a full day for an 18-minute talk](https://www.ted.com/about/our-organization/ted-talks). A one-hour podcast
with several cameras: from 2 hours to 8, by different sellers and hosts [weak].

### The tools made for this
| Tool | Does well | Gets wrong, and what people complain about |
|---|---|---|
| **Descript** (edit the text, the video follows; an agent called Underlord) | Deleting words is the most natural way to edit speech; a removed word can stay visible, struck through | [Chopped cuts after removing "um"; pauses after a full stop shortened like all others, so speech sounds rushed; laughter removed as silence](https://feedback.descript.com/feature-requests/p/filler-words-dont-ignoreremove-unless-they-can-be-cleanly-removed). It answered with ["avoid harsh cuts"](https://help.descript.com/script-editing/filler-words.md): a word that cannot come out cleanly stays. A reviewer: the agent [removes repeats that were meant](https://chasejarvis.com/blog/descript-underlord-ai/). Its strong noise cleaner can [leave silence where speech was in very loud recordings](https://help.descript.com/hc/en-us/articles/12951174804621) |
| **Premiere**, text-based editing | Inside a full editor; pauses and "um"s as things you can search | [Adobe admits](https://community.adobe.com/bug-reports-728/known-issue-inaccuracies-in-pause-and-filler-filtering-and-language-detection-in-premiere-26-2-26-5-27-0-1629693) that pauses and fillers are found less well since version 26.2; users lost words when cutting pauses |
| **Resolve 20** | [SmartSwitch](https://www.blackmagicdesign.com/media/partial/release/20250404-02) picks the camera of who speaks; IntelliScript builds a cut from a *script* | IntelliScript does not help when no script exists |
| **AutoPod** | Fast camera switching, $29 a month | [Needs one microphone track per person; cannot tell a meant pause from dead air; reactions still need a person](https://diyai.io/ai-tools/video-generation/reviews/autopod-review/) |
| **Opus Clip** and other clip finders | Ideas in minutes | [Cuts before the punchline, drops the sentence that gives sense; the "virality score" does not predict](https://www.eesel.ai/blog/opusclip-reviews); captions with errors [several] |

**What the complaints have in common [mine]:** the tools judge *sound* (silence, loudness) or *text*, never both, and none says what it
did to the meaning. That is the opening for this app: slower, but it knows why each cut is there and can show it.
