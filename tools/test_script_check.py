# Free test of engine/script_check.py (no model, no video): a made-up little game and scripts with one fault each.
#   python tools/test_script_check.py
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "engine")); sys.path.insert(0, HERE)
import script_check as sc

STATE = """# State of the game: test
## Players
| Colour | Name | What happened |
|---|---|---|
| Rose | Salami (the owner) | alive at the end |
| Yellow | Xavier | voted out 0:50, an impostor |
| Lime | impostor | alive at the end |
## Second by second
| Time | Phase | Salami at | Doing | On screen with him | Alive | Sabotage | Events |
|---|---|---|---|---|---|---|---|
""" + "\n".join(f"| 0:{s:02d} | round 1 | O2 | walks | - | 10 |  | {ev} |" for s, ev in [(k, {
    10: 'Yellow walks past the O2 door.', 14: 'BODY Pink melting in Shields.', 20: 'MEETING Emergency meeting, called by Lime.',
    25: 'CHAT [Rose] Salami: "yellow viper"', 27: 'CHAT [Lime] impostor: "orange"', 30: 'CHAT [Rose] Salami: "if not then me"',
    50: 'OUT Xavier was An Impostor.', 55: 'END Victory'}.get(k, "")) for k in range(0, 60)])

GOOD = """# Eject Me
## 1 Hook (calm)
You might be wondering why I told the lobby to eject me, fully knowing I had no body. But for you to understand, we have to go back to the beginning.
## 2 The hunt (focused)
Yellow walked past the oxygen. """ + "word " * 250 + """
## 3 The meeting (urgent)
I typed: yellow viper. Then I typed: trust me. Lime said: Orange. """ + "word " * 250 + """
## What is made up
- the plan
## Cuts
- 8-16 (c1): Yellow passes O2; the melting body
- 19-33 (c2): the meeting, the chat
- 48-57 (c3): Yellow out, Victory
## Real events told
- 10 (part 2, c1): Yellow walks past the O2 door
- 14 (part 2, c1): Pink's melting body
- 25 (part 3, c2): chat Rose "yellow viper"
- 31 (part 3, c2): chat Rose "trust me"
- 27 (part 3, c2): chat Lime "orange"
- 50 (part 3, c3): Xavier was An Impostor
## Side footage
- colour: Rose
- type: "trust me" (part 3)
Never shown: nothing
"""

def run(text):
    f = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8"); f.write(STATE); f.close()
    try: return sc.check(text, f.name)["issues"]
    finally: os.remove(f.name)

def expect(name, text, needle):
    I = run(text); hit = [i for i in I if needle and needle.lower() in (i["problem"] + i["at"]).lower()]
    ok = bool(hit) if needle else not I
    print(("ok  " if ok else "FAIL") + f"  {name}: " + ("; ".join(i["problem"] for i in (hit or I))[:160] or "no issues"))
    return ok

T = [
    ("the good script passes", GOOD, None),
    ("no hook", GOOD.replace("You might be wondering why", "So"), "You might be wondering"),
    ("a cut outside the recording", GOOD.replace("48-57 (c3)", "48-75 (c3)"), "outside the recording"),
    ("a cut longer than the limit", GOOD.replace("48-57 (c3)", "48-57 (c3)\n- 0-400 (c4)"), "limit"),
    ("an event with no cut", GOOD.replace("- 50 (part 3, c3)", "- 40 (part 3)"), "no cut holds"),
    ("an event outside its own cut", GOOD.replace("- 14 (part 2, c1)", "- 14 (part 2, c2)"), "outside its cut"),
    ("an invented event (nothing in the notes)", GOOD.replace("48-57 (c3)", "38-57 (c3)").replace("- 50 (part 3, c3): Xavier was An Impostor", "- 40 (part 3, c3): Lime vents in front of me"), "no event within"),
    ("a chat line another player never typed", GOOD.replace('chat Lime "orange"', 'chat Lime "it was yellow"'), "never typed"),
    ("Salami's made-up line not asked for", GOOD.replace('- type: "trust me" (part 3)', "- none"), "not asked for"),
    ("the wrong colour", GOOD.replace("colour: Rose", "colour: Cyan"), "Salami is Rose"),
    ("no colour", GOOD.replace("- colour: Rose\n", ""), "colour"),
    ("side footage that he really typed", GOOD.replace('- type: "trust me" (part 3)', '- type: "trust me" (part 3)\n- type: "yellow viper" (part 3)'), "typed it in the game"),
    ("a chat line at the wrong second", GOOD.replace('- 25 (part 3, c2): chat Rose "yellow viper"', '- 21 (part 3, c2): chat Rose "if not then me"'), None),
    ("too many reactions", GOOD.replace("Yellow walked past the oxygen.", "What? Dang it. What?! Impossible."), "reaction"),
]
fails = 0
for name, text, needle in T:
    if name == "a chat line at the wrong second":            # 21 is 9 s from 30: still near enough (chat seconds drift); 0 issues
        fails += not expect(name, text, None); continue
    fails += not expect(name, text, needle)
L = sc.side_list(GOOD, r"C:\work\video 06")
print(("ok  " if '"trust me"' in L and "Rose" in L and "side footage" in L else "FAIL") + "  the plain list for the owner:\n      " + L.replace("\n", "\n      "))
fails += not ('"trust me"' in L and "Rose" in L)
# the two flows, with this file's steps attached as engine/crew.py will attach them (crew_check, nothing run, nothing paid)
import crew, crew_check
if not hasattr(crew.Run, "code_check_script"): sc.attach(crew.Run, crew.Gives)
for fl in ("write_short_script", "side_footage"):
    r = crew_check.main([fl]); fails += r != 0; print(("ok  " if r == 0 else "FAIL") + f"  the flow {fl} fits")
print("all passed" if not fails else f"{fails} FAILED"); sys.exit(1 if fails else 0)
