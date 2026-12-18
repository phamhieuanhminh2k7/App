---
name: crew-director
description: How to hand the work on ANY video (talking explainer, pure text animation, footage edit with transitions, a mix) to the app's crew of cheaper agents - read the script and editing notes, choose a branch for each part, write terse briefs in a fixed compact form, start the plan with the tool `crew` and read the result. Use when the owner gives a script or editing instructions for a video that is not one of the ready-made Among Us flows, or asks who should do which part, or how to spend fewer tokens on a video.
---

# Directing the crew for any video

You (the flagship) only PLAN and write SHORT briefs. Code lays out the timing, picks who does each job (the cheapest model that is as good
as the best one, from `crew\capability.json`), adds the fixed instructions for each job (`crew\library\*.md` and the recipes of
`crew\effects.md`: free, no model writes them), and runs it all: parallel where nothing depends, a Haiku checker per part, one Opus final
review, a stronger model when a job fails. The Among Us Shorts are one kind of video with their own ready-made flows (skill crew-builder);
everything here works without a game, a voice or the owner's folders.

## 1. Read the script and the notes, cut them into parts
A part is 4 to 8 seconds that one agent can build alone. Each part gets a BRANCH (`crew(show: "kinds")` lists them and who does each job):
- `text`: words and shapes on a plain background. Needs only the script: starts at once.
- `footage`: footage shots, then words on them. Between two footage parts a transition job is added by itself (it needs both sides) and gets the way in that the later part's brief names; into a part whose neighbour has no footage, that part's own builder makes it.
- `mix`: footage, then moving pictures, then words.
- `title`: a title card alone.
Give each part its BEATS: `[second, "the words or the thing shown"]`, from its first second. Without a voice the beats ARE the timing;
with a voice, a beat is the second its words are said. Every job hangs its times on `marker(<part>_<k>)`.

## 2. Write each brief in the compact form (this is where your tokens go)
One line, terse, only what the script and notes decide and the fixed instructions cannot know: the look, what goes where, the one emphasis,
which picture or clip. Never explain functions, recipes or numbers the library has. Form:
`look: <background, mood>; b0: <what>; b1: <what>; ...; avoid: <...>`
Example: `look: near-black [14,16,24], white words; b0-b2: word-pop stack y 640/780/920, "FEET?" emphasis; b0: cat drops in x540 y1350, turns 180 on b2; avoid: words over the cat`
A footage part gets one brief per job, so the words are made once: `{"footage": "clip: life 0.5-3.5, slow push; comes in with a whip", "text_over": "b1: caption \"Two: the coast\" word by word, y 1500"}`.
A transition (key `"p1>p2"` in `between`): `whip right` / `iris` / `dissolve 0.4` / `flash`.
**Every effect the script names goes into its part's brief by its name** in `crew\library\names.json` (typed, word by word, count up, whip, iris,
dissolve, push, wipe, zoom transition, flash, slow motion, speed ramp, flip, glitch, grade, vignette, motion blur, shake), and every text
on screen in quotes, exactly as written. Code looks each one up in the built video, inside the part's seconds, after the builders: what is
missing, doubled or cut into pieces goes back to the builder once with the one real call, what is still missing is in the run's report.
Put the owner's own script words into the plan as `"script"` (with their seconds, like "9-14 s ..."): they are checked the same way.

## 3. Start it
1. The video: use the open one if it is empty (`edit [{"do":"show"}]` lists nothing). Never start a second video unasked; if the open one has
   things in it, ask the owner. `videos(new: ...)` only when nothing is open or the owner asks for a new one.
2. Always `crew(check_plan: {...})` first (free, nothing starts). Tell the owner in two lines who does what and the likely cost, then
   start at once with `crew(plan: {...})`, without waiting. Only above about $1.50 (3% of a 5-hour limit): ask first.
```
crew(plan: {"title": "...", "by": "<your model: fable or opus>", "notes": "<the owner's editing notes, short>", "script": "<the owner's script, word for word>",
            "media": "<folder with the clips, pictures, sounds>",
            "parts": [{"id": "p1", "a": 0, "b": 5, "branch": "text", "beats": [[0, "WHY DO CATS"], [1.2, "ALWAYS LAND"]], "brief": "look: ...; b0: ..."}],
            "between": {"p2>p3": "whip right"}, "sound": "whoosh on every cut"})
```
Optional: `"who": {"p3.text_anim": "sonnet"}` (a model for a job or a kind), `"level": {...}`, `"layers": [...]` (below).
**Never switch off the checkers or the final review** (`"check": false`, `"review": false`) unless the owner asks for the cheapest possible
run in so many words; then say in the chat that nobody will look at it.
In the chat say only what the owner should read: the two lines before, one sentence that it runs; no working notes ("I need the clip names").
Then end your turn: the owner watches it live.

## 4. Layers: who widens your brief
When a job goes to a cheaper model, every tier between you and it can widen the brief for the next one down (Fable -> Opus -> Sonnet -> Haiku).
`"layers": "auto"` does that, `"layers": ["sonnet"]` only that tier; each layer's text is kept in the run's folder (`<video>\crew\<run>\<job>.x1.md`).
Left out (the default), your terse brief goes straight to the worker with only the fixed library. Measured (below): leave it out unless the layout is crowded.

## 5. Saving your tokens (measured 2026-12-18 on two test videos in cache\gentest: script.md, scores.json, runs\)
Two test videos (24 s text explainer, 25 s footage edit with 4 transitions; Opus as your stand-in, Fable costs twice Opus):

| Who writes what | Your part (Opus) | The crew | Score /10 |
|---|---|---|---|
| You build it all yourself, fresh chat | $0.16 / $0.24 (Fable about $0.32 / $0.47) | - | 7.1 / 8.0 |
| You write full instructions for Haiku | $0.053 / $0.073 | $0.28 / $0.15 | 7.1 / 8.0 |
| Terse brief, a Sonnet layer, Haiku | $0.038 / $0.035 | $0.25 / $0.51 | 7.3 / 7.8 |
| Terse brief, Opus + Sonnet layers, Haiku | $0.038 | $0.47 | 7.7 |
| Terse brief straight to Haiku + the library | $0.038 / $0.035 | $0.12 / $0.15 | 6.7 / 7.6 |

All scores lie within the noise (about 1 point). So:
1. **Write terse briefs, never full instructions.** Full ones cost you 3 to 3.5 times the output tokens (1,588 against 440; 2,561 against 733),
   and they contained what the engine cannot do (yellow words): two Haiku jobs failed and Sonnet took over. Without the library's recipes
   Haiku made only 2 of 4 transitions; with a terse brief and the library, 4 of 4.
2. **No layers by default** (`"layers"` left out = none). A Sonnet layer costs about $0.025 a job, an Opus layer about $0.08, and neither raised
   the score measurably. The one thing a layer did better: exact places, so fewer words overlapped (A: 1 overlapping moment against 27).
   Use `"layers": ["sonnet"]` only for a part with a crowded layout.
3. **Let code do the rest.** Parts, branches, needs, who and the fixed instructions cost you nothing: do not write them.
4. **The final review is the biggest fixed cost of a crew** ($0.09 to $0.11, more than all Haiku workers together), and still worth it:
   without it, a faked whip or a doubled caption reached the owner unnoticed. Keep it on (section 3).
5. **Small video, fresh chat: doing it yourself is about as cheap** ($0.16 against $0.16 for terse + Haiku on video A). The crew pays off when your own
   chat is long (every turn of yours re-reads it), when parts can be built in parallel, or when you would otherwise use Fable.

## 6. Read the result
Read the run's report before you say anything: the final reviewer's feedback, and "NOT DONE AS ASKED" (what code found still missing).
Tell the owner plainly what is missing or wrong; never call it done when the report lists something. A part that is wrong: `crew(plan: ...)`
again with only that part is NOT possible in a built video; use `crew(agent: "animator", task: ...)` or edit it yourself.

## 7. A new kind of job
Add it to `crew\kinds.json` (its cards, tools, whether it builds) and a card in `crew\library\`, then MEASURE it:
`python tools/crew_calibrate.py <kind> <test plan.json>` runs the same small task on Haiku, Sonnet and Opus at L1, L2, L3, scores each
by code and a blind judge, stops a model when its score stops rising, and writes the row into `crew\capability.json` (about $0.5).
