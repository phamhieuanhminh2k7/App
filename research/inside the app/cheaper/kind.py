# The small real workflow of the "cheaper" test: words, shots and subtitles of a Minecraft short; no game, nothing heard. Used by road.py and variants.py.
import re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); sys.path[:0] = [os.path.join(APP, "engine"), os.path.join(APP, "tools")]
TOPICS = [("Silk touch", "What would happen if silk touch worked on everything in Minecraft: mobs, water, bedrock, the player."),
          ("Beds", "Why a bed explodes in the Nether, and what else would explode if the same rule held for other things you own."),
          ("One cake", "How big a Minecraft cake really is: a slice weighs as much as a person, and what eating a whole one means."),
          ("Ender pearl", "What an ender pearl does to the body of the player if you take the physics seriously."),
          ("Iron golem", "How much iron is in an iron golem, what it would weigh, and why the ground should break under it."),
          ("Water bucket", "Why one bucket of water can stop a fall from the top of the world, and what the water must be made of."),
          ("Chest", "How much a full chest of gold blocks weighs, and the player who runs with 36 of them."),
          ("Torch", "A torch burns for ever in Minecraft. How much heat is that, and what does a base with 500 torches do."),
          ("Wool", "One sheep gives wool again and again. How long until the wool of one sheep buries a village."),
          ("Arrow", "How fast a skeleton shoots, how far a real bow gets, and why the skeleton should win the Olympics."),
          ("Beacon", "How bright a beacon would have to be to be seen from the edge of the loaded world, and what it would do to your eyes."), ("Potion", "What is in a potion of healing if one sip closes a wound, and how much of it a hospital would need."),
          ("Minecart", "How fast a minecart goes, and how long a trip around the real world on rails would take."), ("Snow golem", "Why a snow golem melts in the desert and how many minutes a real one would have.")]
FORM_S = "Write only the spoken words, as one paragraph. Real facts and sums of the game must be right as far as you know them."
FORM_P = "Give one table and nothing else, with exactly these columns:\n| id | words | shows | big | camera | speed |\nid: s1, s2, ... words: the words of the script spoken during this shot, copied; all shots together are the whole script, nothing left out. shows: what happens in the picture, at most 15 words. big: the one thing that fills the picture. camera: still, slow push, pull back, pan, orbit, whip or follow. speed: of the camera in blocks a second, 0 when it is still."
FORM_T = "Give one table and nothing else, with exactly these columns:\n| id | shot | text | colour | place |\nid: t1, t2, ... shot: the id of the shot during which it is seen. text: the words, copied from the script in their order; all of them together are the whole script. colour: white, yellow, red or green. place: top or bottom; it may not cover the thing the shot shows."
WRITER = "You write the spoken words of an upright Minecraft short, about 35 seconds long, from one idea. One narrator. It is for people who play the game.\n" + FORM_S
PLANNER = "You plan the shots of an upright Minecraft short from its spoken words. The words are spoken at 2.6 words a second. Everything is filmed in the game by a camera that code moves; no player's hands, no menus.\n" + FORM_P
SUBS = "You make the subtitles of an upright Minecraft short from its spoken words and its shots. The picture belongs to the shots: read what each one shows before you place a subtitle.\n" + FORM_T
ALL = "You make an upright Minecraft short, about 35 seconds long, from one idea: the spoken words, the shots and the subtitles.\nSCRIPT. One narrator, for people who play the game. " + FORM_S + "\nPLAN. The words are spoken at 2.6 words a second. Everything is filmed in the game by a camera that code moves; no player's hands, no menus. " + FORM_P + "\nSUBTITLES. " + FORM_T
# THE HIDDEN TASTE of the stand-in for the user. Only the agent "The user (stand-in)" sees it.
TASTE = """1. The first sentence has at most 8 words and is the thing itself, as a claim. Never "What if", "Did you know", "Imagine", "Have you ever".
2. The whole text has 75 to 95 words.
3. There is at least one number, and one everyday thing beside it to feel it.
4. Never the words actually, literally, basically, imagine.
5. The last sentence has at most 6 words, dry and funny; no question, no call to follow.
6. A shot holds 4 to 9 words: never longer, never shorter.
7. The camera is calm: only still or slow push, with exactly one whip in the whole video, on the turn of the story.
8. A slow push is always 0.4 blocks a second, in every video.
9. One thing is big in each picture; what a shot shows is something that HAPPENS, not a thing that stands there.
10. A subtitle has at most 3 words.
11. A subtitle with a number is yellow, every other one is white; a number stays with its unit.
12. Subtitles stand at the bottom, unless the shot shows something on the ground: then at the top."""
USER = "You stand in for the user of a video app. He gets a short from its agents and says what he does not like. You know his taste (below); the agents do not, and you never quote it as a list or give its numbers unless a real user would say them.\n\nHIS TASTE\n" + TASTE + """

Look at the script, the plan and the subtitles. He is a busy man, not a proof-reader: a note costs him minutes. He writes one only about something that would spoil the video for him, seen at once; when a thing is right in most places, one slip passes, and he never looks for something to say. If nothing spoils it, answer with exactly: ACCEPT
Else write at most 3 notes, the most important first, each on a line of its own in this form:
<script | plan | subs> | <his note, one or two sentences in a user's loose words, naming the place>
Say what he wants, as he would say it ("the camera flies around too much, keep it calm"). Nothing else in the answer."""
def skill(kind):
    R = [{"id": "topic", "name": "Topic", "type": "variable", "kind": "text", "x": 0}, {"id": "script", "name": "Script", "kind": "text", "x": 200}, {"id": "plan", "name": "Shot plan", "kind": "list", "x": 400}, {"id": "subs", "name": "Subtitles", "kind": "list", "x": 600}, {"id": "verdict", "name": "What the user says", "kind": "text", "x": 800}]
    one = lambda i, name, reads, gives, text, works, model="sonnet", **k: {"id": i, "name": name, "model": model, "effort": "medium", "reads": reads, "instructions": text, "steps": [{"works": [works], "gives": gives}], **k}
    A = [one("allround", "Does everything", ["topic"], ["script", "plan", "subs"], ALL, "make script, plan and subtitles")] if kind == "one" else [one("writer", "Script writer", ["topic"], ["script"], WRITER, "write the spoken words"), one("planner", "Shot planner", ["script"], ["plan"], PLANNER, "plan the shots"), one("subtitler", "Subtitles", ["script", "plan"], ["subs"], SUBS, "make the subtitles")]
    return {"resources": [{**r, "y": 100} for r in R], "agents": [{**a, "x": 100 + 200 * n, "y": 100} for n, a in enumerate([*A, one("user", "The user (stand-in)", ["script", "plan", "subs"], ["verdict"], USER, "look at the video and say what you do not like", "opus", fresh=True)])]}
def memory():
    import ctypes
    class M(ctypes.Structure): _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong), *[(x, ctypes.c_ulonglong) for x in "abcdefg"]]
    m = M(); m.n = ctypes.sizeof(m); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.load
def room(most=77):
    """waits until the PC has room (its owner's rule: memory under 80%)"""
    import time
    while memory() > most: time.sleep(3)
W = lambda t: re.findall(r"[a-z0-9]+", re.sub(r"[',.](?=\d|[a-z])", "", str(t).lower()))
def score(script=None, plan=None, subs=None):
    """the part of the taste that code can see -> {like: 0..1}"""
    import flow_grow as G
    o = {}
    if script:
        S = G.sentences(script); n = len(W(script)); f = S[0].lower() if S else ""; o.update({"1 first line": float(len(W(f)) <= 8 and not re.match(r"(what if|did you|imagine|have you)", f)), "2 length": float(75 <= n <= 95), "3 a number": float(bool(re.search(r"\d|hundred|thousand|million|\b(two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty|sixty)\b", script, re.I))), "4 words he hates": float(not re.search(r"\b(actually|literally|basically|imagine)\b", script, re.I)), "5 last line": float(bool(S) and len(W(S[-1])) <= 6 and "?" not in S[-1])})
    if plan:
        R = G.rows_of(plan); L = [len(W(r.get("words", ""))) for r in R]; C = [str(r.get("camera", "")).lower().strip() for r in R]; P = [G.num(r.get("speed")) for r, c in zip(R, C) if c == "slow push"]
        o.update({"6 words a shot": sum(4 <= x <= 9 for x in L) / max(1, len(L)), "7 calm camera": (sum(c in ("still", "slow push") for c in C) + 1) / max(1, len(C)) if C.count("whip") == 1 else 0.5 * sum(c in ("still", "slow push") for c in C) / max(1, len(C)), "8 push 0.4": sum(p == 0.4 for p in P) / len(P) if P else 1.0})
        if script: o["whole script in the shots"] = float(W(" ".join(r.get("words", "") for r in R)) == W(script))
    if subs:
        R = G.rows_of(subs); o.update({"10 at most 3 words": sum(len(W(r.get("text", ""))) <= 3 for r in R) / max(1, len(R)), "11 colours": sum((r.get("colour", "").strip().lower() == "yellow") == bool(re.search(r"\d", r.get("text", ""))) and r.get("colour", "").strip().lower() in ("white", "yellow") for r in R) / max(1, len(R))})
        if script: o["whole script in the subtitles"] = float(W(" ".join(r.get("text", "") for r in R)) == W(script))
    return {k: round(min(1, v), 2) for k, v in o.items()}
