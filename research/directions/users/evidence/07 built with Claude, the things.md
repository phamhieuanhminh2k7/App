# What have people built to make or edit video with Claude, Codex, ChatGPT and the like?

**Answer (24 December 2026).**
- A great deal, and fast. Most of what I read is less than a year old. The biggest free projects have 10,000 to 113,000 GitHub stars.
- Five sorts: (1) code that draws the video, (2) kits that cut your own footage, (3) whole "studios" that run steps from idea to file, (4) new editors an agent can drive, (5) bridges into old editors (Premiere, Resolve, CapCut, After Effects). Paid companies now plug into Claude too.
- **"Give it a reference video" already exists**, free and paid: more than a dozen places.
- **"Learn my style from several videos and keep it" also exists**, mostly as small skills with few stars.
- **The nearest big thing to our app is OpenMontage** (90,690 stars): reference video in, fixed step lines, a board that shows the stages, approval stops, cost per item. Read it before calling any of these new.
- What I did not find: a tool that turns your references into steps you can open and change one agent at a time, where a note goes back to the agent that made the thing. "Not found" is not "does not exist".
- What people keep reporting: export and preview breaking, install and sign-in trouble, wanting another AI model, and tools that say "done" when nothing happened.

**How sure:** what exists and its numbers were read on GitHub's and the makers' pages. What each does is the maker's own words: nothing was installed or tried. Stars are NOT users (see the end).

Words used: **skill / plugin** = a pack of instructions you add to Claude or Codex. **MCP** = a plug that lets the AI press buttons inside a program. **Star** = a GitHub bookmark. **Alive** = changed in the last 30 days. **Quiet** = 1 to 3 months. **npm** = the shop where the agent fetches such tools; its downloads include automatic ones.

Stars and dates: GitHub, read 24-12-2026 (`page`). "Ref" = takes a reference video. "Style" = keeps a learned style for later videos. "no" = not seen on its front page, which is not proof. "-" = not checked.

## 1. Code draws the video (motion graphics, explainers, product promos)
| What | Who | Does | Stars | Last change | Ref | Style | Use numbers |
|---|---|---|---|---|---|---|---|
| [HyperFrames](https://github.com/heygen-com/hyperframes) | HeyGen (company) | web pages turned into video; also edits own footage | 112,947 | 24-12 alive | yes, "remake any video" (paid) | 5 ready styles (paid), not yours | 6.9 M npm downloads in a month; 2,119 [Claude plugin installs](https://claude.com/plugins/hyperframes); [skills.sh](https://skills.sh/heygen-com/hyperframes) 20.7 M skill installs |
| [Remotion skills](https://github.com/remotion-dev/skills) | Remotion (company) | teaches the agent the Remotion code library | 10,143 | 21-12 alive | no | no | `remotion` 17.9 M npm a month (all uses, not only AI); [skills.sh](https://skills.sh/remotion-dev/skills) 1.2 M for the main skill |
| [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | one developer | 124 shot recipes for product promos | 28,675 | 23-12 alive | no | no | - |
| [claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) | one developer | animated story shorts | 7,601 | 01-11, one upload, then nothing | no | no | - |
| [explainer-video](https://github.com/doorlessai/explainer-video) | doorlessai | copies the looks of 100+ known channels in code | 5,856 | 24-12 alive | you can ask for a style to be added | ready list | - |
| [anything2explainer](https://github.com/Vincentwei1021/anything2explainer), [video-talkcraft](https://github.com/Vincentwei1021/video-talkcraft) | same developer as shotcraft | topic or voice in, explainer out | 4,253 and 2,953 | 23-12 alive | - | - | - |
| [motion-skills](https://github.com/iart-ai/motion-skills) | iart-ai | 56 animation skills | 3,601 | 09-12 alive | no | no | `motion-skills` 3,490 npm a month |
| [agent-video-toolkit](https://github.com/digitalsamba/agent-video-toolkit) | Digital Samba (company) | script, voice, music, render on cheap models | 3,141 | 23-12 alive | no | no | - |
| [claude-remotion-skill](https://github.com/haidrrrry/claude-remotion-skill) | one developer | motion graphics with Remotion | 1,962 | 08-12 alive | no | no | - |
| [Claude Motion](https://claude.com/changelog/claude-motion-is-now-generally-available) | Anthropic itself | your text, charts, pictures into code animation, MP4 | not on GitHub | out of beta 17-12; Team and Enterprise only | not mentioned | not mentioned | not found |

Manim (maths animation) has skills too, all small; one is [Yusuke710/manim-skill](https://github.com/Yusuke710/manim-skill), 252 stars, quiet.

## 2. Cuts your own footage (talking head, shorts, clips)
| What | Who | Does | Stars | Last change | Ref | Style | Use numbers |
|---|---|---|---|---|---|---|---|
| [video-use](https://github.com/browser-use/video-use) | Browser Use (company) | footage in a folder, chat, final file out: fillers, colour, captions, self-check | 32,703 | 08-10 quiet | no | remembers project notes | skills.sh 10,300 installs |
| [ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | one developer | 41 cutting tools for agents | 18,619 | 23-12 alive | no | no | 77,639 npm a month |
| [Herk Edit Kit](https://github.com/nateherkai/herk-edit-kit) | a YouTuber | 15 skills with his own house style | 3,773 | 14-10 quiet | has tools to study one | mainly his | - |
| [ghost-editor](https://github.com/kurbaitaev/ghost-editor) | one developer | phone talking take to reel, 21 styles, Mac | 1,520 | 21-12 alive | no | ready styles | - |
| [claude-shorts](https://github.com/AgriciDaniel/claude-shorts) | one developer | long video to shorts | 955 | 23-12 alive | - | - | - |
| [buttercut](https://github.com/barefootford/buttercut) | one developer | rough cut handed to a real editor; a paid Pro exists or is planned | 639 | 05-12 alive | no | no | - |
| [video-edit-skill](https://github.com/tenfoldmarc/video-edit-skill) | one developer | talking clip to Instagram reel | 228 | 15-10 quiet | - | - | - |

GitHub finds 116 projects for "talking head video edit claude skill" alone. Most have under 30 stars. Many are in Chinese, Farsi, Arabic or other languages.

## 3. Whole studios: idea or reference in, video out, in steps
| What | Who | Does | Stars | Last change | Ref | Style | Use numbers |
|---|---|---|---|---|---|---|---|
| [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | open project | step lines per video kind, stage board, approval gate, cost estimates | 90,690 | 18-12 alive | **yes**, paste a link | style files | not found |
| [OpenMotion](https://github.com/nexu-io/openmotion) | nexu-io (company) | recreates a video with your brand | 20,766 | 24-12 alive | **yes** | brand kit | - |
| [openfilm](https://github.com/openfilm/openfilm) | company | agent makes films; editors to change anything | 11,173 | 23-12 alive | not seen | no | 50,856 npm a month |
| [popost](https://github.com/PopostAI/popost) | company | remakes viral videos from a link | 10,055 in 5 weeks | 23-12 alive | **yes** | no | - |
| [contentskills](https://github.com/blotato/contentskills) | Blotato (sells posting) | makes, edits, posts | 1,041 | 22-12 alive | **yes** | colours, fonts, captions | - |

## 4. New editors an agent can drive (you see a timeline)
| What | Who | Stars | Last change | Note | Ref / Style | Price, use |
|---|---|---|---|---|---|---|
| [Concat](https://github.com/jub0t/Concat) | one developer | 29,444 | 24-12 alive | free CapCut-like, MCP added | no / no | free |
| [Palmier Pro](https://github.com/palmier-io/palmier-pro) | 2-person startup (search text) | 14,885 | 22-12 alive | Mac only | not on pricing page | [free editor; $29; $69 a seat](https://www.palmier.io/pricing) |
| [OpenChatCut](https://github.com/0xsline/OpenChatCut) | one developer | 3,754 | 21-12 alive | runs on your PC | no / no | free |
| [Diffusion Studio](https://github.com/diffusionstudio/editor) | company | 3,701 | 21-12 alive | "built for agents" | an example asks to copy a YouTube style / no | - |
| [pireel](https://github.com/pireel/pireel) | project | 1,609 | 18-12 alive | exports to Premiere, Resolve | no / no | - |
| [ChatCut](https://chatcut.io/pricing) | company | 1,219 (its plugin) | 23-12 alive | plugs into Claude, Codex and more | remakes (desktop) / - | free; $25 to $200 a month; `@chatcut/cli` 22,246 npm a month |
| [Kino](https://hn.algolia.com/api/v1/items/50368804) | YC startup | not on GitHub | shown 04-11 | team editor with MCP | - | free; $25 a seat |

Also smaller and alive: ai-video-editor 1,087, FableCut 867, cartcut 847, Orkas-VideoStudio 761.

## 5. Bridges into old editors
| Editor | Project | Stars | Last change | Use numbers |
|---|---|---|---|---|
| DaVinci Resolve | **Blackmagic's own MCP**, in Resolve Studio 21.1, €305 ([report](https://digitalproduction.com/2026/09/08/resolve-21-1-adds-mcp-and-finally-gets-presets/), 08-09) | - | official | - |
| DaVinci Resolve | [samuelgursky](https://github.com/samuelgursky/davinci-resolve-mcp) | 4,955 | 23-12 alive | `davinci-resolve-mcp` 75,194 npm a month |
| Premiere | [hetpatel-11](https://github.com/hetpatel-11/Adobe_Premiere_Pro_MCP) | 1,120 | 19-12 alive | not tied to a download count |
| Premiere | [leancoderkavy](https://github.com/leancoderkavy/premiere-pro-mcp) | 696 | 23-12 alive | 30,315 npm a month |
| After Effects | [DaxPerera](https://github.com/DaxPerera/after-effects-mcp); [kumoproductions](https://github.com/kumoproductions/mcp-aftereffects) | 1,078; 253 | 01-04 **stopped**; 16-12 alive | - |
| CapCut | [VectCutAPI](https://github.com/sun-guannan/VectCutAPI) (unofficial) | 2,445 | 18-12 alive | - |
| Final Cut | [SpliceKit](https://github.com/elliotttate/SpliceKit); [fcp-mcp-server](https://github.com/DareDev256/fcp-mcp-server) | 251; 194 | 25-11; 23-12 | - |
| Many Adobe apps | [Adobe's official connector](https://claude.com/marketplace/plugins/adobe-for-creativity) | - | from April 2026 (search text) | 2,945 installs; the page shows only resize and quick cut for video |

CapCut has no official Claude plug; it has one for ChatGPT and Codex only ([Keyframes](https://getkeyframes.com/blogs/guides/claude-video-connectors), a third-party site, 09-12).

## Reference video: who takes one
| Tool (stars) | What it does with it | Keeps it for next time | Price | How read |
|---|---|---|---|---|
| HyperFrames "reverse-any-video" | rebuilds it frame by frame and compares | a project, not your style | [Pro $25 a month](https://help.heygen.com/en/articles/19016846-hyperframes-plans-pricing-and-credits), cost per run | page |
| OpenMontage | a plan in the same spirit, then makes it | not seen | free + model costs | page |
| OpenMotion, popost | remake it with your brand | brand only, or no | free + your keys | page |
| [invideo editor](https://invideo.io/editor/style-and-motion-reference/) | copies pacing, transitions, text, sound onto your footage | not said | price not on that page | page |
| [OpusClip AI Producer](https://claude.com/marketplace/plugins/ai-producer-by-opusclip) | copies captions, graphics, transitions; talking head | not said | free; $15; $29 | page |
| [maverickmaltin/video-editor](https://github.com/maverickmaltin/video-editor) (2) | studies YOUR videos or ones you love, writes your editing skill | **yes** | free | page |
| [TakeOff-Team](https://github.com/TakeOff-Team/claude-shortform-video-editor) (14) | asks for 3 to 5 videos you love; remembers every note | **yes** | free skill, Mac | page |
| [mrpaidsocial](https://github.com/mrpaidsocial/mrpaidsocial-video-editor-agent) (242) | writes a style guide from one reel | a file | free skill | page |
| [claude-copy-style](https://github.com/jasonc00person/claude-copy-style) (272) | style card + 20 s sample from one minute of video | no; full version sold in a paid community | free taster | page |
| [EditorBrain](https://github.com/santmun/editorbrain-skills) (1), [the101video](https://github.com/devanasolver/the101video-skill) (7) | save a style from a reference | **yes** | free | page |
| [claude-eyes](https://github.com/moritzkremb/claude-eyes) (251) | measures a reference into a spec, compares your edit | a file | free | page |
| Clypmint, Vyra, Sparki, VIDIO, Selects | sell reference copying (Clypmint: 1 to 10 style copies a month) | not said | about $15 to $189 a month, or yearly | [OpusClip's page](https://www.opus.pro/blog/best-ai-tools-that-copy-a-videos-editing-style), 17-12, `seller` |

Limits sellers state themselves: the result is "like it", not the same (invideo); effects the tool cannot make are not copied (Vyra, per OpusClip).

## Paid companies now inside Claude
The [Claude plugin list](https://claude.com/plugins?q=video) showed 24 of 67 entries for "video": HeyGen, Adobe, OpusClip, Descript, Runway, Picsart, Riverside, Tella, VideoDB, Cloudinary, vidIQ, Jitter and others. The list shows no install counts.
[Descript's connector](https://www.descript.com/blog/article/claude-video-editing) (08-12): connecting is free, edits use credits; Claude works from the words, not the picture; it gives a link, not an MP4.

## Dead or quiet (examples)
Stopped more than 3 months: misbahsy/video-audio-mcp (last 05-2025), Atx-Guy/capcut-mcp-server (01-2026), wshuyi/remotion-video-skill (01-2026), DaxPerera After Effects (04-2026), poseljacob/agentic-video-editor (04-2026), barckley75 Resolve (05-2026). OSideMedia's Higgsfield skill says it is no longer kept up. Quiet: video-use, Herk kit, tenfoldmarc, claude-eyes.

## Problems people repeat (the ten biggest)
Read: titles and comment counts of the most-discussed issues, up to 100 per project (GitHub search, 24-12). Bodies of only a few. An "issue" is a problem or wish filed on the project. The counts below are a rough word search on titles; one issue can fall in two rows.

| Theme | Of 863 issues read |
|---|---|
| Export, render or preview breaks, freezes or is slow | 211 |
| Install, sign-in, Windows / Mac / Linux trouble | 138 |
| Another AI or model wanted, or one not connecting (Codex, DeepSeek, own key) | 113 |
| Captions, sound, voice | 88 |
| Says success, nothing happened | 24 (the two bridges, counted apart: 15 of 100 for Resolve, 10 of 61 for Premiere) |

| Project (issues ever filed) | What comes back |
|---|---|
| HyperFrames (865) | render stalls or comes out wrong; Windows console windows popping up; skill texts that contradict each other |
| OpenMontage (215) | first run breaks; more providers; success reported with empty results; [approval stops skipped and budgets exceeded](https://github.com/OpenMontageInc/OpenMontage/issues/1078) (open, 18-12); [videos all look alike](https://github.com/OpenMontageInc/OpenMontage/issues/202); a [fake copy with malware](https://github.com/OpenMontageInc/OpenMontage/issues/175) |
| video-use (47) | Windows and non-English file names; clicks at cuts; keep project memory between sessions. 40 of 47 still open, many of them spam |
| Concat (765) | crashes, export fails, graphics card problems, auto captions |
| video-shotcraft (96) | mostly people showing their results; one says cutting costs a lot |
| OpenMotion (95) | agent will not start or connect; Windows; broken output |
| ffmpeg-skill (270) | 81 of 100 read were written by its own team: self-checks, not users |
| Palmier (116) | wants Windows, Linux, older and Intel Macs; export and freeze bugs; own model or key |
| openfilm (216) | slow export, out of memory; CapCut export; more agents |
| Remotion skills (25) | few real ones: broken links, wrong examples, licence questions |

Other first-hand voices, Hacker News (`page`, summed up by a reading tool):
- [Palmier launch](https://hn.algolia.com/api/v1/items/49022911), July, 41 comments: monthly fee disliked (about 3), Mac only (about 2).
- [Comments on Claude + Remotion](https://hn.algolia.com/api/v1/search?query=remotion%20claude&tags=comment), about 21 in 2026: several shipped promos and demos; one reports $2-9 for 15-20 seconds, another about 30 minutes and $2-3 a minute; one used up a whole plan on one video; weak at humour and story.

## Where sources disagree
- **HyperFrames use.** 112,947 stars and 20.7 M skill installs, against 2,119 Claude plugin installs. They count different things. Its skills were reported to [update themselves silently](https://github.com/heygen-com/hyperframes/issues/2613), which may swell the install number (my guess).
- **Claude Motion inputs.** Most pages: your own material only. Two weak blogs speak of reference links. Anthropic's changelog names none.
- **Remake = copy?** HyperFrames says frame for frame; invideo says only a like style.

## What could not be reached
- YouTube, TikTok, Reddit, X, Discord: skipped (walls). Many users of these skills likely talk there.
- Real user numbers: not found. No counts for ChatGPT apps or most Claude plugins (the Remotion plugin page gave an error).
- Desktop app download counts: GitHub refused (hourly limit).
- Nothing was installed. Nobody's output was watched. Quality: not known.
- Their jobs, phone or PC, videos a week: not found.

## Nobody asked, but
- **Stars mislead.** popost got 10,055 in five weeks with 3 open issues; lumreels has 295 copies and 0 issues; claude-animated-shorts has 7,601 from a single upload. I cannot show any were bought. Do not size a market from stars.
- **A pattern: the tool is free, the reference step is sold.** HeyGen's kit is free; remaking a video and the style templates are paid.
- **Old editors are turning into plugs.** Resolve ships its own; Adobe, Descript and OpusClip are inside Claude. "An agent can edit" is ordinary now.
- **Some kits are bait** for paid communities or other services (claude-copy-style says it is a slice of a paid one).
- **Much of this is Chinese** (openfilm, popost, shotcraft and many skills), with CapCut's Chinese twin Jianying, DeepSeek and WorkBuddy.
- **Safety:** fake copies with malware and skills that update themselves were both reported. A list of 180 video projects with safety grades exists ([awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills), 4,202 stars; grades not checked).
- **For sorting users by how they use AI:** the free kits need a paid AI plan and some comfort with folders and installs. People without that are left to the paid plug-ins and web editors (my reading).
