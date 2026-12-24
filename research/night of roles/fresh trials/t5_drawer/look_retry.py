# a piece the look refused and code did not: the one retry, with the look's why (skill section 9)
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]; sys.stdout.reconfigure(encoding="utf-8")
import specs, retry, draw, piececheck as check
id = "depthchart"; R = os.path.relpath(HERE) + "/runs"; dst = R + "/third"
os.makedirs(dst + "/pieces", exist_ok=True)
why = json.load(open(R + "/look/result.json", encoding="utf-8"))[id]["writing_why"]
old = open(f"{R}/second/pieces/{id}.js", encoding="utf-8").read()
p = retry.prompt_for("h", specs.ALL[id], old, [{"kind": "LOOK", "where": "a viewer on a phone", "what": why, "inputs": "A"}])
os.makedirs(dst + "/prompts", exist_ok=True); open(f"{dst}/prompts/{id}.txt", "w", encoding="utf-8").write(p)
got = draw.split(draw.one_call(dst, "retry " + id, "sonnet", p, id))
open(f"{dst}/pieces/{id}.js", "w", encoding="utf-8", newline="\n").write(got[id])
F = check.check(dst, [id]); print(json.dumps(F[id]))
if not F[id]:
    open(f"{R}/second/pieces/{id}.js", "w", encoding="utf-8", newline="\n").write(got[id]); print("taken")
