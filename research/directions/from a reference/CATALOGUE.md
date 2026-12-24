# What exists: 15 workflows and 6 parts, one card each

**The answer first.** 15 complete workflows can be opened by the app today; 10 of them have made at least part of a video with real models. 8 parts can be taken out of one and put into another; only two of these joins were ever run. Seven more kinds exist on paper only.

**How sure.** The agents, what each reads and gives, and the tools are read by code from the workflows themselves (`tool/make_catalogue.py`; run it again when one changes). The look, the cost and the limits are written by hand from each one's `real run.md` or run log. Costs are what the app counted; 1000 credits = 1 dollar. Raw workflows were still being built by others on 24 December: their cards are of that morning.

| Workflow | The picture is made of | Who speaks | The user gives | Cost | Tried |
|---|---|---|---|---|---|
| **Words on screen** (`words`) | large words alone | narrator nobody sees | one line: a subject and one or two checked facts | 874 credits | 1 run |
| **Data story** (`data`) | drawn charts | narrator nobody sees | one sentence of an idea and a table of numbers with its source | 855 and 953 credits | 2 runs |
| **2D explainer** (`explainer`) | drawn figures and objects | narrator nobody sees | one line: a question or a subject | 16,580 credits (6,000 to 8,000 expected after a repair) | 1 run |
| **Map story** (`map`) | map or globe | narrator nobody sees | one line and a sheet of facts with places and sources | 1,640 credits | 1 run |
| **Screen tutorial** (`tutorial`) | screen recording | narrator nobody sees | the web address, and in one paragraph what is to be shown | 709 credits | 2 runs (one without voice) |
| **Minecraft short** (`minecraft`) | game picture | narrator nobody sees | a script with the second of every word | 7,660 credits for 22 seconds | 1 run, half a film |
| **Among Us short** (`among_us`) | game picture | narrator nobody sees | a recording of a game; side footage when asked | 7,780 credits | 1 whole video |
| **Cut from a long talk** (`talk_cut`) | filmed person talking, large words alone | several people | one long recording of a talk | 300 to 427 credits, 600 more for a note | 3 runs |
| **Cut and subtitles** (`raw_pack`) | filmed person talking, filmed hands or a thing | the filmed person | the raw film; if wanted a line of settings | 25 credits | 3 runs |
| **One person explains** (`raw_explains`) | filmed person talking | the filmed person | the raw film | not finished yet: about 262 credits up to reading the person | rehearsed; the paid run was going on |
| **Steps to a result** (`raw_steps`) | filmed hands or a thing | the filmed person | the raw film | not finished yet | rehearsed only |
| **Finding the fault** (`raw_fault`) | filmed hands or a thing | the filmed person | the raw film | not finished yet | rehearsed only |
| **A day in pieces** (`raw_day`) | filmed places, animals or a body moving, filmed person talking | the filmed person | the raw film | over 1,070 credits; the run stopped at a fault near its end | 1 run, stopped at the drawing after a send-back |
| **Just watch** (`raw_watch`) | filmed places, animals or a body moving | nobody | the raw film; one line who or what it is about; the person's file | 826 credits | 1 run, with the changes for a shown video |
| **Do as my body does** (`raw_body`) | filmed places, animals or a body moving | nobody | the raw film; one line what it is about; the person's file | not finished yet | not run |

## Words on screen (`words`)
The narrator's own words ARE the whole picture: huge letters on a plain ground, one thought a screen, each word there the moment it is heard; words shake, fall, split, get struck out; the ground changes colour two or three times. No charts, no figures, no filmed picture, no separate subtitles.

- **Layers:** words as picture, drawing (dots, bars, circles only)
- **The user gives:** one line: a subject and one or two checked facts
- **Cost, time:** 874 credits; 15 min (most of it waiting for the PC)
- **Cannot:** show how something looks or works; carry a table; hold footage
- **Joins with:** its Words agents also exist as a part (words_part)
- **Where a style can be put in:** writer: tone, length, pauses; composer: letters, colours, how words move, how full a screen is

| Agent | Kind | Reads | Gives |
|---|---|---|---|
| Writer | sonnet | idea | script |
| First reader | sonnet | idea, script | script_check |
| Makes the voice | code `ws_voice` | script, script_check | spoken |
| Composer | sonnet | script, spoken | score |
| Draws the screens | code `ws_look` | spoken, score | looks |
| Picture judge | sonnet crew | looks | look_check |
| Makes the film | code `ws_film` | spoken, score, look_check | video, seconds |
| Last eyes | sonnet crew | seconds | film_check |

## Data story (`data`)
Charts drawn by code on a paper-like or dark ground: lines that grow, bars, blocks, a hundred dots, huge numbers that count, each landing on the word that says it; one strong colour for the main thing; small subtitles; a source line. Now and then one of its own pictures is only a title, a unit or a single huge word on the chart's own ground: that is its own work and no added part.

- **Layers:** chart, number, captions
- **The user gives:** one sentence of an idea and a table of numbers with its source
- **Cost, time:** 855 and 953 credits; 7 min
- **Cannot:** draw people or things; show places; work without a table
- **Joins with:** words_part (proven), sound_part (proven)
- **Where a style can be put in:** writer: tone, what is said first; designer: which charts, colours, letters, how much stands on a picture

| Agent | Kind | Reads | Gives |
|---|---|---|---|
| Finder and writer | sonnet | idea, numbers | script, plan |
| Number judge | sonnet | numbers, script, plan | fact_check |
| The narrator's voice | code `data_voice` | script, fact_check | seconds |
| Designer | sonnet | script, seconds, plan, numbers | story |
| Draws the stills | code `data_draft` | story, seconds, numbers | sheets |
| Picture judge | sonnet crew | script, numbers, sheets | look_check |
| Makes the video | code `data_film` | story, seconds, numbers, look_check | video, film_sheet |
| Final judge | sonnet crew | script, numbers, film_sheet | final_check |

## 2D explainer (`explainer`)
A cartoon: drawn figures with faces, animals, rooms, cut-open bodies and machines, a new drawn picture every two seconds acting out each sentence; subtitles below. Nothing is filmed.

- **Layers:** drawing, captions
- **The user gives:** one line: a question or a subject
- **Cost, time:** 16,580 credits (6,000 to 8,000 expected after a repair); 47 min
- **Cannot:** hold exact numbers; look like a photo; be cheap
- **Joins with:** words_part (on paper)
- **Where a style can be put in:** writer: tone; director: cast, colours, which picture for which sentence; cast_builder: how figures are drawn; artist: how a scene is drawn

| Agent | Kind | Reads | Gives |
|---|---|---|---|
| Writer | sonnet | idea | script |
| Speaks the words | code `ex_voice` | script | seconds |
| Director | sonnet | script, seconds | plan |
| Plan judge | sonnet | script, plan | plan_check |
| Cast builder | sonnet | plan, plan_check | cast |
| Draws the cast | code `ex_cast` | cast | cast_pics |
| Cast judge | sonnet crew | cast_pics | cast_check |
| Shot artist | sonnet crew | plan, seconds, cast, cast_check | shots |
| Draws the stills | code `ex_draft` | plan, seconds, cast, shots | stills |
| Shot judge | sonnet crew | stills | shot_check |
| Draws the video | code `ex_film` | plan, seconds, cast, shots, shot_check | film, film_pics |
| Film judge | sonnet crew | plan, film_pics | film_check |

## Map story (`map`)
A drawn globe or flat map fills the picture; the camera flies and turns; routes draw themselves, countries light up, borders move, sizes are laid on each other; place names, a counter of kilometres or days; subtitles.

- **Layers:** map, label or tag, number, captions
- **The user gives:** one line and a sheet of facts with places and sources
- **Cost, time:** 1,640 credits; 46 min (25 of them waiting)
- **Cannot:** show anything that is not a place, a way or a size; streets of a town
- **Joins with:** words_part (on paper); one map shot can also be laid into footage (laid_things)
- **Where a style can be put in:** writer: tone; film_writer: colours, camera, labels

| Agent | Kind | Reads | Gives |
|---|---|---|---|
| Researcher and writer | sonnet | idea, facts | script, facts_used |
| Fact judge | sonnet | facts, script, facts_used | fact_check |
| The narrator's voice | code `map_voice` | script, fact_check | seconds |
| Film writer | sonnet | script, seconds, facts_used, facts | film |
| Draws the draft | code `map_draft` | seconds, film | sheets |
| Picture judge | sonnet crew | script, sheets | look_check |
| Makes the video | code `map_film` | seconds, film, look_check | video, measures |
| Final judge | sonnet crew | script, facts_used, video, measures | final_check |

## Screen tutorial (`tutorial`)
A real web page or program fills the picture; a drawn pointer moves and clicks, boxes and rings mark a button, the picture goes closer to one spot, step labels, captions.

- **Layers:** pointer or box, zoom or push, label or tag, captions
- **The user gives:** the web address, and in one paragraph what is to be shown
- **Cost, time:** 709 credits; 7 min
- **Cannot:** use pages behind a login; use the person's own screen recording
- **Joins with:** nothing tried
- **Where a style can be put in:** writer: tone, how much is explained; pathfinder: which steps

| Agent | Kind | Reads | Gives |
|---|---|---|---|
| Reads the page | code `tut_map` | idea | page_map |
| Pathfinder | sonnet | idea, page_map | path |
| Walks the path | code `tut_walk` | page_map, path | walk |
| Witness | sonnet crew | walk | seen |
| Writer | sonnet | idea, page_map, path, walk, seen | order |
| Draws the draft | code `tut_draft` | order | sheets |
| Picture judge | sonnet crew | sheets | look_check |
| Speaks and films | code `tut_film` | order, look_check | video, measures |
| Final judge | sonnet crew | idea, video, measures | final_check |

## Minecraft short (`minecraft`)
Scenes filmed inside the block game Minecraft by code: sets of blocks, a player figure or floating items, a planned camera; one shot for each sentence; subtitles.

- **Layers:** captions
- **The user gives:** a script with the second of every word (the voice is given)
- **Cost, time:** 7,660 credits for 22 seconds; 30 min for 22 seconds
- **Cannot:** another game; a long video; recorded play of the user
- **Joins with:** nothing tried
- **Where a style can be put in:** planner: which shots, how large things are; shot_writer: camera

| Agent | Kind | Reads | Gives |
|---|---|---|---|
| Planner | sonnet | script, seconds | plan |
| Plan judge | sonnet | script, seconds, plan | plan_check |
| Set builder | sonnet | plan, plan_check | places |
| Builds the places | code `mc_places` | plan, places | place_pics |
| Place judge | sonnet crew | place_pics | place_check |
| Shot writer | sonnet crew | plan, seconds, places, place_check | shots |
| Films the stills | code `mc_draft` | plan, seconds, place_pics, shots | stills |
| Shot judge | sonnet crew | stills | shot_check |
| Films the video | code `mc_shoot` | plan, seconds, place_pics, shots, shot_check | film |
| Film judge | sonnet crew | plan, film | film_check |
| Joins the video | code `mc_finish` | film, film_check | video |

## Among Us short (`among_us`)
The user's own recording of the game Among Us, cut to a narrator's story: zooms, circles, small characters and stickers laid on it, sound effects, subtitles, the picture in a band with a blurred copy round it.

- **Layers:** captions, cutaway, sticker or emoji, sound effects, zoom or push, music
- **The user gives:** a recording of a game; side footage when asked
- **Cost, time:** 7,780 credits; 35 min
- **Cannot:** know another game without a new footage reader
- **Joins with:** nothing tried
- **Where a style can be put in:** script_writer: tone; effects: effects; animation: small animations; side_things: stickers

| Agent | Kind | Reads | Gives |
|---|---|---|---|
| Footage analysis | sonnet crew | footage | translation |
| Script writer | opus | translation | script, voice_ins, model_script, cutouts, side_ask |
| Voice maker | code `voice_maker` | voice_ins | voice, voice_time |
| Side footage analysis | sonnet crew | side | side_cut |
| Allocator | opus | model_script, voice_time, cutouts, side_cut | assign, cut |
| Effects | opus | assign, cut | fx_log, fx |
| Animation | opus | assign, cut | an, an_log |
| Side things | sonnet | fx, an, cut | sd, sd_log |
| Workflow reviewer | opus | fx_log, an_log, sd_log | review |
| Final reviewer | opus | review | final |

## Cut from a long talk (`talk_cut`)
One passage of 3 to 6 minutes out of a very long conversation between people, joined in the silences. The first form has sound only: the words of the talk stand as captions on a dark ground with a title; no camera picture of the speakers.

- **Layers:** captions, title
- **The user gives:** one long recording of a talk (an hour or more)
- **Cost, time:** 300 to 427 credits, 600 more for a note; 2 min after the words are made
- **Cannot:** show who speaks (no picture); be shorter than about 3 minutes
- **Joins with:** words_part (on paper)
- **Where a style can be put in:** editor: which passage, title

| Agent | Kind | Reads | Gives |
|---|---|---|---|
| Ears | code `talk_ears` | talk | words |
| Talk editor | opus | words | plan |
| Stranger | sonnet | piece | review |
| Cutter | code `talk_cut` | words, plan | piece, video, joins |

## Cut and subtitles (`raw_pack`)
The person's own footage, tightly or gently cut, with subtitles and NOTHING else: no title, no drawings, no music. With 'a little animation': also a number taped on, a small push-in, an underlined word, three a minute.

- **Layers:** captions
- **The user gives:** the raw film; if wanted a line of settings (pace; subtitles: letters, size, colour, box, top or bottom; length)
- **Cost, time:** 25 credits; a few minutes of work; the rest is waiting for the PC
- **Cannot:** work when nobody speaks; show anything that is not in the footage; leave the subtitles out
- **Joins with:** its reading of the script is used by the other raw workflows
- **Where a style can be put in:** subtitles: SETTINGS by the user: pace, font clean/hand/serif/heavy/typewriter, size, colour, box, top/middle/bottom, length; cutter: what stays

| Agent | Kind | Reads | Gives |
|---|---|---|---|
| Seeing | code `pack_see` | raw | seen |
| Eyes | haiku crew | seen | stills_said |
| Script | code `pack_script` | seen, stills_said | script |
| Reading | haiku | script | marks |
| Coloured script | code `pack_reading` | marks, seen | reading |
| What stays | haiku | reading, settings | keep |
| Cutter | code `pack_cut` | reading, keep, settings | cut |
| Subtitles and check | code `pack_film` | cut, settings | video, checked |

## One person explains (`raw_explains`)
One person talks to the camera about one thing; two to four times the talk is covered by, or stands in front of, a DRAWN picture of what the person says and cannot show: a mechanism, an amount taken apart, a page of a study; quiet captions.

- **Layers:** captions, drawing, page or source
- **The user gives:** the raw film (minutes long); 5 to 8 of the person's earlier videos as numbers and stills (their rules are read from them)
- **Cost, time:** not finished yet: about 262 credits up to reading the person; unknown
- **Cannot:** cover the talk with other FILMED pictures (it only draws)
- **Joins with:** nothing tried
- **Where a style can be put in:** person_reader: where the subject goes, letters, colours; director: which sentences get a picture; artist: how it is drawn

| Agent | Kind | Reads | Gives |
|---|---|---|---|
| Seeing | code `pack_see` | raw | seen |
| Eyes on the footage | haiku crew | seen | stills_said |
| Script | code `pack_script` | seen, stills_said | script |
| Reading | sonnet | script | marks |
| Coloured script | code `pack_reading` | marks, seen | reading |
| What stays | sonnet | reading | keep |
| Eyes on the earlier videos | sonnet crew | numbers, earlier | signs |
| Reads the person | sonnet | numbers, signs | person |
| Cutter | code `explains_cut` | reading, keep, person | cut |
| Director | sonnet | cut, reading, person | shows |
| Artist | sonnet | shows, cut, person | code |
| Draws the stills | code `explains_draft` | shows, code, cut, person | draft |
| Eyes on the drawings | sonnet crew | draft, shows, person | remarks |
| Makes the film | code `explains_film` | draft, remarks | video, checked |
| Beside the original | code `explains_side` | video | beside |
| Final judge | sonnet crew | beside, person, shows | verdict |

## Steps to a result (`raw_steps`)
Hands make something, seen from above or beside: result first, then the steps, a strip or list of steps under the picture that ticks, the real numbers large at their word, waiting made short; the finished thing at the end; captions.

- **Layers:** captions, counter or clock, number, lasting banner
- **The user gives:** the raw film (minutes long); 5 to 8 of the person's earlier videos as numbers and stills (their rules are read from them)
- **Cost, time:** not finished yet; unknown
- **Cannot:** find steps nobody names and no hand shows
- **Joins with:** nothing tried
- **Where a style can be put in:** reader: their rules; editor: step names, numbers, captions

| Agent | Kind | Reads | Gives |
|---|---|---|---|
| Watches the footage | code `pack_see` | raw | seen |
| Eyes on the footage | haiku crew | seen | stills_said |
| Script | code `pack_script` | seen, stills_said | script |
| Reading | haiku | script | marks |
| Coloured script | code `pack_reading` | marks, seen | reading |
| Finds the steps | code `steps_find` | seen | ends |
| Eyes on the earlier videos | sonnet crew | numbers, earlier | signs |
| Reads the person | sonnet | numbers, signs | person |
| Plans the steps and the cut | sonnet | reading, ends, person | thread, plan |
| Cuts | code `raw_cut` | seen, plan | cut |
| Steps, numbers, captions | sonnet | thread, cut, person | added |
| Puts the edit together | code `day_edit` | cut, person, added | edit |
| Draws the stills | code `raw_look` | cut, edit | looked |
| Eyes on the edit | sonnet crew | looked, person, thread, edit | look_check |
| Makes the film | code `raw_film` | cut, edit, look_check | video, places |
| Checks the film | code `raw_check` | places | checked |
| Lays it beside the original | code `day_compare` | places | beside |
| Final judge | sonnet crew | beside, person, checked | verdict |

## Finding the fault (`raw_fault`)
A hand holds the phone, the other points at a machine: the fault first, each attempt with its real waiting, the small thing enlarged beside the whole, attempts counted, the answer late; nearly nothing is added, letters like the person's own.

- **Layers:** captions, label or tag, freeze or magnifier, counter or clock
- **The user gives:** the raw film (minutes long); 5 to 8 of the person's earlier videos as numbers and stills (their rules are read from them)
- **Cost, time:** not finished yet; unknown
- **Cannot:** stay without a question that is answered at the end
- **Joins with:** nothing tried
- **Where a style can be put in:** not looked at

| Agent | Kind | Reads | Gives |
|---|---|---|---|
| Watches the clips | code `raw_see` | raw | seen |
| Eyes on the clips | sonnet crew | seen | stills_said |
| Puts words and pictures together | code `raw_said` | seen, stills_said | all_seen |
| Measures the silences | code `fault_quiet` | seen | quiet |
| Eyes on the earlier videos | sonnet crew | numbers, earlier | signs |
| Reads the person | sonnet | numbers, signs | person |
| Plans the cut | sonnet | all_seen, quiet, person | plan |
| Stills of the kept stretches | code `fault_rows` | seen, plan | rows |
| Eyes for the frame | sonnet crew | rows | middles |
| Cuts | code `fault_cut` | seen, plan, middles | cut |
| Stills with a grid | code `fault_grid` | cut | grid |
| Eyes for small things | sonnet crew | grid | spots |
| Laid-in things | sonnet | spots, cut, plan, person | laid |
| Captions | sonnet | cut, all_seen, person | caps |
| Puts the edit together | code `fault_edit` | cut, person, laid, caps | edit |
| Draws the stills | code `fault_look` | cut, edit | looked |
| Eyes on the edit | sonnet crew | looked, person, edit | look_check |
| Makes the film | code `fault_film` | cut, edit, look_check | video, places |
| Checks the film | code `raw_check` | places | checked |
| Lays it beside the original | code `day_compare` | places | beside |
| Final judge | sonnet crew | beside, person, checked | verdict |

## A day in pieces (`raw_day`)
Clips of one day or trip, talking at arm's length and views between; the wide picture stands in the upper half; under it something lasts through the whole video and GROWS: a route on a map, a strip of stills, a list with ticks; a question at the start, its answer at the end; small captions.

- **Layers:** captions, lasting banner, map, label or tag
- **The user gives:** the raw film (minutes long); 5 to 8 of the person's earlier videos as numbers and stills (their rules are read from them)
- **Cost, time:** over 1,070 credits; the run stopped at a fault near its end; over 35 min
- **Cannot:** be quick: 18 agents
- **Joins with:** its Laid-in things agent is the part laid_things
- **Where a style can be put in:** reader: their rules and look; lower_maker: what grows below; layer: what is laid in; captioner: captions

| Agent | Kind | Reads | Gives |
|---|---|---|---|
| Watches the clips | code `raw_see` | raw | seen |
| Eyes on the clips | sonnet crew | seen | stills_said |
| Puts words and pictures together | code `raw_said` | seen, stills_said | all_seen |
| Eyes on the earlier videos | sonnet crew | numbers, earlier | signs |
| Reads the person | sonnet | numbers, signs | person |
| Plans the thread | sonnet | all_seen, person | thread |
| Cutter | sonnet | all_seen, thread | plan |
| Cuts | code `raw_cut` | seen, plan | cut |
| Lower part | sonnet | thread, cut, person | lower |
| Laid-in things | sonnet | thread, cut, person, lower | laid |
| Captions | sonnet | cut, plan, person | caps |
| Puts the edit together | code `day_edit` | cut, person, lower, laid, caps | edit |
| Draws the stills | code `raw_look` | cut, edit | looked |
| Eyes on the edit | sonnet crew | looked, person, edit | look_check |
| Makes the film | code `raw_film` | cut, edit, look_check | video, places |
| Checks the film | code `raw_check` | places | checked |
| Lays it beside the original | code `day_compare` | places | beside |
| Final judge | sonnet crew | beside, person, checked | verdict |

## Just watch (`raw_watch`)
An animal, water, a road, a machine: few long pictures in an order, the place's own sound, nobody speaks; a name at the start and a few short WRITTEN lines or a counter or a date stamp in the person's own letters.

- **Layers:** written line nobody says, title, counter or clock
- **The user gives:** the raw film; one line who or what it is about; the person's file (rules, written voice, limits, letters and colours)
- **Cost, time:** 826 credits; about 5 min of work
- **Cannot:** follow spoken words; draw colour emoji or stickers; lay a written line over a join (a line stands inside ONE piece, 1.6 s or longer). Its text asks for 3 to 5 long pieces: that is a habit, a rule can change it; the code cuts pieces of any length down to the limit in the person's file
- **Joins with:** nothing tried
- **Where a style can be put in:** chooser: how many pieces, how long; editor: written lines, title, joins; person (given): letters, colours, boxes, limits: read by code from the skin

| Agent | Kind | Reads | Gives |
|---|---|---|---|
| Looks at the film | code `watch_see` | raw | stills |
| Eyes | haiku crew | stills, about | lines_seen |
| Names the stretches | code `watch_said` | stills, lines_seen | stretches |
| Chooser | sonnet | stretches, person, about | chosen |
| Looks closer | code `watch_close` | stills, chosen | fine |
| Eyes on the edges | sonnet crew | fine, about | edges |
| Editor | sonnet | chosen, edges, stretches, person | edit |
| Draws the stills | code `watch_look` | stills, person, edit | looked |
| Eyes on the edit | sonnet crew | looked, edit, person | remarks |
| Makes the film | code `watch_film` | stills, person, edit, remarks | video, places |
| Last judge | sonnet crew | places, person | verdict |

## Do as my body does (`raw_body`)
Somebody shows one move with the whole body or both hands on a string: the whole wide picture, the move never cut inside, its name, a thin timer while a position is held, the easy and the hard way one above the other.

- **Layers:** title, counter or clock, captions
- **The user gives:** the raw film; one line what it is about; the person's file
- **Cost, time:** not finished yet; unknown
- **Cannot:** shorten or speed up a move
- **Joins with:** nothing tried
- **Where a style can be put in:** editor: what is laid on it

| Agent | Kind | Reads | Gives |
|---|---|---|---|
| Looks at the film | code `watch_see` | raw | stills |
| Eyes | haiku crew | stills, about | lines_seen |
| Names the stretches | code `watch_said` | stills, lines_seen | stretches |
| Chooser | sonnet | stretches, person, about | chosen |
| Looks closer | code `watch_close` | stills, chosen | fine |
| Eyes on the edges | sonnet crew | fine, about | edges |
| Editor | sonnet | chosen, edges, stretches, person | edit |
| Draws the stills | code `watch_look` | stills, person, edit | looked |
| Eyes on the edit | sonnet crew | looked, edit, person | remarks |
| Makes the film | code `watch_film` | stills, person, edit, remarks | video, places |
| Last judge | sonnet crew | places, person | verdict |

# The parts

## Words in a few places (`words_part`)
In 2 to 4 places of a finished film the narrator's words take the whole picture for 1 to 5 seconds, huge, on a plain ground: a question, a turn, the ending; the words of a whole spoken sentence build up one after another on a ground of another colour than the charts, and act. A single label or title set large is not this part. Between them the main picture goes on.

- **Agents:** measure, alloc, ground, wordsmith, lay, wordeyes, joiner, last, taken from `words as a part`
- **Needs:** film: the finished main film; seconds: the second of every word; script: the script; plan: a text that says what the picture shows when
- **Fits:** data: proven in 1 run; explainer: on paper; map: on paper; talk_cut: on paper
- **Cost:** about 200 credits

## Your sounds (`sound_part`)
A sound where something lands, a piece of music under the voice. The app makes no sound: it writes a list of wanted sounds and lays in the files the USER gives.

- **Agents:** sound, mixer, taken from `words as a part`
- **Needs:** hits: what strikes when (from the Words part); film: the finished film
- **Fits:** data: proven, behind the Words part
- **Cost:** about 30 credits

## Laid-in things (`laid_things`)
Something laid on or over filmed footage on a spoken word: a number, a sum, bars, a list, a label that stays on a thing, a ring, a small map, a drawing, another clip or a still over the voice.

- **Agents:** layer, taken from `raw_day`
- **Needs:** cut: a cut film with word seconds; person: the person's rules
- **Fits:** raw_day: inside it, proven; raw_steps: near: the same kit
- **Cost:** 70 to 110 credits

## What grows below (`lower_part`)
One thing under or over the picture that stays from the first to the last second and grows: route, strip of stills, list with ticks, steps.

- **Agents:** lower_maker, taken from `raw_day`
- **Needs:** thread: the question and its beats; cut: a cut film
- **Fits:** raw_day: inside it; raw_steps: its own form
- **Cost:** about 100 to 170 credits

## Your other clips over the voice (`cutaways`)
While the person goes on talking, other FILMED pictures of theirs fill the screen for one to five seconds, each on the words it belongs to; the talk's picture comes back between. A few or most of the video. The user gives the clips; nothing is bought or made.

- **Agents:** clips_look, clip_eyes, picker, taken from `new`
- **Needs:** cut: a cut film of the raw line; clips: the user's other clips
- **Fits:** raw_pack: wired and run once, together with own_surface
- **Cost:** about 60 credits

## Subtitles and signs like in the shown video (`own_surface`)
The subtitles in the letters, colours, box, size and place of the shown video, or none at all; and up to four fixed signs (a title, a box with the course name) that stay as long as wanted. Takes the place of the plain subtitles.

- **Agents:** surface, taken from `new`
- **Needs:** cut: a cut film of the raw line
- **Fits:** raw_pack: wired and run once: takes the place of its agent subtitles
- **Cost:** nothing: code

## Reads the person (`person_reader`)
Nothing on screen: turns earlier videos into rules (always, never, prefers), limits and a look that code can read.

- **Agents:** signs_eyes, reader, taken from `raw_day`
- **Needs:** earlier: sheets of stills; numbers: measures
- **Fits:** raw_day: inside it; raw_explains: its own form; raw_steps: its own form
- **Cost:** about 250 credits

## Reads the script (`script_reading`)
Nothing on screen: marks every spoken sentence as talk, already shown, wants a picture, or aside.

- **Agents:** eyes, pieces, reader, colours, taken from `raw_pack`
- **Needs:** seen: what is in the footage
- **Fits:** raw_pack: inside it; raw_explains: inside it; raw_steps: inside it
- **Cost:** about 20 credits

# On paper only (no tools, never run)

- documentary: archive pictures and a narrator
- product ad: generated pictures of a product
- marketing campaign: one product in many short forms
- faceless stock short: bought or free clips under a narrator
- gameplay highlights: best moments of a recording on the beat of a song
- cooking short: a recipe filmed shot by shot
- product review: a person's test of a thing, cut from script and clips
