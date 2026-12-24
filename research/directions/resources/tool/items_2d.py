# The items of the drawing kit of the 2D explainer: id | section | group | name | the call exactly as an agent writes it (it is also what the still was drawn with).
# In a call: t = the second of the video, k = 0..1 how far (tie it to a word: land(t, "3:word")), A = the second it happens (at("3:word")).
R = []
def add(sec, group, rows):
    for r in rows.strip().splitlines():
        i, name, call = [x.strip() for x in r.split(" | ", 2)]; R.append({"id": i, "section": sec, "group": group, "name": name, "call": call})
P = 'man(g, { id: "who", x: 540, y: 1320, h: 760, turn: .3, '
add("characters", "people", f"""
person-short-hair | a grown person with short hair, shirt and trousers | man(g, {{ id: "who", x: 540, y: 1320, h: 760, turn: .3, style: "short", hair: "#5a3524", skin: "#f2c39b", shirt: "#e8604c", pants: "#33466e", face: {{ mood: "happy" }} }});
person-long-hair-dress | a grown person with long hair in a dress | man(g, {{ id: "who", x: 540, y: 1320, h: 760, turn: .3, style: "long", dress: true, hair: "#2e2430", skin: "#c98f68", shirt: "#3a8fc0", face: {{ mood: "happy" }} }});
person-older-bun-glasses | an older person with a grey bun and glasses | man(g, {{ id: "who", x: 540, y: 1320, h: 720, turn: .3, style: "bun", hair: "#c9cdd6", skin: "#f2c39b", shirt: "#8a5cc2", glasses: true, face: {{ mood: "calm" }} }});
person-curly | a person with curly hair in short sleeves | man(g, {{ id: "who", x: 540, y: 1320, h: 760, turn: .3, style: "curly", hair: "#2b1d18", skin: "#8a5a3c", shirt: "#ffc93c", sleeve: .5, face: {{ mood: "joy" }} }});
person-bald-coat | a bald person in an open coat | man(g, {{ id: "who", x: 540, y: 1320, h: 760, turn: .3, style: "bald", skin: "#f2c39b", shirt: "#f2f5fa", coat: "#4a6b57", face: {{ mood: "proud" }} }});
person-hiker-pack | a person with a backpack, scarf and woollen cap, dressed for the cold | man(g, {{ id: "who", x: 540, y: 1320, h: 760, turn: 1, pack: "#d8743a", scarf: "#d9534a", hat: (g, w) => beanie(g, w), shirt: "#3f7fc4", face: {{ mood: "happy" }} }});
living-thing | arms, legs and a face on ANY drawing (here a drop of water) | alive(g, {{ id: "drop", x: 540, y: 1310, w: 380, h: 480, legs: 150, limb: "#4aa8ea", faceAt: [0, 60], face: {{ mood: "happy" }} }}, g => g.drop(0, 0, 190));
""")
add("characters", "animals", """
dog-standing | a dog that stands | beast(g, { kind: "dog", id: "dog", x: 540, y: 1310, h: 560, turn: 1, wag: 1, face: { mood: "happy" } });
dog-sitting | a dog that sits | beast(g, { kind: "dog", id: "dog", x: 540, y: 1310, h: 620, turn: 1, sit: 1, face: { mood: "calm" } });
cat | a cat | beast(g, { kind: "cat", id: "cat", x: 540, y: 1310, h: 520, turn: 1, face: { mood: "calm" } });
cat-asleep | a cat that lies and sleeps | beast(g, { kind: "cat", id: "cat", x: 540, y: 1310, h: 560, turn: 1, lie: 1, face: { mood: "sleepy" } });
bear | a bear | beast(g, { kind: "bear", id: "bear", x: 540, y: 1310, h: 680, turn: 1, face: { mood: "calm" } });
bear-angry | an angry bear | beast(g, { kind: "bear", id: "bear", x: 540, y: 1310, h: 680, turn: -1, face: { mood: "angry" } });
fox | a fox | beast(g, { kind: "fox", id: "fox", x: 540, y: 1310, h: 520, turn: 1, face: { mood: "proud" } });
bird-flying | a small bird that flies | bird(g, { id: "bird", x: 540, y: 850, h: 420, fly: 1, face: { mood: "happy" } });
bird-sitting | a small bird that stands | bird(g, { id: "bird", x: 540, y: 1310, h: 460, fly: 0, face: { mood: "calm" } });
germ | a round germ with little knobs that wobbles | thing(g, "germ", 540, 1300, 700, { face: { mood: "angry" } });
molecule | a water molecule: one large ball and two small ones | molecule(g, 540, 800, 260);
""")
pose = lambda i, name, do, mood="calm", extra="": f'{i} | {name} | man(g, {{ id: "who", x: 540, y: 1320, h: 760, turn: .5, {extra}face: {{ mood: "{mood}" }}, do: [{do}] }});'
add("poses", "gestures", "\n".join([
 pose("wave", "waves with one hand", "wavePose(k, t)", "happy"), pose("point-at", "points at a place of the picture", "point(k, [930, 700])"), pose("shrug", "shrugs: does not know", "shrug(k)", "worried"),
 pose("shiver", "shivers with cold, arms round the body", "shiver(k, t)", "cold"), pose("think", "thinks, hand at the chin", "think(k, t)", "think"), pose("hands-on-hips", "stands with hands on the hips", "hips(k)", "proud"),
 pose("cheer", "cheers, both arms up", "cheer(k, t)", "joy"), pose("carry-crate", "carries a wooden box in front of the body", "carry(k)", "calm", "box: g => crate(g, 260), "), pose("crouch", "crouches down", "crouch(k)", "worried"),
 pose("push", "pushes against something with both hands", "push(k, t)", "angry", ).replace("turn: .5", "turn: 1"), f'sit-on-crate | sits (here on a wooden box) | g.at({{ x: 500, y: 1230 }}, g => crate(g, 170)); man(g, {{ id: "who", x: 540, y: 1320, h: 760, turn: 1, face: {{ mood: "calm" }}, do: [sitPose(k)] }});',
 pose("tired", "is tired: hanging head, shoulders and arms", "tired(k, t)", "sleepy"), 'tired-sitting | a tired person who sits, head hanging | g.at({ x: 500, y: 1230 }, g => crate(g, 170)); man(g, { id: "who", x: 540, y: 1320, h: 760, turn: 1, face: { mood: "sleepy" }, do: [sitPose(k), tired(.6 * k, t)] });',
 pose("laugh", "laughs, bent with laughter", "laugh(k, t)", "joy"), pose("clap", "claps the hands", "clap(k, t)", "happy"), pose("tell", "explains something with moving hands", "tell(k, t)", "happy"), pose("lean", "leans far forward, as if against strong wind", "leanBy(k, 28)", "worried").replace("turn: .5", "turn: 1"),
 pose("jump", "jumps up", "jump(t, A)", "joy"), pose("startle", "is startled and jumps back", "startle(t, A)", "shocked"), pose("fall", "falls down", "fall(t, A)", "scared"), pose("nod", "nods yes", "nod(t, A)", "happy"), pose("shake-head", "shakes the head: no", "no(t, A)", "angry"),
 'walk | walks across the picture and stops | man(g, { id: "who", go: path(t, 760, [A - 1, 100], [A + 1.5, 940]), y: 1320, h: 760, face: { mood: "happy" } });']))
add("poses", "faces", "\n".join(f'face-{m} | a {m} face | g.circle(540, 850, 330, {{ fill: "#ffd9a8", shade: true }}); g.face(540, 870, 470, {{ mood: "{m}", look: [.2, 0] }});' for m in "calm happy joy sad worried scared shocked angry cold sleepy proud think".split()))
add("clothes", "worn", "\n".join(f'{i} | {n} | man(g, {{ id: "who", x: 540, y: 1700, h: 1300, turn: .3, {c}, face: {{ mood: "happy" }} }});' for i, n, c in [
 ("hat-beanie", "a woollen cap", "hat: (g, w) => beanie(g, w)"), ("hat-straw", "a straw hat", "hat: (g, w) => strawHat(g, w)"), ("hat-top", "a black top hat", "hat: (g, w) => topHat(g, w)"), ("hat-helmet", "a yellow safety helmet", "hat: (g, w) => helmet(g, w)"), ("glasses", "round glasses", "glasses: true"), ("scarf", "a red scarf that moves in the wind", 'scarf: "#d9534a"')]) + """
hold-notepad | a person who holds a notepad | man(g, { id: "who", x: 540, y: 1600, h: 1100, turn: .4, face: { mood: "think" }, hold: g => notepad(g, 260) });
hold-pencil | a person who holds a pencil | man(g, { id: "who", x: 540, y: 1600, h: 1100, turn: .4, face: { mood: "happy" }, hold: g => pencil(g, 240) });
hold-umbrella | a person under an umbrella | man(g, { id: "who", x: 540, y: 1320, h: 700, turn: .4, face: { mood: "calm" }, hold: g => umbrella(g, 520) });""")
add("places", "outdoors", """
meadow-day | a green meadow with hills at noon | outdoors(g, { hour: 12, season: 1, cut: false }, (g, L) => { });
house-in-summer | a landscape with a house, summer day | outdoors(g, { hour: 12, season: 1, house: [850, 190] }, (g, L) => { });
meadow-evening | a landscape at sunset, warm orange light | outdoors(g, { hour: 18.8, season: 1, cut: false }, (g, L) => { });
house-at-night | a landscape at night with stars and lit windows | outdoors(g, { hour: 23, season: 1, house: [850, 190] }, (g, L) => { });
winter-snow | a snowy landscape in winter | outdoors(g, { hour: 12, season: 3, cut: false }, (g, L) => { });
autumn-meadow | an autumn landscape in brown and orange | outdoors(g, { hour: 14, season: 2, cut: false }, (g, L) => { });
city-street | a city street with houses, by day | city(g, { hour: 12 }, (g, L) => { });
city-street-night | a city street at night with lit windows | city(g, { hour: 23 }, (g, L) => { });
underground | the earth cut open below a meadow | underground(g, { land: 760 }, (g, L) => { });
underwater | under water, with light from above, plants and fish | underwater(g, { deep: .25 }, (g, L) => { });
deep-sea | the dark deep sea | underwater(g, { deep: .95 }, (g, L) => { });
space-over-planet | space with stars above a planet | space(g, { below: "planet" }, (g, L) => { });
space-over-moon | space with stars above the surface of the moon | space(g, { below: "moon" }, (g, L) => { });
""")
add("places", "indoors", """
living-room-day | a living room with a window, by day | room(g, { hour: 14 }, (g, L) => { });
living-room-lamp | a living room in the evening with the lamp on | room(g, { hour: 21, lamp: 1 }, (g, L) => { });
kitchen | a kitchen with a stove, counter and window | kitchen(g, { fridge: true }, (g, L) => { });
kitchen-table | a kitchen table seen close, room for something on it | kitchen(g, { table: {} }, (g, L) => { });
paper-sheet | a sheet of squared paper to draw a diagram on | paper(g, { title: "how it works", kind: "grid" }, (g, L) => { });
school-board | a green school board to draw a diagram on | paper(g, { title: "how it works", board: true }, (g, L) => { });
inside-blood-vessel | the inside of a blood vessel, red cells rush by | blood(g, {}, (g, L) => { });
""")
T = {"house": ("a small house", "lit: .6, smoke: true"), "car": ("a small car from the side", "lit: 1"), "phone": ("a smartphone", ""), "cup": ("a cup with steam", "hot: 1"), "book": ("an open book", "open: 1"), "lamp": ("a table lamp that shines", "on: 1"), "window": ("a window with sky behind it", "hour: 12"), "bulb": ("a light bulb that shines", "on: 1"),
     "clock": ("an alarm clock with two bells", "time: 7"), "battery": ("a battery with a level that can fall", "level: .3"), "magnifier": ("a magnifying glass", ""), "heart": ("a human heart with its vessels", "beat: .5"), "brain": ("a brain", ""), "lungs": ("a pair of lungs that breathe", ""), "fridge": ("a fridge with its door open", "open: 1"), "plant": ("a plant in a pot", "grow: 1"),
     "thermometer": ("a thermometer", "level: .7"), "bottle": ("a bottle of water", "level: .7"), "globe": ("the earth as a ball", "turn: 40"), "pot": ("a cooking pot with steam", "hot: 1"), "cloud": ("a cloud", ""), "bed": ("a bed", "")}
add("things", "objects", "\n".join(f'{dict(globe="earth-ball").get(k, k)} | {n} | thing(g, "{k}", 540, 1290, {dict(car=430, bed=430, cloud=380, book=520, pot=620).get(k, 780)}, {{ {o} }});' for k, (n, o) in T.items()) + """
heart-plain | a simple red heart, the sign of love | thing(g, "heart", 540, 1290, 760, { plain: true, beat: .5 });
crate | a wooden box | g.at({ x: 540, y: 1000 }, g => crate(g, 560));
notepad | a notepad with lines of writing | g.at({ x: 540, y: 850 }, g => notepad(g, 640));
pencil | a yellow pencil | g.at({ x: 540, y: 1100 }, g => pencil(g, 640));
umbrella | an open umbrella | g.at({ x: 540, y: 1250 }, g => umbrella(g, 800));
""")
add("things", "nature", """
sun | a sun with rays | g.fill(["#4fa9e6", "#e9f7f3"]); g.sun(540, 800, 200);
raindrop | a drop of water | g.drop(540, 850, 280);
snowflake | a snowflake | g.fill(["#5b87b8", "#a9c8e4"]); g.flake(540, 850, 300);
snowfall | snow that falls over the whole picture | g.fill(["#5b87b8", "#a9c8e4"]); g.falling("snow", 60);
rainfall | rain that falls over the whole picture | g.fill(["#5d7088", "#8fa3b8"]); g.falling("rain", 60);
tree-round | a leafy tree | g.tree(540, 1310, 950, { kind: "round" });
tree-pine-snow | a pine tree with snow on it | g.tree(540, 1310, 950, { kind: "pine", snow: 1 });
tree-with-face | a tree with a face that changes with the season | yearTree(g, 540, 1310, 980, { season: 1, face: { mood: "happy" } });
tree-in-autumn | a tree with orange leaves | yearTree(g, 540, 1310, 980, { season: 2 });
tree-bare-winter | a bare tree in winter | yearTree(g, 540, 1310, 980, { season: 3 });
root | a root that grows down into the earth | g.fill(["#8a5a3c", "#5a3a2c"]); root(g, 540, 200, 1000, { angle: 0, w: 60, seed: 3 });
stone | a grey stone | stone(g, 540, 1000, 520);
fish | a fish | g.fill(["#2f9fcb", "#14588f"]); fish(g, 540, 850, 560);
seaweed | a water plant that sways | g.fill(["#2f9fcb", "#14588f"]); weed(g, 540, 1310, 800, "#2f9e5b", 2);
flame | a flame | flame(g, 540, 1200, 620);
""")
add("effects", "the unseen shown", """
dive-into | the camera dives through a round hole into the small world inside a thing | dive(g, { k: .45 * k, x: 540, y: 800, r: 60, outer: g => { g.fill(["#cfe8f5", "#eef6fa"]); thing(g, "plant", 540, 1290, 780, {}); }, inner: g => cells(g, { size: 250 }) });
cut-open-peel | a surface is peeled up and shows what is behind it | cutaway(g, { hole: [[200, 420], [880, 420], [880, 1200], [200, 1200]], k: .55 * k, how: "peel", front: g => g.fill(["#ffd9a8", "#f2c39b"]), inside: g => blood(g, {}, () => { }) });
cut-open-doors | a wall opens like two doors and shows what is behind it | cutaway(g, { hole: [[200, 420], [880, 420], [880, 1200], [200, 1200]], k: .6 * k, how: "doors", front: g => g.fill(["#d9785a", "#c4644a"]), inside: g => { g.fill("#3a3650"); gear(g, { x: 540, y: 810, r: 220, teeth: 14, turn: t * 40 }); } });
enlarged-window | a round window that shows one spot much larger | thing(g, "plant", 330, 1290, 640, {}); g.lens(680, 620, 270, g => { g.fill("#8ccf66"); g.circle(0, 0, 120, { fill: "#4fa84a" }); }, { to: [330, 800] });
pipe-filling | a pipe cut along its length, a liquid flows in it | pipe(g, [[200, 420], [540, 520], [500, 900], [880, 1150]], { w: 150, full: .75 * k, moved: t * 200, color: "#9aa7bd" });
stream-of-dots | many small things that travel along a way | stream(g, [[60, 1100], [350, 700], [700, 950], [1020, 480]], { n: 16, moved: t * 200, size: 30, color: "#e8604c" });
chain-snaps | a chain of linked things that tears at one place | chain(g, [[540, 260], [540, 1290]], { n: 6, moved: 0, at: .5, snap: k, gap: 190, draw: g => molecule(g, 0, 0, 80) });
living-cells | a surface of living plant cells, single ones can be hurt or have a face | cells(g, { size: 250, state: i => i % 5 === 2 ? { hurt: k } : i % 7 === 3 ? { face: { mood: "worried" } } : {} });
ice-needles | needles of ice that grow out of one point | g.fill(["#5b87b8", "#a9c8e4"]); crystal(g, 540, 1250, { dir: -90, spread: 100, r: 800, k });
level-rises | a liquid that rises in a vessel of any form | level(g, [[300, 400], [780, 400], [720, 1200], [360, 1200]], { k: .65 * k, color: "#4aa8ea", glass: "rgba(255,255,255,.6)" });
heat-waves | heat that rises as wavy lines | g.fill(["#ffe2b8", "#ffb27a"]); heat(g, 540, 850, 800, 700, { k: 1, color: "#e8604c" });
steam-puffs | steam or smoke that drifts along a way | g.fill(["#5d7088", "#8fa3b8"]); puffs(g, [[300, 1250], [420, 900], [650, 700], [800, 350]], { n: 16, r: 90, moved: t * 150 });
electric-bolt | a flash of electricity between two points | g.fill(["#1b2450", "#2b3a7a"]); bolt(g, [220, 450], [860, 1200], { w: 22 });
wire-with-current | a wire in which current runs | wire(g, [[80, 1100], [400, 600], [700, 1000], [1000, 500]], { on: k });
gears | two toothed wheels that turn each other | const G1 = { x: 380, y: 850, r: 220, teeth: 14, turn: t * 30 }, G2 = { x: 755, y: 850, r: 155, teeth: 10, fill: "#4aa8ea" }; G2.turn = driven(G1, G2); gear(g, G1); gear(g, G2);
impact-star | lines that burst out where something hits | g.fill(["#2b3a7a", "#1b2450"]); impact(g, 540, 850, A, { r: 420, w: 26 });
sparks | small sparks that fly out, for a success | g.sparks(540, 850, 330, A);
glow | a soft light round a thing | g.fill(["#1b2450", "#2b3a7a"]); g.glow(540, 850, 480, "#ffd873", .9);
air-bubble | an air bubble in water | g.fill(["#2f9fcb", "#14588f"]); airBubble(g, 540, 850, 260);
sound-bows | bows that spread from a mouth, a bell or a mast | bows(g, 200, 850, { dir: 0, r: 800, open: 80 });
""")
add("marks", "drawn by hand", """
cross-red | a red cross as if drawn with a felt pen: wrong, no | g.cross(540, 850, 260, k);
tick-green | a green tick as if drawn with a felt pen: right, yes | g.tick(540, 850, 260, k);
ring-around | a red ring drawn by hand round a thing | thing(g, "cup", 540, 1100, 420, {}); g.ring(540, 890, 360, 300, k);
underline-felt | a quick underline drawn with a felt pen | g.text("important", 540, 800, { size: 150 }); g.under(540, 920, 700, k);
arrow-bent | a bent arrow that draws itself, any direction | g.arrow([850, 1150], [260, 560], { bend: 160, draw: k, color: "#e2483d", w: 26 });
label-handwritten | a handwritten word with a line to the thing it names | thing(g, "plant", 440, 1290, 700, {}); g.label("leaf", [470, 780], [260, -330], { at: A - 1 });
speech-bubble | a speech bubble with a picture in it | g.bubble(540, 650, 780, 560, [330, 1250], k, g => g.at({ x: 0, y: 0 }, g => thing(g, "cup", 0, 180, 340, {})));
thought-bubble | a thought bubble with a picture in it | g.bubble(540, 650, 780, 560, [330, 1250], k, g => g.at({ x: 0, y: 0 }, g => thing(g, "bulb", 0, 180, 360, {})), { think: true });
big-title | two or three huge words for the first second | g.title(["WHY", "SIX?"], 540, 650, { there: A - .6, gone: A + 9, size: 260 });
counting-number | a number that counts and stops on its word | g.count(0, 100, 540, 850, { start: A - 1.2, on: A, fmt: n => n + " L" });
steps-list | up to three pictures one under the other, each comes on its word | g.steps([{ at: A - 1, draw: g => thing(g, "cup", 0, 110, 220, {}) }, { at: A - .8, draw: g => thing(g, "clock", 0, 110, 220, {}) }, { at: A - .6, draw: g => thing(g, "bed", 0, 80, 150, {}) }], { from: A - 1.2 });
picture-sum | a sum made of pictures: this and this give that | g.sum([{ at: A - 1, draw: g => thing(g, "bottle", 0, 130, 260, {}) }, { at: A - .8, draw: g => thing(g, "pot", 0, 100, 200, { hot: 1 }) }, { at: A - .4, draw: g => thing(g, "cup", 0, 130, 260, { hot: 1 }) }]);
thermometer-scale | a thermometer with a scale that rises or falls | g.thermo(540, 1150, 750, .7 * k);
clock-face | a round clock, the hours run | g.clock(540, 850, 330, 4 * k);
calendar | a calendar whose leaves fly away | g.calendar(540, 850, 560, 2.4 * k, i => i + 1);
before-after-wipe | the same place before and after, a line runs across | g.wipe(.5 * k, g => { g.fill(["#4fa9e6", "#e9f7f3"]); yearTree(g, 540, 1310, 980, { season: 1 }); }, g => { g.fill(["#8fa3b8", "#e4ebf2"]); yearTree(g, 540, 1310, 980, { season: 3 }); });
two-pictures | two pictures, one above the other, to compare | panels(g, g => { g.fill("#cfe8f5"); thing(g, "cup", 540, 1250, 400, { hot: 1 }); }, g => { g.fill("#ffe2b8"); thing(g, "bottle", 540, 1250, 460, {}); }, {});
""")
add("transitions", "from picture to picture", """
slide-between | the next picture pushes the old one away: the journey goes on | change(from(3), slide("down"));
dive-between | the old picture opens at one small spot and the next one lies inside it | change(from(3), through(540, 880, 60));
match-between | a round thing of the old picture becomes the round thing of the next | change(from(3), match([540, 850, 330], [540, 850, 200]));
iris-between | the picture closes to a small circle and opens again, once a video | change(from(3), iris([540, 850]));
page-between | the picture is turned over like a page, once a video | change(from(3), page());
""")
R.append({"id": "_base", "section": "none", "group": "none", "name": "the base picture for the stills of the things for footage", "call": 'room(g, { hour: 14, near: false }, (g, L) => stand(g, 540, 1500, L, g => man(g, { id: "who", x: 540, y: 1700, h: 1500, turn: .2, face: { mood: "happy" }, do: [tell(1, t)] })));'})
KITS = {"2d": {"folder": "research/kinds by skill/animation 2d/kit"}}
