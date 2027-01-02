# Report 13: the cheap war video (2 January 2027)

His order: the cheapest way to a one-minute war video, no drop in quality. Round 1 finds the way, round 2 makes the video (under 2 dollars, aim 1; cap 5 dollars and 1 hour).

## Where the money went (newest Agincourt, 2:16, 91 scenes, 49.9 dollars)
| Part | Dollars | Minutes | Steps |
|---|---|---|---|
| Script | 1.6 | 6 | 9 |
| Voices | 7.9 (model 7.5, the voices themselves .36) | 77 to 168 | 76, 23 questions to Astra, 92 takes |
| Assignments | 2.3 | 8 | |
| Characters | 1.1 | 3 | |
| Scenes | 13.0 | 85 | 153 |
| Words on the picture | 2.8 | 15 | |
| Sounds | 12.0 | 99 | 153, 46 questions to Astra, 36 searches |
| Reviewer | .3 | | |
| Skills brought up to date | 8.9 | 50 | |

Others: Thermopylae 98.9, Vienna 97.7, Osowiec 65.7 (no voices), War short 2 in Minecraft 56.5, made again 34.0.

**The friction:** an agent reads its own long talk again at every step; each begins with a huge text; three rounds; the same sounds searched again in every video; skills updated after every round.

## The way now
Structure and agents are the same. Each agent's own program does the work with code and asks a model ONE short question without tools only where something must be judged or written (`Code\onepass\` in the project, `engine\small.py` in the app).

| Part | Way that stayed | Dollars | Time |
|---|---|---|---|
| Script | Opus, one question; Haiku holds the facts against the Wikipedia article | .20 | 1:45 |
| Voices | readings chosen by code and by one question to Astra; manner of speaking from one small Sonnet question | .10 | 5:30 |
| Assignments | Sonnet, one question, with the seconds of every word | .25 | 2:40 |
| People | Haiku picks words out of the studio's wardrobe, code makes the figures | .005 | 0:35 |
| Scenes | three Haiku scripts side by side, code finds every camera and measures which script is better, Opus repairs once with stills, code takes back what the repair made worse | .55 to .60 | about 20 min |
| Words on the picture | code | 0 | 0:15 |
| Sounds | code reads the film's own log and lays recordings out of a store of proved sounds; one Haiku question for places and music | .01 | 1:25 |

## What was tried
| Trial | Dollars | Result |
|---|---|---|
| Script by Opus medium | .185 | **chosen** |
| Script by Opus high / Sonnet high | .246 / .181 | not better / not cheaper |
| Script by Haiku | .013 | weak, flat |
| Assignments by Opus low / medium | .506 / .580 | not better than Sonnet |
| Film script by Opus low | .544 | same staging faults as the small ones |
| Film script by Sonnet medium | .336 | good, but not better than Haiku with code and one repair |
| Film script by Haiku, medium | .03 to .05 | uneven: so two side by side, the better is taken |
| Film script by Haiku, high | | nothing after 14 minutes |
| The one repair by Sonnet / Opus, the same film | .19 / .46 | **Opus chosen**: cameras worth 2.71 (2.24 before), faces free, the speech can be followed; Sonnet left faces behind horse and sword |
| The repair by Opus at effort low | .47 | costs the same |
| A second repair of the weakest eight scenes | .11 | code took all of it back: left out |
| A repair that code does not check | .18 | makes some scenes worse: now these go back |
| The same agents with their programs, but the expensive one woken when a program fails | .66 and .93 lost | now the step stops and says why |
| Self updating after a video | 8.9 before | off |

## The rehearsal (Cannae, 1:03, in a copy of the app, through the whole workflow)
Without what the failed starts cost: about **0.83 dollars** (script .198, voices .101, Assignments .247, people .005, scenes .264 with Sonnet's repair, sounds .011, words 0, reviewer .005). With Opus's repair it would have been about 1.1. Every word is understood by the listener in the finished mix; loudness -14.3, peak -1.0. It lies in `D:\App data\Trying out\cheap data`.
Faults found by it and repaired in the app: a program that breaks woke the expensive agent (now `exit 3` stops the step); a hairline of the next letter on signs; a half hidden face counted as seen; "one invader" became "1 invader".
