# The drawn film of the subject, for a short that is cut already: python subject.py <work folder with times.json> <drawings.js> <SHAPE> dry|look|film [seconds ...]        dry = no picture, no lock, one second: does the code run, is every word said? (look and film do it first)
#   puts video.js together out of the person's drawings (<name>.js) and scenes (<name>.video.js), then calls the 2D kit. Gives <folder>/<SHAPE>.jpg or <folder>/<SHAPE>.mp4
import json, os, shutil, subprocess, sys
def prelude(folder):
    """no captions and no grain of the kit's own; the look's colours by the names of the card (from <folder>/look.json, else quiet ones)"""
    f = os.path.join(folder, "look.json"); c = {"edge": "#000000", "accent": "#C2342F", "second": "#77736C", "paper": "#F4F1E8", "ink": "#1B1A1C", "text": "#FFFFFF"}
    if os.path.isfile(f): d = json.load(open(f, encoding="utf-8")); c.update({k: v for k, v in (d.get("colours") or d.get("change", {}).get("colours") or {}).items() if k in c})
    return "LOOK.grain = 0; subtitles = () => { };" + "".join(f"globalThis.{n} = {json.dumps(c[k])};" for n, k in (("GROUND", "edge"), ("ACCENT", "accent"), ("SECOND", "second"), ("PAPER_", "paper"), ("INK_", "ink"), ("TEXT_", "text"))) + "LOOK.ink = INK_;\n"
APP = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 4)); NODE = os.path.join(APP, "research", "kinds by skill", "animation 2d", "kit", "film.mjs")
def main(folder, draw, shape, what, *sec):
    w = os.path.join(folder, shape); os.makedirs(w, exist_ok=True); shutil.copy(os.path.join(folder, "times.json"), w); a = open(draw, encoding="utf-8").read(); b = open(draw[:-3] + ".video.js", encoding="utf-8").read(); open(os.path.join(w, "video.js"), "w", encoding="utf-8").write(prelude(folder) + f"const SHAPE = \"{shape}\";\n{a}\n{b}")
    r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "dry.mjs"), w]).returncode
    if r or what == "dry": return r
    out = os.path.join(folder, shape + (".jpg" if what == "look" else ".mp4")); name = "look.jpg" if what == "look" else "video.mp4"; r = subprocess.run(["node", NODE, what, w, *sec, *(["--workers", "3"] if what == "film" else [])]).returncode
    if r: return r
    shutil.move(os.path.join(w, name), out); print("->", out); return 0
if __name__ == "__main__": sys.exit(main(*sys.argv[1:]))
