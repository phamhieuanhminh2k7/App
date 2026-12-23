# Raw footage in, a finished short out: the brief (24 December 2026, night)

## The owner's words (he is asleep: nobody asks him anything; work)
"I got another direction for phone version now. As there are previews. Working from computer and phone are almost
the same as both will use Api. It is just about the time it take to render the video after showing the preview.
I would want to focus on phone's workflow first, and they prefer convenience. My target customers are individuals
who dont do much edit, and their videos dont have to many cut/transitions. In short, they will just go dumb these
footages into claude and let it works. For each person, there goals might be different as what talk are different,
and therefor, I would want you to test out different workflow like this one. You will have to analyze what are the
priorities of the user from the previous video they have only. For example, with cater PC, what they prior is the
rawness. You will have to somehow show it in the animation.
I would want you go to youtube shorts, or tiktok if possible and download those raw videos. Analyze it yourself,
catagorize them, and started to edit them.
Why claude can not handle their workflow easily for now? They can hand it to claude, but what claude will do is just
mainly emplasize what they said, no animatiom, no transition.
You shouldnt ask any questions as I am going to sleep now. Just work. Also, those workflows that you have been doing
are not going to wasted, they are going to be a part of the short form content. This is a good idea"

## What that means (Claude's reading; a guess is marked)
- The customer: one person who films himself or his thing with a phone and barely edits. He drops the footage in and
  gets a finished short back. No timeline, no settings.
- What decides the edit is THAT PERSON'S OWN PRIORITIES, read only from the videos he has already posted: what he
  keeps (rawness, a calm pace, jokes, close shots of the product, numbers...), what he never does. The edit must
  serve those, and show them: for a creator whose point is rawness, the animation itself has to feel raw (rough,
  hand-made, quick, never glossy). "cater PC" is his example of such a creator (guess: a PC-building channel whose
  appeal is unpolished, honest talk); an example of his is an illustration, never material: find real creators.
- The gap he names: today a model given such footage only stresses the spoken words (captions that pop). No
  animation, no transition, nothing that is made for what is being said. Closing that gap is the work.
- The kinds built on 23 and 24 December are the PARTS for this: words on screen as a part
  (`research/kinds by skill/words as a part/`), data story charts, 2D explainer drawings, map shots, the screen
  tutorial's pointer and boxes, the Sound part that places given sounds. Their skills are in `.claude/skills/`.
  The engine's word timing is repaired (`engine/measure.py`, `tools/test_measure.py`).

## Rules
- **Videos from the internet**: he allowed downloading ("go to youtube shorts, or tiktok if possible and download
  those raw videos"; earlier: "yes, you can download resources online"). Use an ordinary downloader (`yt-dlp`,
  installed with pip into a folder of its own or the user site) with plain requests. If a site answers with a bot
  wall, a sign-in demand or a captcha: STOP for that site. Do not use cookies, accounts, proxies, or any trick to
  get around it; take another site or another source (TikTok's public pages, Vimeo, Internet Archive, Wikimedia
  Commons, Pexels and Pixabay videos, creators' own sites) and say what was refused.
- These videos belong to their makers. They are for analysis and test edits ON THIS PC ONLY: they and everything
  cut from them live in `C:\Users\Quan\raw-work\` (outside the app's folder, so they are never committed or
  pushed), never inside the repository, never uploaded anywhere. In the app's folder keep only your own writing:
  notes, breakdowns, code, sheets of small stills (at most 360 px wide) where a picture is needed to show a point.
- Sound: nobody makes any sound. A video's own sound is kept and cut. Sounds and music may only be the CC0 files in
  `research/kinds by skill/words as a part/sounds/` (or others of the same licence, listed with their source).
  The voice service is NOT needed here: the people in the videos speak themselves.
- Listening is by transcript (faster-whisper is installed; `engine/measure.py` gives word times): never say a sound
  is good. Nobody can watch a clip move: judge by sheets of stills and by numbers, and say so.
- The checks never touch the owner's real `projects\` or `skills\` (test copies with their own folders and port).
  One new engine file per workflow (`engine/flow_tools_<name>.py`) plus one import line in `engine/flow_tools.py`.
  Do not commit to git. Stop every program you started. Paths RELATIVE to the app's folder (its name has accents).
- Keep `FAILURES.md` as types (see `research/kinds by skill/BRIEF.md`, the section FAILURES). Plain words; a guess
  is marked; never state as proven what was not tried.
