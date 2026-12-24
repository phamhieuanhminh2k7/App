# The night of 24 December 2026: complex workflows of cheap workers

Read this whole page first. You know nothing else of the conversation. Then read
`research/workers by role/RESULTS 24 December.md` (what the afternoon's 300 test runs found), 
`research/workers by role/haiku lab/REPORT.md` (RULES FOR A ROLE), `research/workers by role/THE TOOL.md`
(`tools/role_run.py`: the only way a model is called in these tests; it counts tokens, dollars, seconds) and the skill
`.claude/skills/role-workflow/SKILL.md`.

## What the owner wants tonight, in his words
- "We will focus on this one single task tonight. To be able to build a very complex workflow with haiku, so we have
  the best job quality with the lowest price."
- Two kinds. First, the easier: "the word on screen videos you made yesterday. Will you be able to detach it into small
  tasks for agents (general names), and then smaller task for haiku for such a job? That would be the best mile stone
  we have ever reach." Second: a video like his example `..\premium-intro.mp4` (taken apart in
  `research/workers by role/example/ANALYSIS.md`, `KIT.md`, `REPORT.md`): "That will create a huge marketing effect if
  we are able to make that video for like less than 2$ per mins."
- For someone who keeps making the same kind of video, the dear part (design, the look) is paid once.

## His new connections (build these, they are the point)
1. NOT EVERY AGENT WORKS ON EVERY VIDEO. "based on the analysis version, opus playing roles as the orchestration will
   think and assign jobs for agents that need for that one specific animation/transition ... may be 90% of agents will
   not be used, but it is worth it for the price." So: a CATALOGUE of many small agents with general names, each one
   line long for the orchestrator to read (never their whole skills). Opus reads the script and the catalogue once and
   assigns, moment by moment, which agent does what. An agent that is not called costs nothing.
2. INSIDE A CALLED AGENT the work is small tasks for Haiku (one thing each, the lab's rules), code works out every
   number, code checks and names faults (at most two retries).
3. NO CUTS: these videos flow without a cut, so neighbours need a HANDOVER. His first idea was the last 30 frames; his
   reason: "some movement require you to catch the speed of the movement, not only how it is here." Agreed with him:
   the handover is DATA, not pictures: for everything on screen at the boundary, where it is, how big, its colour,
   AND how fast and which way it moves (and turns, grows, fades). Opus fixes these handovers in its plan BEFORE anyone
   starts, so neighbours work at the same time toward the same state; code checks the join (place AND speed must
   match). Real frames only where the part before is filmed footage, and then one or two.
4. A REVIEWER INSIDE EACH AGENT: "there should be one to check if the final result match with the request, the role
   that the opus manager assign it." So Opus writes every assignment as lines that can be checked; a Haiku reviewer
   (the lab: as good as Sonnet at clear rules, a twelfth of the price) checks the agent's result against them.
5. LOOKING: "a few, fine. What matters is just an overall speed ... If sacrificing very little time to have a much
   better quality, that is a very good trade off." A few stills or a very short render inside the work are allowed.
6. "you can constantly render and send it to me on phone. Dont render too much tho, but send me enough. My eyes, and
   judgements are important." So every lead tells the main session when a short render exists.

## What the afternoon found (keep to it, or prove it wrong)
Haiku chooses, places, times, checks and fixes nearly for free; it draws weakly from nothing, drops the point of a
video and picks the literal idea; a manager that reads everything is 50 to 87% of the money; "zero faults by code"
never meant good; a new drawing is made once by a stronger model as pieces with settings, in a FIXED form the app
owns; things that share space or time stay in one worker; a fix gets the old file and the note; a relative note shown
twice undoes itself; Opus earned its place as judge of sense and logic.

## Models and counting
Haiku 5.5 for the small tasks (effort low where the tool allows). Sonnet 5.6 to write a piece of drawing code once.
Opus 5.6 ONLY as the orchestrator's one planning call per video and one last look, through the tool like the others
(model `opus`; if the tool refuses it, say so and use Sonnet in that seat, marked). Never Fable. Every call counted;
your own work as lead is not the product's price: say roughly how big it was.
Report per video: dollars and seconds for making, per seat (orchestrator, each agent, reviewers); the same for each fix.

## Rules (the owner's; breaking one is worse than not finishing)
- Nobody makes anything that is heard: no synthesized sound, voice or music, not even for a test. A voice take that the
  voice service already made yesterday may be laid under a render unchanged; nothing new is made, the voice service is
  not called, the voice key file is never opened.
- This PC is his brother's: never the CPU at full load. Every browser, ffmpeg, render and still goes through the
  engine's one lock for heavy work (`engine/safe.py` `heavy`, `engine/programs.py` `run`; `python engine/safe.py`
  says who works); ffmpeg `-threads 6` at most; renders SHORT (at most the video's own length, once per result worth
  showing), small stills. Others wait for the same lock: take it late, give it back at once.
- Work only inside your own folder under `research/night of roles/`. RELATIVE paths only, from the app's folder; never
  `cd` with a full path (OneDrive has a twin folder; check with `ls` after writing).
- Change nothing in `engine/`, `preview/`, `phone/`, `skills/`, `projects/`. No commit, no push.
- Other people's videos and pictures never go into the app's folder (`C:\Users\Quan\raw-work\` is for those).
- Plain words. Say what is measured, what you saw in stills, what is a guess. Write your report file early and keep
  it current: the session's usage limit can stop you at any moment, and the file is what remains.

## The owner's goal for tonight, said again at 21:10 (read this as the measure of your work)
"today's goal is not the best video or so, but for the general skills (for orchestrator, for the designer as you give it
the reference video). And the second goal is the overall designs." So a video is evidence, not the product. What must
remain from every piece of work tonight: rules that hold for ANY kind of video, written so they can go into a skill
(orders, each with the measurement or the owner's word behind it), and what the piece says about the overall design.
