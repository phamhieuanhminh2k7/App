THE CARD FOR SHOTS
Coordinates: x to the RIGHT of the picture, y up from the ground (y = 0), z AWAY from the camera, in metres (= blocks), any fraction. 0, 0, 0 is the middle of the place. Blocks of the place have their middle on whole numbers (a wall of blocks at z = 9 has its near face at z = 8.5). The camera stands on the near side.
Turning: turn = to the picture's right (degrees; its front turns toward the right), tip = its top leans away from the camera (minus = toward it), roll = clockwise.
f is the picture's number in the whole video; use the numbers of the plan. The function only answers for the picture f: it remembers nothing from the picture before. What you do not call in a picture is not there; so a thing that comes at picture 230 is called under "if f >= 230".

TIME (all give one number)
lin(f, a, b) 0 to 1 evenly between the pictures a and b, before 0, after 1 | ss(f, a, b) the same, soft at both ends | ease_out(f, a, b) quick, then slow | pop(f, a, b) 0 before a, jumps a little over 1, then 1: for things that appear or grow | keys(f, (10, 0), (20, 5), (30, 5)) from value to value | mix(u, v, t) between two numbers or two places | fall(f, hit, height=8, n=9) the height above its place of a thing that lands at picture hit | shake(f, at, power=.12) for shake= of the camera at a blow | walk(f) legs and arms of a walk
A size that changes at picture 340 from the game's size to 4.4 times: k = 1 + 3.4 * pop(f, 340, 349)

A thing made of many pieces: every piece gets the thing's name, a stroke and its own number, like s.block(f"tower/{i}", ...). In the change log it is then ONE thing, "tower", and may be the main thing.

THINGS (the first word is always a name of its own, in small letters; "at" is the middle of its underside)
s.man(name, at, face=0, ...) the figure. face: where it looks: 0 to the camera, 90 to the picture's right, -90 left, 180 away. More: arm_l, arm_r (degrees forward: 90 straight ahead, 170 up), out_l, out_r (arms sideways), leg_l, leg_r (forward), lean (body forward), nod (head down +, up -), look (head to ITS right), fall (whole body: 85 on its face, -85 on its back), side, sit=True, mood="plain" | "happy" | "shock" | "sad" | "angry" (his face; he blinks by himself), k (size), red=1 (hurt), holds_r / holds_l = "stone_axe", ("oak_planks", 0.5), "shield", "button", "item:bucket", ("stone_axe", 2). Walking: s.man("he", (x, 0, 0), face=90, **walk(f)) and x grows 0.07 a picture. Facing the camera, its right hand is on the picture's LEFT.
s.hand("he", "right") the place of that hand after s.man was called, as (x, y, z)
s.block(name, "oak_planks", at, size=1, turn, tip, roll) any block of the game, also squeezed: size=(1, 0.2, 1) = width, height, depth
s.button(name, at, k=1, on="wall") on="wall": at = the middle of its back on the wall; on="floor": at = under it. k=1 is 0.38 wide, 0.25 high
s.cake(name, at, k=1, squash=1) 0.88 wide, 0.5 high
s.boat(name, at, k=1, turn=0, row=0, oars=True) 2.0 long, 1.25 wide, 0.5 high; turn=0 points away from the camera, turn=90 lies across the picture; row=f*0.3 moves the oars. Sitting in it: s.man at the boat's place + 0.19*k high, sit=True
s.shield(name, mid, k=1, turn, tip, roll) mid = its middle; 0.75 wide, 1.38 tall, its front to the camera
s.tool(name, "stone_axe", grip, k=1, turn, tip, roll) grip = the lower end of its handle, the handle stands upright; 0.9 tall (also iron_axe, stone_pickaxe, iron_sword ...)
s.item(name, "egg", mid, size=0.5, turn) a flat item of the game (sugar, wheat, milk_bucket, iron_ingot, stick ...)
s.mob(name, "cow", at, face=90, k=1) an animal or monster of the game that stands still (cow, pig, chicken, bee, spider, creeper, zombie, villager, iron_golem ...); k = its size, 0.07 to 16, may change from picture to picture; move it by changing at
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
- Only Python's sums, loops, lists, math and what stands on this card. No import, no try, no .format (f"..." works).
