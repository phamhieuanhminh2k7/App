# The judge: the crew's video against what the flagship made of the same input (or an accepted example). Agents first, then the human.
#   python tools/format_judge.py <fmt> <run id> <flagship project folder> [--viewer]
# Three looks: code (formats.score: the same shots, captions and sounds at the same times), a blind judge (Sonnet: frames of both, shuffled,
# not told which is which), and a cold viewer (Haiku: frames of the crew's video only, as someone scrolling Shorts). Then the rule below.
import os, sys, json, argparse
from format_lib import formats, ask, blind, json_in, tool, plan_now, frames, book
RULE = """WHEN THE HUMAN DECIDES (formats/<fmt>/workflow.json "hand_to_human"; agents decide everything else)
pass      : blind score of the crew >= the flagship's - 0.6 AND code >= 3.0 AND the viewer names no moment as confusing
send back : something code can name is missing or wrong (a caption, the reveal, a shot outside the clip) -> to the job that owns it, once
HUMAN     : (1) the judges disagree: code and eye point different ways by more than 1.5 of 5, (2) a grey zone: the crew is 0.6 to 1.5 below the
            flagship by eye, (3) the difference is on a line the style marks "unsure", (4) taste that no example covers (a new kind of joke,
            a clip unlike the examples), (5) the first 3 videos of every new workflow version, whatever the scores (to calibrate the judges)"""
def judge(fmt, rid, flagship_dir, viewer=True):
    r = formats.read(fmt, f"runs/{rid}/run.json"); crew_cl = formats.read(fmt, f"runs/{rid}/cutlist.json")
    ref = formats.cutlist(json.load(open(os.path.join(flagship_dir, "project.json"), encoding="utf-8")))
    code, why = formats.score(ref, crew_cl, None, ["captions", "sound", "cut"])
    T = lambda cl: [round(cl["total"] * (k + 0.5) / 12, 2) for k in range(12)]
    tool("videos", {"open": os.path.basename(flagship_dir.rstrip("/\\"))}); plan_now(); fpic = frames(T(ref))
    tool("videos", {"open": os.path.basename(r["video"].rstrip("/\\"))}); plan_now(); cpic = frames(T(crew_cl))
    open(formats.home(fmt, "runs", rid, "flagship_frames.jpg"), "wb").write(fpic)
    inp = formats.read(fmt, f"runs/{rid}/edl.json")
    sc, ewhy, jw = blind(f"judge run {rid}", "Two meme Shorts (fast cuts, big captions, a hard reveal) made from the same 20 s game clip. Each picture holds 12 evenly spaced moments of one of them. Judge each as a finished Short: does the joke read, are captions readable and on the right moment, is the thing that matters shown big, does the reveal land, does it look finished?", [cpic, fpic])
    out = {"code": code, "code_why": why, "eye_crew": sc.get(0), "eye_flagship": sc.get(1), "eye_why": ewhy, "judge_worth": round(jw, 4)}
    if viewer:
        a, vw = ask(f"viewer {rid}", "haiku", "You are a viewer scrolling YouTube Shorts. You have never seen this video and know nothing about it.", "These are 12 moments of a Short, in order, each with its second. Say honestly, as a viewer: where would you be confused, where bored, would you watch to the end? Answer with JSON only: {\"confusing\": [[second, \"why\"]], \"dull\": [[second, \"why\"]], \"would_finish\": true|false, \"one_line\": \"...\"}", [cpic])
        try: out["viewer"] = json_in(a)
        except ValueError: out["viewer"] = {"one_line": a[:300], "confusing": [], "dull": []}
        out["viewer_worth"] = round(vw, 4)
    gap = (out["eye_flagship"] or 0) - (out["eye_crew"] or 0); unsure = "unsure" in (formats.read(fmt, "style.md") or "")
    runs_of_version = sum(1 for d in os.listdir(formats.home(fmt, "runs")) if (formats.read(fmt, f"runs/{d}/run.json") or {}).get("workflow") == r["workflow"])
    reasons = []
    if abs(code - (out["eye_crew"] or 0)) > 1.5: reasons.append("code and eye disagree")
    if 0.6 < gap <= 1.5: reasons.append(f"grey zone: {gap:.1f} below the flagship by eye")
    if runs_of_version <= 3: reasons.append(f"run {runs_of_version} of workflow v{r['workflow']}: the first 3 always go to the owner")
    if viewer and out["viewer"].get("confusing"): reasons.append("the viewer was confused at " + ", ".join(str(x[0]) for x in out["viewer"]["confusing"][:3]))
    if gap > 1.5: out["decision"] = "send back (the crew is clearly below the flagship)"
    elif reasons: out["decision"] = "hand to the human: " + "; ".join(reasons)
    else: out["decision"] = "pass"
    out["unsure_lines_in_style"] = unsure; formats.write(fmt, f"runs/{rid}/judged.json", out); print(json.dumps(out, ensure_ascii=False, indent=1)); return out
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("format"); ap.add_argument("run"); ap.add_argument("flagship"); ap.add_argument("--no-viewer", action="store_true"); g = ap.parse_args()
    judge(g.format, g.run, g.flagship, not g.no_viewer)
