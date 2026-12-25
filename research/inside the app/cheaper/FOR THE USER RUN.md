# For lead 1: the Planner and the Set builder for less (25 December, 13:10)

Measured on a copy of your videos: videos 1 and 2 filled the store, video 3 ("Buckets") was made again. No game, no stills: nobody has SEEN a cheap plan or a cheap place built.

## What the cheap way failed in your code checks, and what was done
**Planner (video 2: 20 credits against 201; 19 faults).** Three causes, all mended in `engine/flow_grow.py`:
1. The small worker worked out the picture numbers itself: 10 cuts lay in the middle of a word. Now it only says which words a shot has; code looks up every number in the voice's seconds, also inside "at picture N, on "word"".
2. It called a place `ice-run`; your check reads names without a hyphen, so 8 shots had no place. Code makes it `ice_run`.
3. The small fixer answered "nothing" to the list of faults, twice. It cannot any more.
The same cheap plan had 3 faults after that, without a new call (two shots too long, no shot through his eyes).

**Set builder (video 2: 4 credits against 215).** It failed nothing in your code check, in any run. What was said against it was taste: a valley too dark, plain mountains.

## Video 3 again (runs/mc video 3, first.txt; runs/mc video 3.jsonl)
| Who | Planner: credits | your checks | notes of the judge* | Set builder: credits | your checks | notes* |
|---|---|---|---|---|---|---|
| Sonnet, as you ran it | 184 | 0 | 1 | 187 | 0 | 0 |
| cheap, first time | 20 | 0 | 3 | 8 | 0 | 2 |
| cheap, second time | 36 | 0 | 3 | 10 | 0 | 1 |
| cheap, third time | 40 | 0 | 3 | - | - | - |
| cheap, Sonnet above reads the work | 56 | 1 | 2 | 23 | 0 | 0 |
| Sonnet in one call, no tools, no thinking | 113 | 1, now 0 by code | 0 | 112 | 0 | 0 |
*A Sonnet that knows only the store and reads the text; it writes notes on about half of all good work. One to three runs a box: a direction, no proof. The prices of Sonnet hold the later adjusting too (Planner 123 + 61, Set builder 96 + 91), the cheap ones only the first making.

**The Planner cannot go over yet.** The numbers are solved, the ideas are not: in all four cheap plans of video 3 the elephant and the car were a label on something else, a minecart or a stack of blocks, instead of the thing itself, where Sonnet had them built. That is no number, so code cannot put it right.
**The Set builder cannot go over either** (looked at on 25 December, 15:55; `pictures/places 2.png`, `3.png`, `4.png`: built in the game, same cameras). Flat ground is as good as Sonnet's or nearly: meadow, yard, the mine with its hole. Rock is not: cliffs and mountains are smooth slabs, planks or a pyramid. And in video 4 the thing the video is about is wrong: the hillside that has to be sliced open is a closed wall with one small hole, the boring machine a flat plate or a box on two legs. Your code checks passed all of it. Leave it on Sonnet.

## What you have already, without switching anything on
In videos 2 and 3 your Planner was sent back by code for ONE fault each time, "the last third of the shots is not shorter than the first": 69 and 61 credits. Code now cuts the longest late shot on the second thing that happens in it. On two plans with that fault it cured one and not the other (there too little happened in the late shots). Where it works, a plan costs about 120 to 130 instead of 184 to 201. It works for Sonnet too, from the next start of your app (`flow_work.py`, one line before the check).

## How to switch the store on for "Minecraft Short"
It is off there now and knows only video 1 of four agents. Start your app anew first (it has to load today's code), then:
```
call("/flow/grow", {"name": "Minecraft Short", "do": "on", "set": {"agents": ["writer", "speaker", "planner", "set_builder", "animator", "fx_maker", "subtitles", "music_chooser"], "shadows": ["music_chooser"], "yards": 1}})
call("/flow/grow", {"do": "now", "video": "projects/what_your_inventory_really_weighs"})
call("/flow/grow", {"do": "now", "video": "projects/the_fastest_thing_is_a_rowing_boat"})
call("/flow/grow", {"do": "now", "video": "projects/buckets_are_the_strongest_item"})
```
One after the other, oldest first; a video that is not finished is passed over. Every agent then reads its last approved works and the rules from the notes; only the Music chooser gets a shadow (it is the one where nothing was found; about 20 credits a video). In my test road first versions got dearer with the store and notes got fewer; watch whether that holds for the Animator, whose works are long (three works of about 20,000 letters are cut to what fits in 14,000).
To see it: `GET /flow/grow?name=Minecraft Short`; the store as text: `GET /flow/grow/store?name=Minecraft Short`. To send one agent over by hand: `call("/flow/grow", {"name": "Minecraft Short", "do": "cheap", "step": "music_chooser.0"})`; back: the same with `"sonnet"`. A note of the user on its work brings it back by itself.

## Eyes for a shadow: built
`flow_grow.stills_of()` films somebody's OTHER places or shots as stills, in `flow/grow/<name>/` and on ground of its own; your video's places, stills and logs are not touched. With `"eyes": true` among the settings a shadow of the Set builder or the Animator is judged by a Haiku watcher from these stills (that watcher has only run with played workers; I looked myself). It needs a running game, and time: 1 to 3 minutes a place on this PC today. Leave it off while you film.
**Effects** (`pictures/effects 3.png`, `effects 4.png`: on your filmed pictures): the cheap ones pass your checks now, 23 and 36 credits against 288 in video 3. Still weaker: jokes are missing ("NO GLOVE", "THIS GUY"), "? KG" stands under a block that already says 2.6 t, "1 DAY LATER" lies across the door's beam, BOING over his hand. They were made without seeing your stills (a fault of mine, repaired since, not run again).
**Animator** (`pictures/shots 2, cheap animator.png`: 3 of the 24 cheap shots of video 2 beside yours): shot 3 (through his eyes) and shot 20 (the wall of 81 ice) are close to yours, without the flying ice and the streaks of speed. Shot 9 (the iron suit) is broken: the camera looks under the edge of the ground, he is small, wears no suit that one can read, and has left the picture at the end. At 98 credits against 2,448 it is worth another try shot by shot; as a whole it cannot go over.
