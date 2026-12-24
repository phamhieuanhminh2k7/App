# How near is OpenMontage to the owner's app? (with OpenMotion and video-use)

**Answer.** Near in what it promises, further in how it is built. OpenMontage takes a reference video, runs fixed
production lines with approval stops, shows a stage board and costs, and since about November 2026 has a free
Windows/Mac desktop app for people who cannot code ("OpenMontage Studio", closed source, not the free project).
What it does not show: a workflow BUILT from your videos, several references, your own videos as a different kind
of reference, a separate agent per step that you open and talk to, or a workflow that learns. Two of the owner's
"new" things are partly there already: reference in, and a note that redoes one shot.
The free project alone is a kit for people who run Claude Code or Codex. Its first run often breaks.

**How sure.** Features and prices: read on the makers' own pages and files, so this is what they SAY. Nothing was
installed or run. Problems: several users' own reports agree. Who the users are: weak (issues are mostly written by
people who read code). Read 24 December 2026.

**Read.** OpenMontage: README, agent guide, reference-video skill, one pipeline file, skill-maker skill, board
README; openmontage.video (home, facts, FAQ, terms, credits, releases, setup and reference guides); all 215 issues
fetched with text (opening of each read, about 25 at length); titles of 60 discussions, 4 read; 2 Hacker News
posts; 2 reviews. OpenMotion: README, 4 skills, install file, 95 issues (titles; openings of the recent ones).
video-use: README, skill file, 47 issues. All `page` unless marked.

## 1. Point by point: owner's app (CLAUDE.md) and OpenMontage

| Point | Owner's app today | OpenMontage (free project = F, Studio = S) |
|---|---|---|
| Reference video in | Aimed at. CLAUDE.md names no built screen for it; breakdowns are on paper | **Yes, both.** Link (YouTube, Reel, TikTok) or file. F reads transcript, pacing, scenes, frames; offers 2-3 versions with costs, then a sample. Must not copy exactly |
| Own videos vs admired | Owner decided two types (24 Dec) | **Not found.** Only split: "make something like this" (reference) vs "edit this footage" |
| Several references | Wanted | **Not found.** Skill speaks of one video throughout |
| Workflow built or picked | Built per project (by a builder skill; in-app builder on paper) | **Picked.** 11 fixed lines in the README table; the guide says every video must go through one. A new line = write files. F has a skill that lets the agent write a missing skill during a run |
| Open, change, talk to each agent | Yes: builder page, chat with one agent | **No separate agents.** One coding agent reads a text file per stage. F's files can be edited by hand. S has one assistant, "Monty"; editing its lines is not mentioned |
| Note changes only one thing | Yes, built and proven once | **S: yes** ("revise shot/scene", keeps the rest; a new usable result costs credits). F: revision sends the stage back with feedback; keeping the rest untouched not promised (not found) |
| Approval stops | Gates per resource | **F: yes**, usually proposal, script, scene plan, assets, publish. **S: looser**: "Standard" asks before the first PAID step; "Autopilot" runs within budget; storyboard review on request |
| Cost before and after | Expected credits, warning, ceiling (not proven with real models) | Both show estimate before; F board shows spend and decisions after. F's hard limit was **not wired in** (issue #723, open; re-tested by wavect.io 5 Dec). S says it pauses at the budget (seller, untested) |
| Learning | Learner built, not proven | **Not found** as learning from your videos or notes. S remembers payment choice |
| Page for non-programmers | Yes, the aim | F: no (terminal/editor; a local board to watch only). **S: yes**, "no Python or command line" |
| Windows | Windows | S: Windows x64 and Apple Silicon Mac. F: documented, but see breakage below |
| Needs before first video | Today the owner's own Claude subscription; accounts not built | F: Python 3.10+, FFmpeg, Node 22+, a coding agent; keys optional. S: OpenMontage account, email check, birth date, past a Windows "protected your PC" warning; then Claude Pro/Max, or Codex (free ChatGPT account works), or a key |
| Time to first video | One real video: about 35 min of work, plus voice-limit wait | **No official figure** for either. User reports: 6+ hours and no video (Windows+WSL2, #396, July) |
| Licence | Not set | F: AGPL-3.0 (changes offered as a service must be published). S: proprietary, "built separately" from F |

S price (seller): free with your own AI and media accounts; credits $10 per about 1,000; plans $20 / $50 / $200 a
month. Their 1,000 credits cost $10; the owner's 1,000 credits are 1 dollar. S is for age 18+ and **not offered in
EU/EEA, UK, Turkey, mainland China, Hong Kong, Russia** and sanctioned places. S releases: 0.1.1 on 2 Nov to 0.3.10
on 17 Dec. Sample costs on their page run from 0 credits (animation made in code) to 863.
Home page claims over 100,000 creators (seller, origin not found). Project page: 90.7k stars, 12.4k forks.

## 2. What users praise
Little first-hand praise found. Much of the web writing repeats the README.
- The idea: a coding agent with a real production process; real-footage path from free archives (reviews, `search text`).
- One user finished an explainer after four hand fixes; liked the split into script, scene plan, asset list; called
  the picture quality modest (discussion #282).
- One user made a 60-second explainer on a Claude Max plan from a simple prompt (#15).
- One user: another agent tool picked up a task Claude Code had left half done (#16).

## 3. What they ask for
| Ask | Where |
|---|---|
| Easier setup: Windows, Docker, Arch Linux, a tutorial, "how do I install this?" | #756, #384, #841(disc.), #1060, #150, disc. #993, #144 |
| More providers and local models (the biggest group of requests) | ComfyUI, Kokoro, Chinese voices, Higgsfield, Magnific, Google AI Pro login #917 |
| Videos that do not all look alike | #202 |
| Code should force the rules, not the agent's good will | disc. #178 |
| Export to an editor to finish by hand (JianYing) | #621 |
| Studio on iPad, to watch and approve away from the PC | #1047 |
| Plug-in / MCP so it can be switched on and off | #28, #51, #164, #636 |
| Longer teaching videos | #369 |

## 4. What breaks
- **Says success, delivers nothing or less:** empty index reported as success (#357), search failure shown as "no
  results" (#511), silent video (#937, #575), black video (#358), one image delivered but several billed (#388, #308),
  silent swap to plain text cards (#210, #359).
- **Rules that were only words:** stages advanced without approval (#414, reported fixed Aug); one line's guide still
  skips stops, checks after export and passes the budget (#1078, open, 18 Dec); budget tracker never started (#723).
- **First run:** missing requirements (#18, #19), API keys falsely shown as present (#431), local free render broken
  (#237), Windows paths, encoding and PowerShell (#172, #621, #756, #1021).
- **Quality:** two users tried it excited and were disappointed; one gave up (comments on #150). The one HN comment
  of substance (June) called the samples low quality ([HN](https://news.ycombinator.com/item?id=48616398)).
- **Studio already:** generation and project creation failing on Windows with a OneDrive folder (#1064, Dec).
- **Fakes:** at least three reports of look-alike repos or installers carrying malware (#175, #200, #626).

## 5. Who the users are
Stage words are the brief's. Jobs and countries are mostly **not stated**.

| Group seen | Code? | Stage | Sign |
|---|---|---|---|
| Fix-and-report people (most of the 215; a few write a dozen each) | yes | 4-5 | long technical reports, many look agent-written (my guess) |
| Channel owner for software-interview shorts, with own publishing scripts | yes | 5 | #945-956 |
| "I vibe code a bit of Python" | a little | 4 | #16 |
| People who type a video wish into the bug tracker: about 25 of 215 | seem not | 0-1, wanting 3; **do not fit well** | a maths homework video (#977), mother-and-baby health shorts with Swahili subtitles (#113), a dog story (#97) |
| Beginners who ask what "open the project" means | no | 1 to 4 | #144, disc. #993 |

Languages seen: English, Chinese, Russian, Spanish, Arabic, French, Persian, Hindi. A language is not a country.

## 6. OpenMotion (nexu-io), shortly
- **What:** recreate a reference video with your brand, as editable HTML motion, MP4 out. Apache-2.0. 20.8k stars.
- **The stars are partly borrowed:** the repo was renamed from HTML Anything (a page maker); about 60 of its 95
  issues are about that old product. Its own user voice is small.
- **Reference:** yes; also "video to reusable template" (nearest thing found to building a workflow from a video,
  but it is one template from one video). Own vs admired: judged by the agent from context, not chosen by the user.
  Several references: not found.
- **Stops:** the opposite of the owner's gates: asks at most once, no storyboard or middle approval.
- **Needs:** now mainly a cloud login from your agent (local path marked "legacy"), or a desktop app. The README
  also says free local use with your own keys: the two messages pull apart.
- **Breaks:** login from agent apps and dead server addresses (#1448, #1438, #1185, #1028, #1162, mostly Chinese
  agent apps), Windows installer (#840, #841, #164), first run in Chinese (#571). One Windows 11 report: all worked (#685).
- **Users:** coders and users of Chinese agent apps (WorkBuddy, DeepSeek Harness, Doubao). Stage 4.

## 7. video-use (Browser Use company), shortly
- **What:** footage in a folder, chat in Claude Code, final file out: cuts fillers, colour, captions, animations,
  checks its own cuts. MIT. 32.7k stars. Hosted version has a waitlist.
- **Reference video:** no. **Workflow:** none, one skill. **Stops:** one: it must get a yes to the plan before
  cutting. **Memory:** a project notes file. **Cost view:** not found.
- **Needs:** Claude Code or other agent, FFmpeg, Python, a paid-service key (ElevenLabs) for transcripts. No page.
- **Asked / broken:** Windows with non-English paths (#193, #125), clicks at cuts (#162), memory across sessions
  (#184), ask before uploading audio (#240), subtitles on Mac (#118).
- **Users:** about 20 of 47 issues are video wishes in many languages (team-building video #8, school game video #38):
  again people who seem not to code. One user alleged bought-looking stars (#74); not checked, not proven.
- No first-hand review with results found (`search text`).

## Where sources disagree
- Budget: README says spend caps, "no surprise bills"; issue #723 and wavect.io's test say the free project never
  starts the limiter. Not tested: whether an agent following the text files calls it anyway.
- "No installer exists": true of GitHub (no releases; fake ones circulate). Studio does have installers on its own site.
- Studio: some web write-ups say Windows-only private alpha with a waitlist; the maker's pages now list Windows and Mac
  with a public download and region limits.

## What could not be reached
YouTube, TikTok, Reddit, X, Discord (walls), so their biggest audience talk is unread. GitHub's data service was
rate-limited (web pages used instead). Most discussion texts not read. One blog refused (403), one gave 404. Studio
itself not installed: its notes, stops, storyboard and costs are the maker's words. No Studio user reviews found.

## What this leaves open for an app (findings, not advice)
1. In none of the three: a user-visible workflow MADE from the user's own videos, or a consistency read across several.
2. In none: a choice "this is mine" vs "I admire this".
3. In none: several named agents, each opened and talked to, with a note going to the one that made the thing.
4. In none: learning from past videos or notes (only project notes in video-use).
5. In OpenMontage these exist, so they are not new by themselves: reference in, stage board, approval stops, cost
   before and after, one-shot revision (Studio), a non-coder desktop app, free with your own Claude account.
6. Users of the free project report that rules written only as agent text get skipped: stops and money limits.
7. Studio is closed to the EU, EEA, UK, Turkey, China and Hong Kong, and to under-18s.
8. No maker states a time to first video.
9. Both reference tools (OpenMontage skill, Studio) deliver a changed version or borrowed style; OpenMotion rebuilds
   closely. Neither turns it into a repeatable line that each new video runs through, as far as read.

## Nobody asked, but
- The nearest rival is no longer only a developer kit: Studio had about 30 releases in seven weeks.
- Studio runs on the user's own Claude or ChatGPT sign-in and sells only media credits.
- In two of the three projects, people who seem not to code arrive at GitHub and type their video wish as a bug report.
- The same trackers carry malware copies of the project; a popular free video tool attracts fakes.

Links: [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) (issues at `/issues/<number>`, discussions at
`/discussions/<number>`) · [Studio](https://openmontage.video/) · [facts](https://openmontage.video/facts/) ·
[FAQ](https://openmontage.video/faq/) · [terms](https://openmontage.video/terms) ·
[credits](https://openmontage.video/credits/) · [releases](https://openmontage.video/releases/) ·
[wavect.io test](https://wavect.io/blog/openmontage-ai-video-production-review/) ·
[OpenMotion](https://github.com/nexu-io/openmotion) · [video-use](https://github.com/browser-use/video-use)
