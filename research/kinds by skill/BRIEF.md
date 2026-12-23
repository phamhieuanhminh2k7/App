# One kind of video, from nothing to a run in the app: the brief for a lead

You lead ONE kind of video. You take it the whole way: learn the craft, test it, write the skill, prove the skill
with an agent that knows nothing else, and run it inside the owner's video app with cheap agents. The same was done
for Minecraft filming on 23 December 2026; read how it went before you start:
`CLAUDE.md` (section "Minecraft filming on the second PC"), `.claude/skills/minecraft-film/SKILL.md` (what a
finished skill looks like), `research/minecraft film/BRIEF.md` and `remake/ORDER.md` (how helpers were briefed).

## Who this is for
The owner designs an app in which agents make videos (`CLAUDE.md` says what a project, a resource, an agent, a gate
is). He is not a programmer and he is away. He has many tokens to spend and wants them used: work side by side
with helpers of your own, do not go one step after another when steps do not depend on each other.
His words for today's wider aim: "What I want to do here is to note those failure mode and automate the workflow,
automate the skill building skill and so on, so that they will not hit those obstacles, those problems, those type
of problems in the future." So your wrong turns are a result too: see FAILURES below.

## The five steps
1. **Learn and test** (helpers side by side). Take the kind apart: what must be shown, with what. Send reading
   helpers online (model "sonnet") for how such videos are made and what makes them good, and testing helpers
   (model "opus" or "sonnet") that each PROVE one part with a short clip they looked at. Each leaves a
   `FINDINGS.md` (works with the exact code / does not work / not tried). If your kind has a tool to build first
   (something that turns code into pictures), build and prove it yourself before the helpers start.
2. **A model video.** Pick ONE real, good video of the kind as the thing to equal, and take it apart from what can
   be read about it (YouTube refuses this PC: no downloading, no going around its wall; use transcripts, written
   descriptions, your knowledge, the breakdowns in `research/three kinds/<kind>/` if the kind is there). Write
   the order for a remake of about 45 to 60 seconds: the words, a second for each word, the rules of the model.
3. **Remakes side by side.** At least three helpers each make the whole video alone from the order, each told to
   take a different approach. Lay them side by side (sheets of one picture a second), judge which is best and why,
   and write down what ALL of them got wrong.
4. **The skill.** Write `.claude/skills/<kind>/SKILL.md` (at most 1,800 words) from what held up: the tool, the
   way of working, proven recipes with exact code, traps, what is not proven, code to copy. Then the real test:
   a FRESH helper on a cheap model ("sonnet"; also try "haiku") that is given ONLY the skill file and a new order
   (another video of the kind) makes a video. Watch where it stumbles, repair the skill, test again with another
   fresh helper. The skill is done when a cheap fresh helper gets a usable video at the first try.
5. **In the app.** Build a project of this kind in a TEST COPY of the app (own skills folder, own port; the way
   `research/three kinds/animation 2d/work/run_in_app_2.py` does it; never the owner's `skills/`), with cheap
   agents (Sonnet 5.6; Haiku 5.5 if the engine can), the skill as their knowledge, the tools they need in ONE new
   file `engine/flow_tools_<kind>.py`, no gates, and run one whole video through the engine with real models to
   the end. Repair the workflow or the tool when it breaks, never the result by hand.

## Rules (the owner's; they are not negotiable)
- **Nothing that is heard is made**: no synthesized voice, sound or music, not even for a test. Videos are silent
  with subtitles, unless real sound already lies on this PC and belongs to the kind (then it is cut, never made).
- Nothing is downloaded except what a reading helper reads as a page. No stock footage, no fonts, no packages
  (`pip`, `npm`): use what is installed (Python 3.13 with numpy, Pillow, scipy, faster-whisper; Node 26; ffmpeg;
  Chrome). No accounts, no sign-ins, no keys.
- Paths relative to the app's folder: its full path has accents that break tools. Big working files (frames) go
  to `C:\Users\Quan\kinds-work\<kind>\`, results into your folder `research/kinds by skill/<kind>/`.
- No git at all. Do not touch `USER.md`, the owner's `skills/`, other leads' folders, `tools/mc_film.py`, or the
  Minecraft games. Stop only programs you started.
- `engine/flow_tools.py` is shared: add exactly ONE line at its end (`import flow_tools_<kind>`), reading the file
  again right before you change it, because other leads add their line too. `python tools/test_flow.py` must still
  pass (263 checks) when you are done.
- "Looked at" means a picture you opened. A clip nobody looked at is not proven. Nobody here can watch a clip
  move: check movement by numbers (see `research/minecraft film/tests/camera/smooth.py`) and say so.
- Plain words, short sentences. A guess is marked as a guess. Never state as proven what was not tried.

## FAILURES.md: your wrong turns, as types
Keep `research/kinds by skill/<kind>/FAILURES.md` from the first hour, and make every helper report its own wrong
turns to you. One entry per wrong turn: **what happened** (two lines), **how it was noticed** (or that it was
only luck), **what it cost**, **the type, said without naming this kind of video** (for example: "a tool said done
without checking that the work happened"; "two workers shared a thing nobody told them was shared"; "a claim was
called proven by a weaker check than it needs"), and **what would have prevented it** (a question to ask first, a
check to run, a rule). Include the helpers' wrong turns you see in their work even when their report hides them.

## What you leave in `research/kinds by skill/<kind>/`
`tests/` (findings and clips), `remake/` (the order, the remakes, `JUDGED.md`), the videos made from the skill alone
(`from skill/`), `app run/` (`run_in_app.py`, the workflow as data, the finished video, `real run.md` with models,
credits and minutes per agent, every break, the engine's gaps), `FAILURES.md`, and `REPORT.md` (at most 500
words: what is proven, what is not, the best video of each step by file name).
Your last message to me: ten lines at most.

## Changes for the evening of 23 December 2026 (these override the rules above where they differ)
The owner chose this work again with many tokens to spend: "Going with the first one. You can try multiple domain.
I dont want to try it out with minecraft, but something you can do it directly, right away. I will give you the API
keys of my google studio. You will use voice from it. No need to ask permission."
- **The voice is allowed now, in one way only**: through the app's own code (`engine/voice.py`, the maker the app's
  voice tool uses; read `CLAUDE.md` and that file's head). The key is a file the owner places himself; the setting
  `voice_key_file` says where. NOBODY opens, prints, copies or logs that file or the key, and nobody calls the voice
  service except through `engine/voice.py`. Check whether a key is there with the app's own `key_state()` (it says
  only found or missing). While it is missing: work silent with estimated word times, and add the voice as soon as
  it is there. The service has a daily limit: make the voice ONCE per order (one script of 120 to 160 words), keep
  the takes, and let every remake reuse the same voice and its real word times. Never make a voice for a test line.
- Still nothing else that is heard: no music, no sound effects, nothing synthesized by you.
- Other leads work on other kinds at the same time, and another helper is finishing a pass over the app's code
  (`engine/desk.py`, `engine/phone_app.py`, `preview/`, `tools/test_*`): do not touch those. Your code lives in your
  own folder and in ONE new file `engine/flow_tools_<kind>.py` (plus the one import line at the end of
  `engine/flow_tools.py`, read again right before you add it).
- The checks must never touch the owner's real `projects\` or `skills\`: every test copy of the app gets its own
  skills folder, its own projects folder and its own port (ask the app's code how; `tools/test_desk.py` shows it).
- Git: do not commit; the main session does.
- A folder for your kind may already hold a few minutes of work from this morning: read it, keep what is true.
- You may and should start helpers of your own side by side (readers on "sonnet", builders on "opus" or "sonnet").
