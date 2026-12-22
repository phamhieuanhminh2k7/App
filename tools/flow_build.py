# Builds the skill "Among Us Short" in FORMAT 2 (engine/flow_skill.py) from its first drafts, plain files in git: the texts of
# skills/among us short (first draft)/*.md and what format 2 adds to them (its folder "format 2"). It writes skills/Among Us Short.flow
# once, beside the old .skill file; after that the .flow file is the truth (the owner changes it in the app), so it never writes over one.
#   python tools/flow_build.py                -> skills/Among Us Short.flow
#   python tools/flow_build.py --to <folder>  (a test copy: another skills folder)
import os, sys
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if "--to" in sys.argv: os.environ["SKILLS_HOME"] = sys.argv[sys.argv.index("--to") + 1]
sys.path.insert(0, os.path.join(APP, "engine"))
import flow_skill as FS
SRC = os.path.join(APP, "skills", "among us short (first draft)"); NAME = "Among Us Short"
WORK = "D:/Claude/Among us (2)/work"                                          # the owner's approved videos: read where they lie, never copied
def text(f, *swaps, new=False):
    t = open(os.path.join(SRC, "format 2" if new else "", f), encoding="utf-8").read().strip()
    for a, b in swaps:
        if a not in t: raise SystemExit(f"{f} was changed: these words are not there any more: {a[:80]}")
        t = t.replace(a, b)
    return t
def R(i, name, kind, x, y, **k): return {"id": i, "name": name, "kind": kind, "x": x, "y": y, **{"type": "made", **k}}
def step(works, gives, after=None, **k): return {"works": works, "gives": gives, "after": after, **k}
live = lambda *names, **k: [{"give": n, "live": True, **k} for n in names]

RESOURCES = [
    R("footage", "Footage", "video", 16, 200, type="variable", about="the recording of the game"),
    R("translation", "Footage translation", "text", 418, 200, about="the game at 1 frame a second, written as text"),
    R("script", "Script", "text", 820, 200, gate=True, view="spoken"),
    R("voice_ins", "Voice instruction", "text", 1050, 105, about="the voice file: every line with its acting, its pace and the narrator's character"),
    R("model_script", "Model script", "text", 1050, 170, about="the script as the agents read it"),
    R("cutouts", "Cut-out footage", "list", 1050, 215, about="the seconds of the recording the story uses"),
    R("side_ask", "Side footage request", "list", 1050, 300, about="what the owner has to record"),
    R("side", "Side footage", "video", 1240, 300, type="variable", asked_by="side_ask", about="the clips the owner recorded for this video"),
    R("voice", "Voice", "sound", 1452, 85),
    R("voice_time", "Voice timeline", "list", 1452, 125, about="every word with the second it is said"),
    R("side_cut", "Side cut-outs", "list", 1642, 300, about="the usable seconds of the side footage and what is seen in them"),
    R("assign", "Assignments", "list", 2052, 190, gate=True, view="slots", about="the plan: which footage, which resource and which agent for each part"),
    R("cut", "Change: the cut", "change", 2290, 190),
    R("fx_log", "Effects: log", "log", 2692, 60), R("fx", "Effects: change", "change", 2692, 100),
    R("an", "Animation: change", "change", 2692, 290), R("an_log", "Animation: log", "log", 2692, 330),
    R("sd", "Side things: change", "change", 3102, 175), R("sd_log", "Side things: log", "log", 3102, 215),
    R("review", "Workflow review", "list", 3512, 195), R("final", "Final video", "video", 3914, 195)]

def agents():
    always = ["model_script", "voice_time"]; beside = "\n\nEffects and Animation work on the same video at the same time: touch only what is yours."
    return [
        {"id": "analysis", "name": "Footage analysis", "kind": "crew", "model": "sonnet", "tool": "among_us_analysis", "x": 206, "y": 200, "reads": ["footage"], "effort": "medium", "instructions": text("analysis.md"),
         "crew": {"rule": "the game is cut into parts; each part gets two subagents with different jobs (events, places); code joins their lines", "size": "2 jobs per part", "jobs": [{"name": "events", "text": "what happens"}, {"name": "places", "text": "where he is, who is there"}]},
         "steps": [step(["events: what happens", "places: where he is, who is there", "join into one translation"], ["translation"])]},
        {"id": "script_writer", "name": "Script writer", "x": 608, "y": 200, "reads": ["translation"],
         "instructions": text("script_writer.md") + "\n\n" + text("writer.md", new=True) + "\n" + text("voice_writer.md", ("\nAnswer with the whole file and nothing else (no ``` around it, no words before or after).", "")),
         "fixed": [{"name": "Approved scripts", "files": [f"{WORK}/video 03 - the yellow sign/script/1*.md", f"{WORK}/video 05 - if not then me/script/1*.md"]}, {"name": "Narrator's character", "text": text("narrator character.md", new=True)}],
         "examples": [{"name": "the voice file of video 05", "file": f"{WORK}/video 05 - if not then me/script/2 - voice.md"}],
         "gets": [{"give": "state", "instead": "translation"}, {"give": "game_full", "instead": "translation"}, {"give": "rules_full"}, {"give": "skeld"}],
         "steps": [step(["write the script"], ["script"]), step(["voice instruction", "model script", "cut out the footage", "ask for side footage"], ["voice_ins", "model_script", "cutouts", "side_ask"], "script", check=["script_lists", "voice_words"])]},
        {"id": "voice_maker", "name": "Voice maker", "kind": "tool", "tool": "voice_maker", "x": 1240, "y": 105, "reads": ["voice_ins"], "instructions": text("voice_maker.md", new=True), "steps": [step(["make the voice", "time every word"], ["voice", "voice_time"])]},
        {"id": "side_analysis", "name": "Side footage analysis", "kind": "crew", "model": "sonnet", "effort": "medium", "x": 1430, "y": 300, "reads": ["side"], "crew": {"rule": "one subagent per clip", "size": "1 per clip", "jobs": []}, "instructions": text("side.md", new=True),
         "steps": [step(["review each clip", "cut out and translate"], ["side_cut"])]},
        {"id": "allocator", "name": "Allocator", "x": 1840, "y": 190, "reads": ["model_script", "voice_time", "cutouts", "side_cut"], "tools": ["look"], "instructions": text("allocator.md") + "\n\n" + text("allocator.md", new=True),
         "gets": live("lines", "words", "cuts", "files", step=0, instead_of=["voice_time", "cutouts"]),
         "steps": [step(["allocate the parts"], ["assign"], before=["side_clips"], check=["slots"]), step(["cut the video"], ["cut"], "assign", tool="cut_video")]},
        {"id": "effects", "name": "Effects", "x": 2480, "y": 80, "reads": ["assign", "cut"], "always": always, "fixed": [{"name": "Effects and memes", "files": ["skills/among_us_short resources/stickers/index.json"]}],
         "instructions": text("effects.md", ("The animator comes after you and fills the slots named todo_...", "The agent Animation fills the slots named todo_...")) + beside,
         "gets": [{"give": "look"}] + live("files", "lines", "slots", "sticker_choices", instead_of=["assign", "voice_time", "fixed:Effects and memes"]), "steps": [step(["effects and memes"], ["fx_log", "fx"])]},
        {"id": "animation", "name": "Animation", "x": 2480, "y": 310, "reads": ["assign", "cut"], "always": always, "fixed": [{"name": "Sticker library", "files": ["skills/among_us_short resources/index.json"]}], "instructions": text("animator.md") + beside,
         "gets": live("files", "lines", "slots", instead_of=["assign", "voice_time", "fixed:Sticker library"]), "steps": [step(["animations"], ["an", "an_log"], before=["animation_slots"])]},
        {"id": "side_things", "name": "Side things", "model": "sonnet", "x": 2890, "y": 195, "reads": ["fx", "an", "cut"], "waits": ["fx", "an"], "always": always, "fixed": [{"name": "Music and sounds", "files": ["example/i_solved_it/project.json"]}],
         "instructions": text("finisher.md", ("(WHAT CODE LAID BY RULE says what)", "(WHAT CODE DID AND FOUND BEFORE YOU says what)")), "gets": live("lines", "audio", "slots", instead_of=["voice_time", "fixed:Music and sounds"]),
         "steps": [step(["subtitles", "music and sounds", "nothing laid over another"], ["sd", "sd_log"], before=["captions", "music_by_rule"])]},
        {"id": "workflow_reviewer", "name": "Workflow reviewer", "x": 3300, "y": 195, "reads": ["fx_log", "an_log", "sd_log"], "finds": "send_back", "back": ["effects", "animation", "side_things"], "tools": ["look"],
         "instructions": text("workflow_reviewer.md", ("- animator: ", "- animation: "), ("- finisher: ", "- side_things: "), ("WHAT CODE FOUND (the fit check", "WHAT CODE DID AND FOUND (the fit check")) + "\n\n" + text("workflow_reviewer.md", new=True),
         "gets": live("log"), "steps": [step(["read every change log", "find what overlaps"], ["review"], before=["fit_check"])]},
        {"id": "final_reviewer", "name": "Final reviewer", "x": 3702, "y": 195, "reads": ["review"], "finds": "tell_me", "tools": ["look"], "instructions": text("final_reviewer.md") + "\n\n" + text("final_reviewer.md", new=True), "gets": live("lines", "measure", "sheet"),
         "steps": [step(["watch the whole video"], ["final"])]}]
def build(name=NAME): return FS.new(name, {"resources": RESOURCES, "agents": agents()})

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try: print("written:", FS.path(build()))
    except FS.SkillError as e: print("not written:", e); sys.exit(1)
