"""Pictures of every step, one Chrome at a time.  python shots.py [1|2] [w] [step ...]"""
import subprocess, sys, pathlib, re, html, os
H = pathlib.Path(__file__).resolve().parent; C = "C:/Program Files/Google/Chrome/Application/chrome.exe"; P = os.path.join(os.environ["TEMP"], "wm", "chrome")
ALL = ["1", "2", "3", "4", "4b", "5", "5r", "6", "7", "7r", "8", "a1", "a2", "a3", "a4", "a4b", "a5", "a6", "a7", "a7r", "a8"]
args = sys.argv[1:]; lay = [args[0]] if args else ["1", "2"]; wid = [int(args[1])] if len(args) > 1 else [1600, 1280]; want = args[2:]
for l in lay:
    for s in want or (ALL + (["5p"] if l == "2" else [])):
        if s == "a1": continue
        for w in wid:
            h = 900 if w == 1600 else 720; png = H / "shots" / f"layout {l} step {s} {w}.png"; base = [C, "--headless=new", "--hide-scrollbars", "--allow-file-access-from-files", f"--user-data-dir={P}", f"--window-size={w},{h}", "--virtual-time-budget=1500"]
            url = (H / f"layout{l}.html").as_uri() + "#" + s
            subprocess.run(base + [f"--screenshot={png}", url], capture_output=True, timeout=90)
            d = subprocess.run(base + ["--dump-dom", url], capture_output=True, timeout=90).stdout.decode("utf8", "replace"); g = lambda k: html.unescape((re.search(f'data-{k}="([^"]*)"', d) or ["", "?"])[1])
            print(f"L{l} {s} {w}: {g('words')} words | cut: {g('cut')} | scrolls: {g('scrolls')}", flush=True)
