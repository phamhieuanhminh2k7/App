# The app's tools for an agent (MCP, over its own input and output): edit, look, videos, export, crew, skill. Any agent that speaks MCP can
# use them. The work is done by the running app, so every change is seen in the preview at once.
# Started by the app itself (engine/chat.py), which passes its address and key.
import os, sys, json, urllib.request, urllib.error

TOOLS = [
    {"name": "edit", "description": "Look at or change the open video: a list of function calls. All of them happen, or none does. Each call is an object: {\"do\": \"show\", \"what\": \"line_04\"}. "
     "To look: show(what | when), find(words, in, when). To change: add(to, kind, id, ...), remove(items, then), cut(item, at), trim(item, from, to | speed | hold), pause(at, length), move(item, to | by | after | above | below), set(items, property: value...), replace(items, with), style(name, ...), mark(name, at), end(at). Media: take_over(from, names), bring_in(id, file, type, text | analysis). Back: undo(steps), redo(steps), sent alone. "
     "The skill video-editor and D:/Claude/App/format/FUNCTIONS.md explain them. The answer says what changed, what moved with it, and what to watch out for.",
     "inputSchema": {"type": "object", "required": ["calls"], "properties": {"calls": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["do"], "properties": {"do": {"type": "string"}}}}}}},
    {"name": "look", "description": "See the open video at these seconds, side by side in one picture (at most 12). Use it after a change of the picture, with several moments at once. in: a recording's id, to see the recording itself at its own seconds (for exact cut points and crop areas; one second alone = larger).",
     "inputSchema": {"type": "object", "required": ["at"], "properties": {"at": {"type": "array", "minItems": 1, "maxItems": 12, "items": {"type": "number"}}, "in": {"type": "string"}}}},
    {"name": "videos", "description": "The videos in the app. Nothing given: the list. open: shows that one in the app. new: starts an empty video with this title and shows it. shape: upright = the picture fills 1080x1920, wide = 1920x1080, short (usual) = (upright 1080x1920, the game in the zone 'band' in the middle, a blurred copy around it).",
     "inputSchema": {"type": "object", "properties": {"open": {"type": "string"}, "new": {"type": "string"}, "shape": {"enum": ["short", "upright", "wide"]}}}},
    {"name": "export", "description": "Make the finished video file (takes minutes; only when the owner asks for it). Called again while it runs, it says how far it is. It goes into the folder the owner chose in the app, under the video's title; folder and name only if the owner asks for another place or name.", "inputSchema": {"type": "object", "properties": {"folder": {"type": "string"}, "name": {"type": "string"}}}},
    {"name": "crew", "description": "The crew: several cheap agents that work for you, run by the app; the owner watches them live. flow \"analyze\" turns a raw Among Us recording into its state file (the game second by second): recording (the .mp4), work (a work folder for its pictures and notes, e.g. D:\\Claude\\Among us (2)\\work\\game <date> <code>); it saves '<recording name> - state.md' in the work folder and moves nothing; a video must be open while it runs (any, even an empty one). flow \"build_video\" builds a whole video from finished work: folder (the video's work folder with script/2 - voice.md, if there is one script/3 - editor.md (plan: \"new\" lets the director make the plan instead), and voice/lineNN.wav), recording (the analyzed recording; its '- state.md' lies beside it), title, music. Only into an empty open video, after the script is approved and the voice is done. flow \"write_script\" writes a script from an analyzed recording (recording, folder: the new video's work folder, idea: what the owner wants this time) and stops for the owner's approval. flow \"prepare_voice\" writes script/2 - voice.md from the approved script (folder, and recording if there is one) and stops: recording the voice still needs the owner's yes. flow \"apply_notes\" with notes [{at (second, if it is about a moment), text, about (the exact item, if one was mentioned)}] does several small, clear changes on the open video with cheap agents and a checker: use it when the owner sends three or more such notes at once. plan: a work plan made on the fly for ANY kind of video (the skill crew-director says how to write it): {title, by (your own model), notes, media (a folder), parts [{id, a, b, branch, beats [[second, words]], brief}], between, sound, layers, who, level}; it builds into the open, EMPTY video (videos new first). check_plan: the same plan, only checked and drawn with who does what and the likely cost, nothing started. show \"kinds\": the branches and who does each kind of job. agent + task: one job for one agent on the open video (task: what to do, with the exact names of the things). flow \"read_video\" learns the style of a channel from finished videos (no open video needed): folder (a folder of them) or recording (one video, or several joined by |), title (the channel), work (default cache/reader/style/<name>), titles {file name: its title} if known; for a format use the tool `format` (learn) instead. make_agent {id, title, about, model, effort, tools, prompt} writes a new agent (or changes one of the owner's own); make_flow {id, name, about, needs_from_you, steps} writes a flow; both are checked first and land in the app's own crew folder (never write those files yourself). show: a flow's id, to see who waits for whom. Nothing given: who there is, and how far a run is. It answers at once and works on by itself: then end your turn, the owner is told when it is done.",
     "inputSchema": {"type": "object", "properties": {"flow": {"type": "string"}, "folder": {"type": "string"}, "recording": {"type": "string"}, "work": {"type": "string"}, "plan": {"type": ["string", "object"], "description": "Two uses: with flow build_video, the plan file (\"new\": the director makes the plan); without a flow, a work plan made on the fly (an object, see the skill crew-director)."}, "title": {"type": "string"}, "music": {"type": "string"}, "idea": {"type": "string"}, "example": {"type": "string"}, "agent": {"type": "string"}, "task": {"type": "string"}, "titles": {"type": "object"}, "notes": {"type": "array", "items": {"type": "object"}}, "check_plan": {"type": "object"}, "make_agent": {"type": "object"}, "make_flow": {"type": "object"}, "show": {"type": "string"}}}},
    {"name": "find", "description": "Find things ON SCREEN in a recording (or any video or picture file), by code on this PC: every text on a frame as numbered blocks (chat lines, cards, captions) with their words and boxes in the recording's own pixels, "
     "and over a stretch when each text first appears and how long it stays. words + from/to: the second when these words are first readable, a good second to hold, and their box (box = the strip or card they sit in, tight = text and avatar, words_box = only those words): "
     "use that box as a cut-out's crop and that second as its hold instead of guessing pixels. at alone: the numbered blocks of that frame and a picture with the numbers drawn on it, to choose one by number. "
     "in: a recording's id in the open video (or file: a path). About 0.3 s a frame read; a stretch is read every 0.5 s.",
     "inputSchema": {"type": "object", "properties": {"in": {"type": "string"}, "file": {"type": "string"}, "words": {"type": "string"}, "at": {"type": "number"}, "from": {"type": "number"}, "to": {"type": "number"}, "every": {"type": "number"}, "picture": {"type": "boolean"}}}},
    {"name": "skill", "description": "Skills: one kind of video of one channel, kept in ONE FILE (<Name>.skill, in D:/Claude/App/skills unless the owner saved a copy elsewhere); made first by a flagship with the owner's notes, then by cheaper agents (skill workflow-builder). do: "
     "list | show (skill) | open (file: a .skill file from the app's skills folder, the work folder, or one the owner chose) | save (skill, file: optional copy) | create (skill, about, videos: [finished video files], examples: [video folders made here], words: the owner's own words; the first call returns the plan and the cost and starts nothing: tell the owner; then call again with go: true) | "
     "use (skill or file: the open video uses it; none: skill \"\") | learn (skill, videos: [video files]; the reader crew learns the style, about $0.27 a minute of video + $0.25-0.50) | "
     "keep_example (the open video becomes an example of its skill) | build (skill, steps: [[\"format_build.py\", \"apart\", <skill>], ...]: first call returns the expected cost; then again with go: true) | "
     "run / judge (skill, steps of tools/format_run.py, format_judge.py, format_fact.py) | status (skill or id) | stop (skill or id) | update (skill, note: the owner's words, scope: \"this video\" or \"from now on\") | queue (skill) | answer (skill, id, choice, note, scope) | back (skill, version). "
     "Long work runs in the background: it answers at once; the owner sees it live.",
     "inputSchema": {"type": "object", "required": ["do"], "properties": {"do": {"enum": ["list", "show", "open", "save", "create", "use", "learn", "keep_example", "build", "run", "judge", "status", "stop", "update", "queue", "answer", "back"]}, "skill": {"type": "string"}, "file": {"type": "string"}, "videos": {"type": "array", "items": {"type": "string"}}, "examples": {"type": "array", "items": {"type": "string"}}, "words": {"type": "string"}, "channel": {"type": "string"}, "about": {"type": "string"}, "titles": {"type": "object"},
                    "steps": {"type": "array", "items": {"type": "array", "items": {"type": "string"}}}, "go": {"type": "boolean"}, "id": {"type": "string"}, "note": {"type": "string"}, "scope": {"enum": ["this video", "from now on"]}, "choice": {"type": "string"}, "version": {"type": "integer"}, "video": {"type": "string"}}}}
]
ONLY = [x for x in os.environ.get("EDITOR_TOOLS", "").split(",") if x]          # an agent of the crew gets only what its job needs
if ONLY: TOOLS = [t for t in TOOLS if t["name"] in ONLY]

def app(name, args):
    r = urllib.request.Request(os.environ["EDITOR_APP"] + "/tool", json.dumps({"name": name, "args": args, "who": os.environ.get("EDITOR_WHO", "")}).encode(), {"Content-Type": "application/json", "X-Key": os.environ["EDITOR_KEY"]})
    try:
        with urllib.request.urlopen(r) as a: return json.load(a)
    except urllib.error.HTTPError as e: return {"content": [{"type": "text", "text": f"Refused: {e.read().decode('utf-8', 'replace')}"}], "isError": True}
    except OSError as e: return {"content": [{"type": "text", "text": f"The video app does not answer ({e}). Is its window still open?"}], "isError": True}

def found(a):
    """the tool find, done here (code on this PC; the app is only asked where a recording's file is)"""
    import re, base64; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import find as F
    f = a.get("file")
    if not f and a.get("in"):
        o = app("edit", {"calls": [{"do": "show", "what": a["in"]}]}); t = "\n".join(c.get("text", "") for c in o.get("content", [])); m = re.search(r'"file": "([^"]+)"', t)
        if not m: return {"content": [{"type": "text", "text": f"Refused: no recording '{a['in']}' in the open video. {t[:300]}"}], "isError": True}
        f = m[1]
    if not f or not os.path.exists(f): return {"content": [{"type": "text", "text": f"Refused: no such file: {f}"}], "isError": True}
    try:
        if a.get("words"):
            r = F.find(f, a["words"], a.get("from"), a.get("to"), a.get("at") if a.get("from") is None else None, float(a.get("every") or 0.5))
            if not r["found"]: return {"content": [{"type": "text", "text": f"Not found: '{a['words']}' (best likeness {r['best_score']} at {r['best_at']} s). Look at the numbered blocks of a frame (at) and choose one."}]}
            out = [{"type": "text", "text": f"'{a['words']}' is on screen as \"{r['text']}\": readable from {r['first']} s to {r['last']} s; hold at {r['at']} s. box {r['box']} ({r['kind']}), tight {r['tight']}, words_box {r['words_box']}; block {r['n']} at {r['at']} s. Likeness {r['score']}."}]
            t = r["at"]
        elif a.get("from") is not None:
            T = F.texts(f, float(a["from"]), float(a.get("to") or a["from"] + 10), float(a.get("every") or 0.5))
            return {"content": [{"type": "text", "text": "\n".join(f"{x['first']}-{x['last']} s: {x['text'][:100]}  box {x['box']}{' (moves)' if x['moves'] else ''}" for x in T) or "no text"}]}
        else:
            t = float(a.get("at") or 0); d = F.at(f, t); out = [{"type": "text", "text": f"Frame {t} s ({d['size'][0]} x {d['size'][1]}):\n" + F.listing(d["cands"])}]
        if a.get("picture", not a.get("words")): out.append({"type": "image", "data": base64.b64encode(F.marked(f, t)).decode(), "mimeType": "image/jpeg"})
        return {"content": out}
    except Exception as e: return {"content": [{"type": "text", "text": f"find failed: {e}"}], "isError": True}

def main():
    sys.stdin.reconfigure(encoding="utf-8"); sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    for l in sys.stdin:
        try: q = json.loads(l)
        except ValueError: continue
        if "id" not in q: continue
        m, p = q.get("method"), q.get("params") or {}; out = {"jsonrpc": "2.0", "id": q["id"]}
        if m == "initialize": out["result"] = {"protocolVersion": p.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "editor", "version": "1"}}
        elif m == "tools/list": out["result"] = {"tools": TOOLS}
        elif m == "tools/call": out["result"] = found(p.get("arguments") or {}) if p.get("name") == "find" else app(p.get("name"), p.get("arguments") or {})
        elif m == "ping": out["result"] = {}
        else: out["error"] = {"code": -32601, "message": f"unknown: {m}"}
        print(json.dumps(out, ensure_ascii=False), flush=True)

if __name__ == "__main__": main()
