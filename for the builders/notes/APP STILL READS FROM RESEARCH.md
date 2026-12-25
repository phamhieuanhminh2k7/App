# Where the app still reads from the builders' folders (26 December 2026)

The app is `engine/`, `preview/`, `phone/`, `relay/`, `skills/`, `crew/`, `resources/`, `format/`, `tools/`. It should need nothing from `research/` or `design/`.
These lines of the engine still take a file from `research/`. Until each is moved into the app (its file copied under `engine/` or `skills/` and the line changed, with the checks run), `research/` cannot be moved or left out.

| File | Line | What it reads |
|---|---|---|
| `engine/bench_cutout.py` | 8 | `HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "research", "night of roles", "tools for the` |
| `engine/bench_split_work.py` | 94 | `t = text_of(os.path.join(APP, "research", "inside the app", "talk", "capture", v, "plan.md"))` |
| `engine/bench_talk_work.py` | 143 | `job.tell("Finds the faces"); f = os.path.join(d, "faces.json"); tool = os.path.join(APP, "research", "night of roles", "tools for the speaker", "face.` |
| `engine/block_design.py` | 14 | `(research/foundation/designs/JOB_SPEC.md says what each is).   Check, free: python tools/test_block_design.py"""` |
| `engine/block_design.py` | 274 | `and the fresh jobs were never run (research/foundation/designs/REPORT.md)"""` |
| `engine/block_jobs.py` | 8 | `'''The texts came from research/inside the app/talking (25 December 2026), the card for shots from research/minecraft film/app run/run_in_app.py.'''` |
| `engine/build_from_reference.py` | 17 | `FLOOR = os.path.join(APP, "research", "night of roles", "design to film", "floor")` |
| `engine/flow_grow.py` | 553 | `"""V: {who: the work}. Each alone, without a word about who made it -> {who: the notes he would write}. Measured on works he had judged himself (resea` |
| `engine/flow_tools_data.py` | 15 | `HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); KIT = os.path.join(APP, "research", "kinds by skill", "data story", "k` |
| `engine/flow_tools_explainer.py` | 17 | `KIT = os.path.join(APP, "research", "kinds by skill", "animation 2d", "kit"); W, H = 1080, 1920` |
| `engine/flow_tools_explains.py` | 16 | `TOOL = os.path.join(APP, "research", "raw to short", "explains", "tool"); SHAPES = {"whole": "page", "cut out": "back", "split": "low"}; WINDOW = {"wh` |
| `engine/flow_tools_fault.py` | 15 | `OWN = os.path.join(APP, "research", "raw to short", "fault", "tool"); KEYS = ("moves", "things", "captions")` |
| `engine/flow_tools_map.py` | 16 | `HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); TOOL = "research/kinds by skill/map story/tool"` |
| `engine/flow_tools_mc.py` | 14 | `HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); MF = os.path.join(APP, "research", "minecraft film")` |
| `engine/flow_tools_night.py` | 13 | `APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NIGHT = os.path.join(APP, "research", "night of roles")` |
| `engine/flow_tools_night.py` | 22 | `for p in (os.path.join(APP, "tools"), os.path.join(APP, "research", "kinds by skill", "words on screen", "tool")): p in sys.path or sys.path.append(p)` |
| `engine/flow_tools_part.py` | 14 | `APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PART = os.path.join(APP, "research", "kinds by skill", "words as a part", "tool")` |
| `engine/flow_tools_raw.py` | 14 | `APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); KIT = os.path.join(APP, "research", "raw to short", "kit"); CLIPS = (".mp4", ".mov"` |
| `engine/flow_tools_studio.py` | 20 | `HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); W, H, FPS = 1920, 1080, 30; CLAY = os.path.join(APP, "research", "nigh` |
| `engine/flow_tools_tutorial.py` | 15 | `HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); TOOL = "research/kinds by skill/screen tutorial/tool/tutorial.py"` |
| `engine/flow_tools_watch.py` | 14 | `APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HOME = os.path.join(APP, "research", "raw to short", "watch", "tool")` |
| `engine/flow_tools_words.py` | 11 | `APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); WS = os.path.join(APP, "research", "kinds by skill", "words on screen"); K = os.pat` |
