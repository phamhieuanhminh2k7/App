# the thinnest surface there is: any finished video file. Only the pixel checks can run on it (EMPTY, STILL, BLANK).
import subprocess, sys, json
import numpy as np
sys.path[:0] = ["engine", "research/night of roles/the stage"]
import safe, pixels
def trace(path, fps=10):
    with safe.heavy("the stage: reading a video"):
        j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", path], capture_output=True, text=True).stdout)["streams"][0]
        w, h = (270, 480) if j["height"] > j["width"] else (480, 270)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-threads", "4", "-i", path, "-vf", f"fps={fps},scale={w}:{h}", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    frames, prev = [], None
    for k in range(len(raw) // (w * h * 3)):
        img = np.frombuffer(raw, np.uint8, w * h * 3, k * w * h * 3).reshape(h, w, 3)
        frames.append({"t": round(k / fps, 3), "words": [], "pic": None, "names": {}, **pixels.measure(img, prev)}); prev = img
    return {"w": 1080 if h > w else 1920, "h": 1920 if h > w else 1080, "fps": fps, "kind": "video", "source": path, "words": [], "screens": [], "frames": frames}
