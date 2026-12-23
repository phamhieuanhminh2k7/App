# THE FIRST MINECRAFT VIDEO MADE COMPLETELY BY THE APP'S OWN WORKFLOW (23 December 2026): six agents, all Sonnet 5.6, three of them crews, and four code
# tools (engine/flow_tools_mc.py). It starts a TEST COPY of the app (engine/app.py) with its own skills folder, its own note and its own port, as
# research/three kinds/animation 2d/work/run_in_app_2.py does. No gates. This costs credits. The film game (mc-film\mod) has to be running.
# usage (from the app's folder): python "research/minecraft film/app run/run_in_app.py"            the copy + the skill + a video + the run, followed to its end
#   beside it, while it works:   ... state | call <path> ['<json>'] | stop
#   again:                       ... go_on     starts the copy again and goes on with the last video (after a break)
#   without a model:             ... skill     only writes the skill and flow.json (the workflow as data), and says whether the engine accepts it
import os, re, sys, json, time, subprocess, urllib.request, urllib.parse, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); T, PORT = os.environ.get("MC_RUN_HOME") or os.path.join(APP, "cache", "mc app run", "app"), 8773
note = os.path.join(T, "state", "app.json"); LOG = os.path.join(T, "run log.txt"); LAST = os.path.join(T, "video.txt"); N = "Minecraft Short"
os.makedirs(os.path.dirname(note), exist_ok=True); os.environ.pop("FLOW_STAND_IN", None)
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), APP_NOTE=note, PROJECTS_HOME=os.path.join(APP, "projects"), LEARN_WAIT="999999"); sys.path[:0] = [os.path.join(APP, "engine")]; sys.stdout.reconfigure(encoding="utf-8")
read = lambda *p: open(os.path.join(APP, *p), encoding="utf-8").read()

# ---------- what is given for this video ----------
TIMING = json.load(open(os.path.join(HERE, "..", "remake", "timing.json"), encoding="utf-8"))
SCRIPT = "\n".join(b["words"] for b in TIMING["beats"])
SECONDS = f"The video has {TIMING['frames']} pictures, 30 a second. Every word with the number of the picture on which it begins (word@picture):\n" + "\n".join(
    f"{b['beat']}, pictures {b['first frame']}-{b['last frame']}: " + " ".join(f"{w['word']}@{round(w['start'] * 30) + 1}" for w in TIMING["words"] if w["beat"] == b["beat"]) for b in TIMING["beats"])

# ---------- what the skill minecraft-film knows, for agents that cannot run code ----------
SKILL = read(".claude", "skills", "minecraft-film", "SKILL.md"); LESSONS = "WHAT FIVE EARLIER FILMS OF THIS KIND GOT WRONG\n" + re.search(r"^## 5\..*?\n.*?\n(.*?)(?=^## 6)", SKILL, re.M | re.S)[1].strip()
CHANNEL = """WHAT THE PICTURE OF THIS CHANNEL IS LIKE
- One figure in nearly every shot: grey-white, as tall as a player (1.8 blocks), half a slab for a head, with a face. It is the ruler: every size is shown beside it. It does things and has feelings.
- Every claim is ONE comparison you can see: the thing at its size in the game, then at the size the recipe would really give, both beside the same figure. The size changes on the very word that says it ("this big", "this size").
- A new shot every one to three seconds, cut on a word. Something moves in every shot, and the camera always moves a little. Shots get shorter towards the end.
- Each thing is shown in a place where it belongs, not on an empty flat world.
- After a comparison comes what it means, shown as a joke.
- A measure label (a number with its unit, on the thing) where a size or a count is said.
- At least one shot is seen through the figure's eyes.
- The picture is upright, 720 wide and 1280 high. The subtitles (laid over later by code) take the lines from y = 720 to 830: nothing important lies there, and nobody writes the spoken words into the world."""
SIZES = """MEASURES OF THE GAME (1 block = 1 metre = 16 pixels; a full block = 4096 cubic pixels)
Volume of the things themselves, in cubic pixels: button 6 x 4 x 2 = 48 (0.38 m wide, 0.25 m high); cake 14 x 14 x 8 = 1568 (0.88 m wide, 0.5 m high); boat with its oars 2652 (2.0 m long, 1.25 m wide); shield 336 (1.38 m tall, 0.75 m wide); an axe, pickaxe or shovel about 60 (0.9 m along its handle in the hand); door 2.0 m tall; chest 0.88 m; torch 0.63 m.
What goes in: a block of planks, wood or stone = 4096 = 1 cubic metre; a bucket of milk or water = 1 full block = 1,000 litres; 9 wheat = 1 hay bale = 1 block = about 150 kg; an ingot = 1/9 block; 2 planks make 4 sticks; sugar, egg = next to nothing.
The rule: nothing gets lost in crafting. Times bigger = cube root of (volume that goes in / the thing's own volume). New size = old size x that number."""

PLANNER = """You plan the picture of a short upright video that is filmed inside Minecraft. The words are fixed and spoken by one voice. You get the script and the picture number on which each word begins. Others build the places, write the code of each shot and look at the result; they have only your plan, so be exact and short.

First the sums. For every size the script claims, work out the real size with the rule you are given, step by step, and write the sum down. A wrong size is the worst fault this video can have.

Then the places: 3 to 5, each where its things belong, used again for several shots. All of a shot happens near the middle of its place.

Then the shots: 26 to 34, without a hole, each beginning on the first picture of a word (or up to 2 before it), 20 to 70 pictures long, getting shorter towards the end. For each shot:
- One thing to see, and one thing that HAPPENS, on the picture number of the word that says it. "This big", "this size" and every number are answered by the picture on that very word. A number that counts up reaches its end on its word.
- The figure is in nearly every shot and acts: it carries, chops, pushes, jumps back, looks up, is thrown over, sits, shrugs. Say its feeling.
- Fill the upright picture: stack things in height or depth, put the camera low and near. Two things side by side on the ground leave the picture empty; put one before the other, or the small thing in the figure's hand and the big one behind it.
- Everything is made from blocks of the game, items, and the ready things: figure, button, cake, boat, shield, tools, cows and other animals, labels, a measure line, splinters, dust. No crafting screen, no moving water, no other people's faces.
- Every size is shown twice: the game's size and the real one, beside the same figure. After it comes the joke of what it means.

Answer form, exactly these headings:
## Sizes
- thing: game size; what goes in; the sum; times bigger; the real size in metres (this is the size to build)
## Places
- name: (one small word, then a colon) what stands there, what is in the background, the light (noon, afternoon, sunset or night)
## Shot 1 | 1-50 | place: name
Words: the words of these pictures
Seen: who and what is there, how big (metres, or times the game's size), what stands in front of what
Happens: at picture N, on the word "...": what changes; the figure's feeling
Camera: near or far, low or high, from which side, how it moves; or: through his eyes
Label: the label's words and from which picture, or none
## Shot 2 | 51-80 | place: name
..."""

JUDGE = """You check the plan of a short Minecraft video before anything is built. You did not make it. You see no pictures, only the plan.

1. Work out every size again from the measures and the script, by yourself, and compare: the volume that goes in, the cube root, the new size. Counts too.
2. Every claim of the script: is it shown as one comparison beside the figure, at the game's size and at the real size, and does the change fall on the picture number of the word that says it? "This big", "this large", "this size" have to be answered by the picture on that word.
3. The rules of the channel and the list of earlier mistakes: go through them one by one.
4. Can a stranger understand each shot in one second, with the sound off?

Send back only what makes the video wrong or weak: a wrong sum, a claim without its picture, a change on the wrong word, a shot in which nothing happens, a rule that is broken. At most eight faults, the worst first. Say for each which shot, and exactly what to write instead. Taste is not a fault. If the plan holds, give an empty list."""

SETS = """You build the places of a short video inside Minecraft, as small Python functions. You cannot see the result; the plan says what each place is, and a card says what you can call.

- One function for each place of the plan's list, with exactly its name: def place_yard(p): ... for "yard".
- The camera always stands on the near side (z below 0) and looks away from itself (toward greater z). The action happens in the middle, about x -4 to 4 and z -2 to 5: keep that ground free and flat, and everything between z = -20 and z = -2 too, or it stands before the camera.
- What makes the place recognisable stands behind the action, between z = 6 and z = 14, large enough to be seen: the picture is upright, so height counts more than width. Leave no empty horizon: hills and trees behind, or walls.
- A picture shows only about 4 to 10 blocks of width. A few clear things are better than many small ones.
- Inside: a floor, a back wall and two side walls at least 11 wide, open toward the camera, 5 high or more; with lanterns.
- Real blocks with their exact names in the game (Java 26).

Answer with one Python block with all functions, and after it for each place one line: what stands where, with its coordinates (the writers of the shots need them)."""
SETS_CARD = """THE CARD FOR PLACES
Coordinates: x to the RIGHT of the picture, y up (y = 0 stands on the ground, y = -1 is the ground's own top layer), z AWAY from the camera. 0, 0, 0 is the middle. A block at x, y, z has its middle there. x and z go from -58 to 58. The place is an empty flat meadow before your function runs. Whole numbers only.
Directions in block states: facing=north looks at the camera, south looks away, west to the picture's right, east to its left.
p.ground(block="grass_block", hills=12, trees=["oak", "birch"], flat=24, biome="plains")   call it first outside: the ground, hills round it that begin `flat` blocks from the middle (hills = their height, 0 = none), a wood on them. trees also: spruce, cherry, dark_oak, acacia. biome also: cherry_grove, desert, snowy_plains ...
p.fill(x1, y1, z1, x2, y2, z2, "block", hollow=False)     a box of blocks, the corners belong to it. "air" takes away
p.block(x, y, z, "furnace[facing=north,lit=true]")
p.house(x, z, width=9, deep=6)          a small wooden house; its front wall stands at z and looks at the camera, x = the middle of its front; about 8 high
p.ready_house("weaponsmith_1", x, z)    a house of the game's villages, its entrance at x, z toward the camera: small_house_1 to small_house_4, medium_house_1, big_house_1, weaponsmith_1, library_1, stable_1
p.tree("oak", x, z)   p.lamp(x, z)   p.path([(0, -14), (0, 8)], width=3, block="dirt_path")
p.water(x, z, rx, rz, deep=2)           a pond with a sand edge, rx and rz its half sizes; its surface lies just under the ground's height
p.room(z=-1, width=11, deep=8, high=5)  a furnished wooden room, open toward the camera, its near edge at z
p.free(x1, z1, x2, z2)                  clears everything above the ground there
Loops, sums and variables of Python work; import does not. Example:
def place_yard(p):
    p.ground(hills=14, trees=["oak", "birch"])
    p.house(0, 9, 11, 7)
    p.path([(0, -14), (0, 8)], 3)
    for x in (-7, 7): p.lamp(x, 7)
    p.fill(5, 0, 7, 7, 1, 7, "hay_block")
Known traps: a fence or glass pane needs its sides, like oak_fence[east=true,west=true]. Crops stand on farmland[moisture=7]: wheat[age=7]. Lanterns that hang: lantern[hanging=true]. Doors are two blocks: oak_door[half=lower,facing=south] and half=upper above it. Tall grass and flowers near the camera hide the picture. Grey on grey vanishes. Walls that look to the side are dark; what looks at the camera is lit."""

SEESETS = """You look at one place that was built in Minecraft for an upright video. You get one sheet with three pictures: 1 from the front and far, 2 from the front near the ground, 3 from above. The figure in the middle is 1.8 blocks tall. In the video the camera stands on the near side and looks at the middle; people and things act there.

Send it back to the Set builder only for what a viewer would notice:
- the red card: the code did not run (give its error word for word), or a red line GAME: the game refused a block (give the line);
- the middle or the way of the camera is blocked, or the figure stands inside something;
- the place cannot be recognised as what its name says, is empty, or has a black hole, a floating piece or a bare horizon right behind the middle;
- something is built the wrong way round.
Name the place in "item". Say exactly what to change, with x, y, z when you can. Taste is not a fault. If the place serves, give an empty list and say so in one short sentence."""

WRITER = """You film ONE shot of a short upright video inside Minecraft, as one small Python function. You belong to a crew: each of you has one shot of the plan. The function is called once for every picture of your shot, with f = the number of the picture in the whole video, and says where everything is in that picture. You cannot see the result; a card says what you can call, and the places are given as code with their coordinates.

How to work:
1. Read your shot, the one line of the sizes that belongs to it, and where things stand in its place.
2. Decide where the figure and the things stand, in metres. Write the size as the plan gives it (k = times the game's size).
3. Put the change on its picture number: it BEGINS there and is over within 6 to 10 pictures (pop, fall, ease_out). Before it the viewer must have seen the old state.
4. The camera with s.shoot: put into fit the corners of what matters in this shot at its LARGEST moment, and nothing more. It then fills the picture by itself. The upright picture is 1.8 times as high as wide: when fit is wider than high, the things get small. So bring things nearer together, one behind the other, or above each other, and turn the camera to the side (side=25 to 50).
5. Let the camera move a little all the time (side, up or zoom from one value to another over the whole shot), more only when the plan says so. Never a jump inside the shot.
6. The figure acts all the time: something in its arms, head or legs changes in every shot, and its mood fits.

Check before you answer: is every number on its picture? Is anything standing inside something else (the figure is 0.5 wide and 0.3 deep, 1.8 tall)? Does the thing that is talked about stand between y = 100 and y = 700 of the picture, not under the subtitles (720 to 830)? Is the camera called exactly once in every picture? Does every name appear only once in a picture?

Answer with the function only, in one Python block, named with your shot's number: def shot_07(f, s): ... No words around it."""
WRITER_CARD = """THE CARD FOR SHOTS
Coordinates: x to the RIGHT of the picture, y up from the ground (y = 0), z AWAY from the camera, in metres (= blocks), any fraction. 0, 0, 0 is the middle of the place. Blocks of the place have their middle on whole numbers (a wall of blocks at z = 9 has its near face at z = 8.5). The camera stands on the near side.
Turning: turn = to the picture's right (degrees; its front turns toward the right), tip = its top leans away from the camera (minus = toward it), roll = clockwise.
f is the picture's number in the whole video; use the numbers of the plan. The function only answers for the picture f: it remembers nothing from the picture before. What you do not call in a picture is not there; so a thing that comes at picture 230 is called under "if f >= 230".

TIME (all give one number)
lin(f, a, b) 0 to 1 evenly between the pictures a and b, before 0, after 1 | ss(f, a, b) the same, soft at both ends | ease_out(f, a, b) quick, then slow | pop(f, a, b) 0 before a, jumps a little over 1, then 1: for things that appear or grow | keys(f, (10, 0), (20, 5), (30, 5)) from value to value | mix(u, v, t) between two numbers or two places | fall(f, hit, height=8, n=9) the height above its place of a thing that lands at picture hit | shake(f, at, power=.12) for shake= of the camera at a blow | walk(f) legs and arms of a walk
A size that changes at picture 340 from the game's size to 4.4 times: k = 1 + 3.4 * pop(f, 340, 349)

THINGS (the first word is always a name of its own, in small letters; "at" is the middle of its underside)
s.man(name, at, face=0, ...) the figure. face: where it looks: 0 to the camera, 90 to the picture's right, -90 left, 180 away. More: arm_l, arm_r (degrees forward: 90 straight ahead, 170 up), out_l, out_r (arms sideways), leg_l, leg_r (forward), lean (body forward), nod (head down +, up -), look (head to ITS right), fall (whole body: 85 on its face, -85 on its back), side, sit=True, mood="plain" | "happy" | "shock" | "sad" | "angry", k (size), red=1 (hurt), holds_r / holds_l = "stone_axe", ("oak_planks", 0.5), "shield", "button", "item:bucket", ("stone_axe", 2). Walking: s.man("he", (x, 0, 0), face=90, **walk(f)) and x grows 0.07 a picture. Facing the camera, its right hand is on the picture's LEFT.
s.hand("he", "right") the place of that hand after s.man was called, as (x, y, z)
s.block(name, "oak_planks", at, size=1, turn, tip, roll) any block of the game, also squeezed: size=(1, 0.2, 1) = width, height, depth
s.button(name, at, k=1, on="wall") on="wall": at = the middle of its back on the wall; on="floor": at = under it. k=1 is 0.38 wide, 0.25 high
s.cake(name, at, k=1, squash=1) 0.88 wide, 0.5 high
s.boat(name, at, k=1, turn=0, row=0, oars=True) 2.0 long, 1.25 wide, 0.5 high; turn=0 points away from the camera, turn=90 lies across the picture; row=f*0.3 moves the oars. Sitting in it: s.man at the boat's place + 0.19*k high, sit=True
s.shield(name, mid, k=1, turn, tip, roll) mid = its middle; 0.75 wide, 1.38 tall, its front to the camera
s.tool(name, "stone_axe", grip, k=1, turn, tip, roll) grip = the lower end of its handle, the handle stands upright; 0.9 tall (also iron_axe, stone_pickaxe, iron_sword ...)
s.item(name, "egg", mid, size=0.5, turn) a flat item of the game (sugar, wheat, milk_bucket, iron_ingot, stick ...)
s.mob(name, "cow", at, face=90) an animal that stands still (cow, pig, chicken, villager ...)
s.label(name, "85 BUTTONS", at, px=64, on=1) white letters that always face the camera, px pixels high (50 to 90), on = 0 to 1 (use pop). Short words only, the unit in capitals or as "1.65 m"
s.measure(name, a, b, "1.65 m", on=1, words_at=None) a white line from place a to place b with end marks and its label; keep a and b straight above or beside each other, and in front of the thing; on = lin(f, 340, 348)
s.burst(name, f, at, pos, ["oak_planks"], n=18, speed=.16, size=.13) splinters from pos at picture at | s.ring(name, f, at, pos, "coarse_dirt", wide=2.2) dust along the ground after a heavy landing
s.light("noon") or "afternoon", "sunset", "night" once at the beginning, as the place's line in the plan says

THE CAMERA, exactly once in every picture
s.shoot(fit, side=0, up=8, fov=45, zoom=1, top=110, bottom=1215, shake=(0, 0)) finds its place by itself so that all points of fit are in the picture and fill it, between the lines top and bottom (of 1280). fit = [(x, y, z), ...]: the outermost corners. side = from where: 0 the front, 40 from the right, -40 from the left. up = degrees from above; minus = from below, looking up (large things look larger). zoom=1.3 nearer than fit needs. bottom=700 keeps all of it above the subtitles; the ground then fills the lower part: use it only for small things on a table, with the table below. When fit changes, the camera follows: change it softly, with ss or keys.
s.cam(eye, look, fov=60, shake=(0, 0)) places it by hand, for a shot through his eyes: eye = (x, 1.6, z), look = the point in the middle of the picture. His own hands or tool can be drawn with s.tool / s.block near the eye, and s.man is not called.
Keep the camera in front of the walls of the place; side beyond 60 or -60 often looks into them.

EXAMPLE (pictures 213-271; he chops a block at 235, it bursts, the button lies there)
def shot_06(f, s):
    s.light("noon")
    s.block("table", "crafting_table", (0.3, 0, 1))
    swing = keys(f, (213, 100), (230, 160), (235, 45), (250, 60))
    s.man("he", (-0.75, 0, 0.6), face=55, arm_r=swing, arm_l=swing - 8, lean=keys(f, (230, -8), (235, 22), (250, 4)), nod=15, mood="angry" if f < 236 else "shock", holds_r="iron_axe")
    if f < 236: s.block("planks", "oak_planks", (0.3, 1, 1), turn=8)
    else: s.button("b", (0.3, 1, 1), k=1, on="floor", turn=20)
    s.burst("sp", f, 235, (0.3, 1.5, 1), ["oak_planks", "stripped_oak_log"], n=24)
    s.label("l", "0.38 m", (0.3, 1.75, 0.8), on=pop(f, 244, 251))
    s.shoot([(-1.2, 0, 0.6), (0.9, 2.2, 1)], side=mix(18, 30, lin(f, 213, 271)), up=6, zoom=mix(1, 1.12, ss(f, 213, 271)), shake=shake(f, 235))

KNOWN TRAPS
- Large things (3 to 7 metres) stand BESIDE or BEHIND the figure, never on it; fit then takes the whole of the large thing and the figure stays in the picture as the ruler. Turn the large thing or the camera so that it stands upright in the picture.
- Only what lies in fit is sure to be seen: also a thing that is held, thrown or lands, at its highest place that matters.
- A block's exact name in the game: oak_planks, stripped_oak_log, white_concrete, hay_block, stone, cobblestone, smooth_quartz ... There is no milk block: white_concrete or white_wool stands for milk.
- At most about 300 things in one picture. In a loop give every thing its own name: f"b{i}".
- Only Python's sums, loops, lists, math and what stands on this card. No import, no try, no .format (f"..." works)."""

SEESHOTS = """You look at ONE shot of a short upright Minecraft video, before the whole of it is filmed. You did not make it. The sheet shows six pictures of the shot in their order; the yellow number is the number of the picture in the video, the white word is what the voice says there (it lies where the subtitles will be). Under them stands the plan for this shot, and in red what the code or the game complained of.

First say to yourself what a stranger would see in these six pictures. Then compare with the plan. Send it back to the Shot writer only when a viewer would notice:
- a red card: the code does not run. Give its ERROR line word for word;
- the thing the words speak of is not in the picture, is cut off, is hidden behind something, lies under the white word, or is so small that a phone would not show it (the main thing takes at least a third of the picture's height or width);
- the change is not there, or it is there before its word, or the old and the new size cannot be compared beside the figure;
- the figure stands inside something, looks away from what happens, floats, or is missing although the plan has it;
- a label is cut, covers the thing, or says another number than the plan;
- the picture is empty: more than half of it is only ground, wall or sky;
- the six pictures are nearly the same although something should happen.
You see single pictures, not the movement. Small differences from the plan that work are not faults. At most three faults, the worst first, in one item each.

In "item" write exactly: Shot and its number, like "Shot 7". In "fix" say what to change in plain words, with metres, degrees or picture numbers, for somebody who cannot see the picture: what is where now, and where it should be. Never use the words all, every, each, other, whole, both or rest in item, problem or fix, and name no second shot: your words are sent by code to the writer of the shot they name.
If the shot works, give an empty list."""

SEEFILM = """You are the last pair of eyes on a short silent Minecraft video. You did not make it. You get about fifteen seconds of it as one picture a second: the yellow number is the picture's number, the white word is what is spoken then. Under them stands which picture belongs to which shot. You also get the plan and what code measured in the film. You see single pictures, never the movement: do not judge smoothness.

Look for what only the film as a whole shows, and what is plainly wrong:
- a red card in the film: a shot is missing;
- a size that is not the plan's, or the same thing with two sizes; a claim whose picture does not come on its word;
- neighbouring shots that look the same, so that the cut is not seen; a place that suddenly looks different;
- a picture in which the subject cannot be found, is tiny, cut off or lies under the white word;
- many repeated pictures in one shot (see the measures), when something should move there.
At most five faults, the worst first, one item for each shot. In "item" write exactly: Shot and its number, like "Shot 7". In "fix" say exactly what to change, for somebody who cannot see it. Never use the words all, every, each, other, whole, both or rest in item, problem or fix, and name only one shot in each: your words are sent by code to the writer of the shot they name.
The feedback for the owner: at most two plain sentences on this part of the film."""

def skill():
    def one(id, name, reads, works, gives, text, x, y, kind="one", rule=None, check=None, fixed=(), **k):
        st = {"works": works, "gives": gives, "after": None, **({"check": check} if check else {})}
        return {"id": id, "name": name, "kind": kind, "model": "sonnet", "reads": reads, "steps": [st], "instructions": text, "x": x, "y": y, "breaks": "retry_once", "fixed": [{"name": n, "text": t} for n, t in fixed], **({"crew": {"rule": rule, "size": "", "jobs": []}} if rule else {}), **k}
    def code(id, name, tool, reads, works, gives, x, y): return {"id": id, "name": name, "kind": "tool", "tool": tool, "model": None, "reads": reads, "steps": [{"works": works, "gives": gives, "after": None}], "x": x, "y": y, "breaks": "retry_once"}
    res = lambda id, name, kind, about, x, y, type="made": {"id": id, "name": name, "type": type, "kind": kind, "gate": False, "about": about, "x": x, "y": y}
    know = [("The picture of this channel", CHANNEL), ("Measures and the rule of sizes", SIZES), ("Earlier mistakes (from the skill minecraft-film)", LESSONS)]
    return {"resources": [
        res("script", "Script", "text", "the words of the voice", 0, 100, "variable"), res("seconds", "Seconds of the words", "text", "on which picture every word begins", 0, 320, "variable"),
        res("plan", "Shot plan", "list", "the sizes with their sums, the places, and shot by shot what is seen", 520, 200), res("plan_check", "Remarks on the plan", "list", "faults of the plan", 1040, 60),
        res("places", "Places", "text", "the code that builds each place, and where things stand in it", 1560, 60), res("place_pics", "Pictures of the places", "list", "three pictures of each place", 2080, 60), res("place_check", "Remarks on the places", "list", "faults of the places", 2600, 60),
        res("shots", "Shots", "text", "for every shot the function that films it", 2600, 420), res("stills", "Stills of the shots", "list", "six pictures of every shot", 3120, 420), res("shot_check", "Remarks on the shots", "list", "faults in the stills", 3640, 420),
        res("film", "Filmed pictures", "list", "every picture of the video, and sheets of one a second", 4160, 200), res("film_check", "Remarks on the film", "list", "faults in the film", 4680, 200), res("video", "The video", "video", "silent, with subtitles", 5200, 200)],
        "agents": [
        one("planner", "Planner", ["script", "seconds"], ["work out the real sizes and plan every shot on its words"], ["plan"], PLANNER, 260, 200, check="mc_plan", fixed=know, effort="high"),
        one("plan_judge", "Plan judge", ["script", "seconds", "plan"], ["work out the sizes again and hold the plan against the script and the rules"], ["plan_check"], JUDGE, 780, 60, fixed=know, finds="send_back", back=["planner"], effort="medium"),
        one("set_builder", "Set builder", ["plan", "plan_check"], ["write the function of every place of the plan"], ["places"], SETS, 1300, 60, check="mc_sets", fixed=[("The card for places", SETS_CARD)], effort="medium"),
        code("build", "Builds the places", "mc_places", ["plan", "places"], ["builds the places in the game and takes pictures of them"], ["place_pics"], 1820, 60),
        one("place_judge", "Place judge", ["place_pics"], ["look at the place: does it serve, is it whole?"], ["place_check"], SEESETS, 2340, 60, kind="crew", rule="one subagent per given picture", finds="send_back", back=["set_builder"], effort="low"),
        one("shot_writer", "Shot writer", ["plan", "seconds", "places", "place_check"], ["write the function that films your shot"], ["shots"], WRITER, 2340, 420, kind="crew", rule="one subagent per shot", fixed=[("The card for shots", WRITER_CARD)], effort="medium"),
        code("draft", "Films the stills", "mc_draft", ["plan", "seconds", "place_pics", "shots"], ["runs every shot's code and films six stills of it"], ["stills"], 2860, 420),
        one("shot_judge", "Shot judge", ["stills"], ["look at the stills of your shot and hold them against its plan"], ["shot_check"], SEESHOTS, 3380, 420, kind="crew", rule="one subagent per given picture", finds="send_back", back=["shot_writer"], effort="low"),
        code("shoot", "Films the video", "mc_shoot", ["plan", "seconds", "place_pics", "shots", "shot_check"], ["films every picture of the shots that changed and measures them"], ["film"], 3900, 200),
        one("film_judge", "Film judge", ["plan", "film"], ["look at your part of the film, one picture a second"], ["film_check"], SEEFILM, 4420, 200, kind="crew", rule="one subagent per given picture", finds="send_back", back=["shot_writer"], effort="medium"),
        code("finish", "Joins the video", "mc_finish", ["film", "film_check"], ["joins the pictures and lays the subtitles over them"], ["video"], 4940, 200)]}

# ---------- the copy of the app ----------
def say(*a):
    t = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a); print(t, flush=True)
    with open(LOG, "a", encoding="utf-8") as f: f.write(t + "\n")
def call(path, body=None):
    k = json.load(open(note, encoding="utf-8")); q = urllib.request.Request(k["address"] + path, None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=60) as a: return json.loads(a.read() or b"null")
    except urllib.error.HTTPError as e: raise RuntimeError(f"{path}: {e.code} {e.read().decode('utf-8', 'replace')[:600]}")
def run_of(v): return call("/flow/video?name=" + urllib.parse.quote(v))["run"]
def start():
    app = subprocess.Popen([sys.executable, os.path.join(APP, "engine", "app.py"), "--no-open", "--port", str(PORT)], env={**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "PYTHONIOENCODING": "utf-8"}, cwd=APP, stdout=open(os.path.join(T, "app out.txt"), "a", encoding="utf-8"), stderr=subprocess.STDOUT, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    for _ in range(240):
        time.sleep(0.25)
        try: call("/videos"); return app
        except (OSError, ValueError, KeyError, RuntimeError): pass
    app.kill(); raise SystemExit("the test copy did not start")
def follow(v, minutes=300):
    """tells every change of the run until it is finished or nothing goes on by itself any more"""
    was, heard, t0, still = "", set(), time.time(), 0
    while time.time() - t0 < minutes * 60:
        try: r = run_of(v)
        except (OSError, RuntimeError) as e: say("no answer:", e); return None
        now = " | ".join(f"{k} {s['state']}{' (' + s['mode'] + ')' if s['mode'] else ''} {s['credits']}" + (f" ERROR {s['error']}" if s["error"] else "") for k, s in r["steps"].items() if s["state"] != "todo")
        if now != was: say(f"[{r['state']}, {r['credits']} credits]", now); was = now
        for x in r["says"]:
            if x["id"] not in heard: heard.add(x["id"]); say("  SAYS", x["who"] + ":", x["text"].replace("\n", " / "))
        if r["state"] == "finished": return r
        still = 0 if any(s["state"] == "working" for s in r["steps"].values()) else still + 1
        if still > 15: say("nobody works any more"); return r
        time.sleep(2)
def write_skill():
    import flow_skill as FS
    d = skill()
    for x in d["agents"]: x["kind"] == "crew" and len(x["instructions"]) > 20000 and sys.exit(f"{x['id']}: too long for a command line")
    for f in [FS.path(N)]: os.path.isfile(f) and os.remove(f)                  # only in the test copy's own folder
    FS.new(N, d); json.dump({"name": N, **d}, open(os.path.join(HERE, "flow.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); return d

if __name__ == "__main__":
    do = sys.argv[1] if len(sys.argv) > 1 else "all"
    if do == "call": print(json.dumps(call(sys.argv[2], json.loads(sys.argv[3]) if len(sys.argv) > 3 else None), ensure_ascii=False, indent=1)[:20000])
    elif do == "state": print(json.dumps(run_of(open(LAST, encoding="utf-8").read().strip()), ensure_ascii=False, indent=1)[:20000])
    elif do == "stop": import signal; os.kill(json.load(open(note, encoding="utf-8"))["pid"], signal.SIGTERM)
    elif do == "skill": d = write_skill(); print("written:", len(d["agents"]), "agents and tools,", len(d["resources"]), "resources")
    else:
        json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8")); os.makedirs(os.path.join(T, "work"), exist_ok=True)
        if do != "go_on": write_skill()
        app = start(); say("the copy works on port", PORT)
        try:
            if do == "go_on":
                v = open(LAST, encoding="utf-8").read().strip(); r = run_of(v); F = [k.split(".")[0] for k, s in r["steps"].items() if s["state"] == "failed"]
                if F: [call("/flow/video/go_on", {"video": v, "agent": a}) for a in F]
                else: call("/flow/video/run", {"video": v})
            else:
                say("shape:", call("/flow/skill", {"name": N, "ops": [{"op": "shape", "to": "upright"}]})["ok"])
                v = call("/flow/video/new", {"skill": N, "branch": "main", "title": "Minecraft Recipes Are Broken, by the agents"})["video"]; open(LAST, "w", encoding="utf-8").write(v); say("the video", v)
                call("/flow/video/give", {"video": v, "resource": "script", "material": {"text": SCRIPT}}); call("/flow/video/give", {"video": v, "resource": "seconds", "material": {"text": SECONDS}}); call("/flow/video/run", {"video": v})
            r = follow(v); say("the run ended as", r and r["state"])
        finally:
            app.terminate(); say("the copy is stopped")
