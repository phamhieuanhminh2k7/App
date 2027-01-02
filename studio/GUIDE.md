# The film studio
A film is one plain text file, `film.txt`. You write who stands where, what each does at which second, and where the camera stands. You only pick names. No code, no game, no drawing. Seconds are those of the voice. Everything goes through the tool `studio`. Distances are in blocks (a man is 1.85 high). x grows to the east (right on a map), z grows to the south. `n` is -z.

## The process (like a real film: cheap changes first)
1. **Plan**: group the shots into scenes (one place, one hour, who stands where). Several shots share a scene and its staging. Write the whole `film.txt` in one go, all shots from 0 to the end, without gaps.
2. **Grey draft**: `do: look, draft: true` gives one sheet with 3 stills of each shot and the faults found by code. Look at it once. Who is where? Does every shot show what its words say? Repair all in one go.
3. **Real pictures**: `do: look` (the same sheet in colour), repair, and look again only at the shots you changed (`shots: "3,4"`).
4. **Film**: `do: draft` makes the grey film draft.mp4 (1 minute), `do: film` the real one, film.mp4, 1080x1920, 60 a second, with the voice (about 4 minutes for 90 s). After a change only the changed shots are filmed again.
5. `do: log` writes change log.md: every shot, who is seen where, every blow, step, arrow and fall to the hundredth of a second, free strips for the words.
More: `at: "12.3,12.6"` stills at seconds, `each: 5` stills for a shot, `do: still, t: 12.3` one large picture, `do: names` all people, things and movements (long; rarely needed). Every picture costs money each time you go on: whole sheets, not single stills.
All files lie beside film.txt.
- `check` with `all`: every line that cannot be read, in one go, each with what is wrong.

## Lines
```
film title="..." voice="D:/.../voice.wav" words="D:/.../voice_words.txt"
who HENRY = king_henry_v hold=sword_king voice="king henry" says=all
unit archers = english/archer_line_* hold=longbow*4,mallet,hatchet face=calm,grit says=all state=muddy*.3
set field ground=mud size=260 leaves=autumn
  road 0,70 0,-140 wide=5
  woods -95,-150 -48,90 kind=oak,dark
scene speech set=field light=morning breath=yes
  crowd archers 800 in -34,6 34,40 facing=n ; weapon_up,bow_up,roar @46.5 wave=30
  HENRY: at 0,0 facing s ; look WILL
  shot 5 17.3-24.6
    cam waist of HENRY front-right low 50mm
    push .6
    HENRY: face shame ; sink_head @18.4 ; face firm @20.6
```
`#` begins a remark. In a scene without a shot: what holds for the whole scene. In a shot: what happens in it (same staging, it goes on in the next shot of the scene). Mouths move by themselves from the list of words: `voice=` is the speaker's name there, `says=all` joins in words of ALL. Who speaks without a movement of his own gestures by himself.

**who / unit**: `NAME = figure` (`set/figure`, part of a set's name is enough; `*` takes many and mixes their heads). `hold=` right hand, `left=` left hand, `*4` = four times as often. `state=muddy`.
**What somebody does**, `;` between, in order:
- `at x,z facing s|NAME|x,z` (sets him there), `walk_b to x,z 9.4-11`, `run by 0,-3`, `to A B C` a way with bends, `facing X` keeps him turned so.
- a movement by name: `accuse @10.9` (its blow or stamp falls on 10.9), `line_push 60-62` (as long as that), or at once. `x=1.3` faster.
- `face NAME`, `look NAME|x,z|camera|away`, `turn to NAME`, `hold THING` / `hold nothing` (bows lie in the left hand; who takes an axe, mallet or lance lets his bow fall), `state muddy`, `off cap`, `wear cap`, `visor up`, `ride horse_small_grey`, `climb_down @t` (off the horse, which stays standing), `unhorsed @t` (knocked backwards out of the saddle; the horse gallops on without him, `away=x,z` where to; with a man on foot who thrusts: `pole_thrust` of his at the same second, he 2 to 2.5 blocks before the horse's head), `carry hold_level`, `idle MOVEMENT` (how he stands when nothing else is said), all with `@second` if not at the shot's beginning. What has no second holds from the first picture of the shot. A movement that goes on (kneel, sit, stand) lasts until the next one. `throw_down @t`, `drop @t` and `hold nothing @t`: the weapon falls and stays lying. `off cap` / `wear cap` is any headgear, hoods too. French faces: `visor up`. Without a voice file the mouths move only with speaking and roaring movements.
**Two together**: `duel A B KIND @second`: blow and answer on the same frame, distance measured. B should stand within 1.5 to 2.5 blocks, both in place .6 s before the blow; the raised weapon hangs a moment before it falls, so film the blow from .4 s before it. Times are those of the blow or touch. Kinds: caught parried beaten_off staggered to_knee (B stays up) | thrown struck_down cut_down swept toppled rammed tackled kicked (B falls) | shoved (A pushes B aside, B stays up) | grabbed (A seizes B from behind) pulled_up hood held hand comforted.
  hood: A takes his own hood off and puts it on B (give B `off cap` first). held: A kneels, both hands on the shoulders of B who stands. hand: standing, a hand on his shoulder. If B lies on the ground, hand, held and comforted let A kneel beside him and B stays lying; place A .9 blocks beside his chest.
**Many**:
- `crowd UNIT 800 in x,z x,z facing=n doing=stand,stand_b face=.. ; roar,weapon_up @46.5 wave=30 ; move 0,-20 50-56 with=run_kk face=scream ; do pole_ready @58` (wave = blocks a second the movement runs through them; `every=.9` instead of the number 800: blocks between two men; behind a movement only wave= from= late= face= with=; mix what they do: `doing=on_one_knee,stand,sit_floor`; `hold=nothing`; `says=none`). The camera finds it by its unit's name or `as=NAME`.
- an army that breaks: `flee @76` behind a crowd, `flee FRENCH @76` behind a fight or press. One turns and runs, those near him follow, then all; they throw their weapons away, some fall, the winners cheer. `from=x,z` who is first, `over=2.2` seconds until the last one runs, `flee n @76` where to, `fall=.05`. `speed=1.3` faster. With a crowd behind the front line, let that crowd run about half a second BEFORE the front, or the front runs into men who still stand; open ground appears after 2 to 3 seconds. Show the first man near the lens (a named man or the crowd's near edge), then the whole field.
- an army on the march: `column UNIT 600 along 0,60 0,0 8,-60 wide=4 head=40 with=walk_b,limp carry=hold_shoulder` (head = how many blocks along the way its first man is at the scene's beginning; a named man may walk in it with `walk_b`, 1.5 blocks a second like the column, room is made round him; put `fallen` beside its way, not on it)
- `row UNIT from x,z to x,z every=1`, `horsemen UNIT 60 in .. ; move 0,44 57-62 with=ride_lance` (ride_gallop, or ride_lance with the weapon levelled; about 8 blocks a second; they part round a named man on foot). Men on foot in their way: `crowd TURKS 700 in .. ; ridden_down RIDERS stand=.5` (half of them stand until the horse throws them, the others run first and are caught or not); `as=NAME` names the riders
- `fight A vs B 200 in x,z x,z facing=n winning=.6 deadly=1` (pairs everywhere: blows, parries, falls, new men run in; facing = where A looks)
- `press A vs B from x,z to x,z ranks=6 facing=n ; meet @70 from=12 ; push 3 72.4-75.4` (two walls of men shove; `meet`: they stand 12 blocks apart, run at each other and crash at second 70)
- `volley 900 from x,z x,z to x,z x,z @56.6 high=15 flight=2.1`; who it strikes: behind the crowd under it `; fall 90 @57.5-59` (90 of them, one after the other, an arrow in them), `fallen UNIT 100 in x,z x,z`
- `block NAME x,z size=3x1 y=0 h=2` (blocks by hand; without a known name planks)
- `thing wayside_cross x,z turn=s`, `thing horse_small_grey x,z turn=s led=yes ; move 9,3 21-24`, `stakes x,z x,z facing=n rows=2`, `things arrow 80 in x,z x,z pitch=50`
- `blast|splash|dust x,z @t k=1`, `smoke|fire x,z 3-9`, `gas x,z x,z h=3 k=1 colour=green ; move 0,14 20-26` (one cloud that lies on a field, as high as a man and a half, and crawls; k=.4 thin, 2 thick; colours green yellow white grey; men who stand in it vanish from the feet up)
Who of the many would hide somebody named after `cam` or in a `duel` of this shot, or stand right before the lens, is left out for the whole shot (`through` at the camera: they stay).
**cam** SIZE `of` WHOM FROM HEIGHT LENS. WHOM: a name, a unit, `A+B` (goes back as far as both need; for a tight pair take `from` along the line between them, or `over` from 1.4 blocks apart on; two who touch each other are best seen from the side, or one face alone: `close of TOM front-left`), a place `3,-20`, a crowd with `as=NAME`.
- sizes: eyes face close chest waist knees full group wide mass horizon (0.6 to 90 blocks high), or `view=5`
- **`cam auto SIZE of NAME from SIDE LENS`** and then `studio aim`: code tries about a hundred places round them and writes the best one into film.txt (the speaker's face free, lit and whole, the army filling the picture, no wall between, another side than the shot before), and sets the scene's sun for it. `aim` with `all` takes every shot; a `cam` without auto stays as it is
- from: front front-right right back-right back .. (as he looks), `from n|ne|..`, `from NAME`, `over NAME` (past his shoulder; `mirror` the other one), `turn=15` degrees more
- height: ground knee low eye high tower sky top, or `h=2.5` (fixed heights: `high` on a close size looks straight down on the head; take eye or h=). Lenses 18mm to 200mm: long = flat, crowds pile up; short = deep, near things grow.
- `at=64.5`: set up for how they stand at that second (one when he stands upright) (default: the shot's beginning). It turns with the one it films; `follow` goes along; `still` does neither.
- then in lines of their own: `to SIZE of .. 4-9` (flies to a second pick), `push .8` (1 = a quarter of the way nearer; for mass and horizon .2), `pull 1`, `rise 6` and `slide 2` (blocks), `orbit 40` (degrees), `drift` (held by hand), each with `a-b` if not the whole shot; `shake .6 @66` on a hard hit.
**sign** `sign "AGINCOURT, FRANCE|25 OCTOBER 1415" 4.2-8 size=big y=.12` (block letters in a dark box over the picture; sizes small middle big huge; `box=red|blue|gold|green|white` colours the line round it, so each side of a war can have its own, `box=none` takes it away). One sign at a time; about 1.5 s and .3 s more for each word
**set** (stakes, things, puddles x,z x,z much=.1 and furrows x,z x,z along=x belong here, not in a scene; `thing` goes in both): ground= mud field grass dry sand snow rock ash street. Parts: road puddles furrows woods(kind=oak,dark,birch,spruce,dead thick=.05) tree hill slope ridge trench ditch river craters rocks hedge fence wall(h= of= broken=) wire house(size=7x6 h=4 door=s kind=cottage|stone|brick|farm|white|sand|log ruined=.5) block mark(NAME x,z) thing stakes. Size 260 reaches to the horizon.
**scene**: set= light= dawn morning noon golden dusk night grey storm smoke, `sun=120,12` (degrees from north over east, height), `breath=yes`, `weather=rain|snow`. Real pictures have sun, long shadows, haze, clouds and shine by themselves; you only pick the hour and where the sun stands. From `tower`, `sky` or `top` keep the low sun beside or behind the camera, or the far ground drowns in haze. A whole army from above: `sky`, not `high`. A head that looks down hides its face from eye height: take `h=1.1` or `low`. A road has puddles that mirror (`puddles=0` takes them away). A low sun behind people (camera looks towards it) gives rays and dark outlines; a sun beside or behind the camera lights the faces. Faces that must be read: sun 30 to 100 degrees beside the camera's line.

**people**: a project's own people first. Soldiers of 37 armies from the Romans to today stand ready in the wardrobe: `roman_legionary/* hold=pilum left=scutum`, `ww1_german/* hold=rifle_mauser`. `do: people, words: list` names all, with weapons, guns, tanks, flags, horses; `words: make order.txt` makes new men and units by picking (the list shows how).

## Movements (speed in blocks a second: take the one that fits the way and the time)
- go: walk .6, walk_slow .8, march .8, wade .6, walk_sad .6, limp .9, walk_stern 1.5, walk_b 1.5, sprint 1.9, run 2.6, run_b 3, run_c 3, run_kk 3.5, jog 4.4, crawl, sneak, carry, push, drag
- stand: stand stand_b stand_c stand_d afraid look_around head_down clench sit_floor sit_back on_one_knee stand_over
- speak: speak_low speak_loud speak_sword talk quarrel argue direct | accuse fist_on_chest open_arms sword_point sword_raise hand_on_shoulder
- roar: roar weapon_up bow_up pole_up cheer cheer_c | sink_head lift_head touch_head hood_off turn_round throw_down pick_up
- ready: sword_ready axe_ready pole_ready pole_brace bow_ready rifle_aim
- strike: sword_blow sword_cut sword_back sword_thrust strike_big chop slash | axe_blow axe_swing axe_sweep chop_2h slash_2h spin_2h hew | pole_thrust pole_thrust_high | punch kick throw shield_ram shoulder_ram tackle
- guard: sword_catch sword_beat axe_catch pole_beat block duck shelter | shield_wall shield_roof shield_run
- shoot: bow_shoot bow_volley rifle_fire rifle_load pistol_shoot
- hit and fall: staggers: hit_a hit_b hit_head stagger to_one_knee | falls: thrown_back die_back die_b die_c fall_face fall_back fall_slip stumble topple swept | lie_back lie_belly lie_side lie_calm | get_up get_up_back get_up_fast
- near each other: kneel_beside hold_shoulders reach_down grab_from_behind give_hood both_hands | line_push hold_back push_low push_heavy
- work: hammer_down dig kneel_work climb_down unhorsed ride ride_gallop ride_lance
Faces: calm grit afraid amazed listening eyes_down scream shut; named people also firm shame soft sad bitter almost_smile sad_scream panic proud_scream exhausted (the mouth opens by itself when they speak).
The three shield movements need `left=hoplite_shield` or another shield: wall = he stands behind it with the spear over its edge, roof = over his head against arrows, run = he runs behind it, 3.6 blocks a second.

## What makes it look like a film
- Each shot has one thing to see. Ask: who wants what, what changes, what must be felt. The first frame of a shot already shows it, the action begins at once.
- Change size between two shots by more than one step, or the side by more than 30 degrees. After a close face comes the mass, after the mass one man.
- Keep the two sides of a battle on their sides of the picture (camera always on the same side of the line between them).
- Upright picture: use height and depth. Something near the lens, the men behind, the banners and the sky above. Seen along the ranks or from a slope, 800 men look like thousands; `horizon` with 2000 to 4000 men shows them all.
- A fight is believed when a near pair does one clear blow (`duel`) in front of a `fight` or `press` that fills the rest. Cut on the blow. Low camera, 24 to 35mm, `shake` on the hit.
- Faces in the upper half. The strip from 55 to 66 % of the height belongs to the subtitles: no face, no blow there.
- Move the camera for a reason: push for a feeling, rise to reveal, follow one who runs. Otherwise it stands.
- Shots of 1 to 2.5 s in the fight, 2.5 to 6 s in speech; hold the picture when something is felt.
