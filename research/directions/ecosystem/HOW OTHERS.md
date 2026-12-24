# How did others become an ecosystem, and what killed some of them?

**The answer.** Four things come back.
1. **What is passed on is a finished thing with a few openings** (a template with places for your clips), or **a small block that others build on** (a node, a library). The first brings many users. Only the second makes new things grow out of old ones.
2. **The deepest reuse is where one thing can say "I need that other thing, in this version".** Minecraft's Fabric API, one free block, has been downloaded 307 million times because mods stand on it.
3. **The company or chosen makers filled the shelf first** wherever we could find out who did (Canva, the Minecraft Marketplace, the GPT store's front page, Claude's directory). Open doors for everybody came later.
4. **They died of three things:** makers were not paid as promised, the company changed its mind, or strangers' code did harm.

**How sure.** Each line is marked: **M** the maker's own page, **S** several agree, **1** one source, **G** a guess. Read on 24 December 2026, through a tool that summarises pages. Five of the weightiest claims were opened a second time by me: they are marked ✓. YouTube, TikTok, Reddit, X and Discord cannot be read from here.

*These are facts out in the world, except where G stands.*

## Side by side
| | What is passed on | Who makes it | What the maker gets | How a new one builds on an old one |
|---|---|---|---|---|
| **CapCut** templates | effects, timing, places for your clips | approved makers [M](https://www.capcut.com/partners/template-creator-us) | money by use, rates not published; may ask a price | others may take pieces out and mix them; no credit or pay to the first is required (terms of [22 Jan 2026](https://www.capcut.com/clause/creator-agreement), M) |
| **Canva** templates | a design you get as your own copy | Canva's hired designers first, then accepted makers (S) | a share of a monthly pot, by use; its size is secret [M](https://www.canva.com/help/canva-creators-program/), seen as a search excerpt. One maker reports about 39 dollars a month in 2025 [1](https://www.creatortoolkits.in/blog/canva-creator-program-earnings.html) | copy and change; no pay goes back (none found) |
| **After Effects** projects on VideoHive | a project with places to fill | accepted sellers | since 1 July 2026 half the price [M](https://author.envato.com/hub/changes-to-envato-market-revenue-share-and-exclusivity-what-you-need-to-know/) | the buyer fills it |
| **Premiere and DaVinci** templates | one file; the maker chooses which knobs show | sellers, users | what the market gives | DaVinci's can be opened and rebuilt; Premiere's only through the knobs |
| **ComfyUI** | a workflow, and nodes (small programs) | the community; the company says 60,000 nodes ([Apr 2026](https://www.globenewswire.com/news-release/2026/04/24/3281014/0/en/comfyui-raises-30m-at-500m-valuation-to-scale-open-source-ai-for-creative-production.html), M) | nothing found | workflows stand on nodes; the file keeps each node's version [M](https://docs.comfy.org/registry/overview.md) |
| **n8n** templates | a workflow without its passwords | the community: 14,434 of them [M](https://n8n.io/workflows/) | 30% of what a brought customer pays, for a year [M](https://n8n.io/affiliates/); paid ones after three accepted | copy and change |
| **Zapier** templates | two steps and which field goes where | app makers, Zapier, users [M](https://docs.zapier.com/integrations/publish/zap-templates.md) | reach | copy |
| **GPT store** | instructions and files behind a chat | anybody: 3 million in two months ([Jan 2024](https://openai.com/index/introducing-the-gpt-store/), M) | promised; stayed a small trial by invitation (S) | nothing found |
| **Claude** skills and plugins | a folder of instructions, with programs | Anthropic, firms, anybody | nothing stated | a **plugin** can name the plugins it needs, with versions ✓ [M](https://code.claude.com/docs/en/plugins/dependencies.md); a lone **skill** cannot [M](https://agentskills.io/specification) |
| **Roblox** | models, tools, games | single makers | money: over 1.5 billion dollars in 2025 (M, seen in a search summary); half of the paid makers earn about 1,500 dollars or less a year [1](https://www.ibtimes.co.uk/roblox-top-creators-devex-payouts-2026-1819403) | put it in and change it |
| **Minecraft** mods | a mod, or a library | volunteers; on the official market, partner firms | Modrinth gives makers 75% of the money from advertising [M](https://modrinth.com/legal/cmp-info) | a mod names the libraries it needs. **Fabric API: 307,045,628 downloads, free licence, updated 22 Dec 2026** ✓ [M](https://api.modrinth.com/v2/project/fabric-api) |

## How quality is kept
| Way | Who | Its weak side |
|---|---|---|
| A person or program looks before it goes in | Envato, n8n, Zapier, OpenAI | queues; still lets things through |
| Counted by use, the unused goes | Canva: about every three months (M, excerpt) | the popular gets more popular (G) |
| A version cannot be changed afterwards; bad ones are marked | ComfyUI's registry [M](https://docs.comfy.org/registry/standards.md) | volunteers must keep up; updates break nodes (S) |
| Nobody looks | third-party plugin places | your own risk |

**What breaks when the program changes:** DaVinci macros vanished after an update (S, about two years old); templates for a newer After Effects do not open in an older Premiere (S); each Minecraft version breaks mods [M](https://fabricmc.net/).

## What hurt or killed them
| Case | What happened | How sure |
|---|---|---|
| **GPT store** | Makers were told they would earn. **Custom GPTs were switched off on 11 December 2026** (some firms: 28 February 2027); makers are told to move to plugins | ✓ [M](https://help.openai.com/en/articles/8554397-creating-a-gpt) |
| **ChatGPT plugins, the first ones** | closed in spring 2024 | S |
| **Storyblocks Marketplace** (single sales) | closed in September 2019: under 5% of members bought there, and people did not understand what was included | ✓ [1](http://www.selling-stock.com/Article/storyblocks-to-close-marketplace), old |
| **VideoHive beside "everything for one price"** | sellers report 75 to 80% less; the firm said a few percent and blamed the market | sources disagree, old |
| **Zapier's shared templates** | end on 5 January 2027 | ✓ [M](https://help.zapier.com/hc/en-us/articles/8496292155405) |
| **Bukkit** (Minecraft), 2014 | one contributor withdrew his rights, and the downloads stopped | S, old |
| **Harmful code** | Minecraft 2023 (fractureiser), ComfyUI 2024, n8n's nodes [January 2026](https://thehackernews.com/2026/01/n8n-supply-chain-attack-abuses.html). In one open skill place a security firm found serious faults in 13.4% of 3,984 skills ([Feb 2026](https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/)) | S; the last one is a firm that sells protection |
| **Everything looks the same** | bloggers say it about untouched Canva designs ([Sept 2024](https://coyotecommunications.com/coyoteblog/2024/09/be-careful-using-canva-nonprofit-graphics-are-starting-to-all-look-the-same/)) | opinion. About CapCut nothing was found that could be read from here |

## Where the sources disagree
- **VideoHive's fall:** sellers in the forum against the firm's then head; both are old.
- **Roblox's shop:** one help page speaks of dollar prices and the seller keeping nearly all, another still of shares in Robux.
- **Minecraft Marketplace:** the maker's share is given as 70% or as about 35%; the firm publishes nothing.
- **Storyblocks' day of closing:** 9 or 10 September 2019.

## What this says for a video app (G, my reading)
- A template gives a user something in a minute and makes videos alike. You named sameness as the fault of Claude's videos. So what is passed on should be the way of working and the parts, **not the look**; the look comes from the person's own videos.
- Nobody we looked at pays the first maker when a second one builds on his work. Doing it would be new, and untested.
- A skill in our app is text AND programs. So a shop between users is at once a safety question, from the first day.

## Not reached
Who made the first hundred things at CapCut, VideoHive, ComfyUI, n8n and Zapier; the ranking rules; CapCut's share; user reviews on G2, Capterra and Trustpilot (not searched); several help pages of Canva, Adobe and Envato refused, and were read only as search excerpts.
