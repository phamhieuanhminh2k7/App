# finished films with no surface to hook: pixel checks only
import sys, json
sys.path[:0] = ["research/night of roles/the stage", "engine"]
import video_trace
from run import save
H = "research/night of roles/the stage"
if __name__ == "__main__":
    for r in json.load(open(H + "/results.json", encoding="utf-8")):
        if r.get("video") and not r.get("score"): t = video_trace.trace(r["video"]); save(r["name"], t); print(r["name"], len(t["frames"]))
