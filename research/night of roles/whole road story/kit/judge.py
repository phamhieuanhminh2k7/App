# THE LAST JUDGE: one Opus call, text only: the story table and the who-saw-what sheet. The same words for every video.
import sys, json
sys.path.insert(0, "tools"); import role_run
D = "research/night of roles/whole road story"
def main(n):
    job = f"{D}/{n}"; s = open(job + "/video/story.json", encoding="utf-8").read(); w = open(job + "/out/who saw what.txt", encoding="utf-8").read()
    p = f"""You are the last judge of a silent 60 second mystery video: small people on a map of rooms, short captions, a meeting with a vote, an ending. You cannot see it. You get the story table it was made from, and a sheet written by code from the FINISHED FRAMES: what was on screen at each moment, and whether each clue was really visible.
A stranger sees it once on a phone, knows nothing of the table, and reads each caption once.
Judge LOGIC (do the events have causes, can the viewer work the one fact out from what he SAW, does each vote follow, does the ending follow) and STYLE (is it worth watching: a hook, a turn, a payoff, clear captions, no dead or crowded stretch) each out of 10. 7 means you would post it. Be hard and concrete: give each break with its second or event, worst first, at most 10. Then, for each of the worst three, one general rule for whoever writes the NEXT story of this kind (no names of this story).
STORY TABLE:
{s}
THE SHEET FROM THE FRAMES:
{w}
Answer with only JSON: {{"logic": n, "style": n, "breaks": ["..."], "rules": ["..."]}}"""
    r = role_run.call(job + "/out/run", "judge", "opus", p, job + "/out/judge.txt", think=True, effort="medium", timeout=900)
    print(r["ok"] or r["error"], f"${r['dollars']:.3f}"); print(r["text"])
if __name__ == "__main__": main(sys.argv[1])
