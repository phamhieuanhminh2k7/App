# One voice for one script, through the app's own voice maker (engine/voice.py) and nothing else; its real word times as the words file of the map tool.
# usage, from the app's folder: python "research/kinds by skill/map story/tool/voice.py" <script.txt> <folder for voice.wav and words.json> [voice] [speed]
# The same text, voice and style are never paid twice. Stops with a plain state when there is no voice; never tries again by itself.
import os, sys, json, shutil
sys.path.insert(0, "engine"); sys.stdout.reconfigure(encoding="utf-8")
import voice as V
STYLE = "a quick, curious narrator of a short map video: dry humour, lively, close to the microphone, clear names, no announcer's tone; brisk pace with short breaths between sentences"
def times(text, W, length):
    """the script's own words (with their full stops) and the heard seconds, matched one by one"""
    T = [w for w in text.split() if V.NORM(w)]; H = [w for w in W]; out = []
    if len(T) != len(H): raise SystemExit(f"{len(T)} words in the script, {len(H)} with times: they do not match, look at them")
    for t, h in zip(T, H): out.append({"word": t, "start": round(h["s"], 2), "end": round(max(h["e"], h["s"] + .05), 2)})
    return {"length": round(length + .5, 2), "estimated": False, "words": out}
if __name__ == "__main__":
    text = " ".join(open(sys.argv[1], encoding="utf-8").read().split()); out = sys.argv[2]; who = sys.argv[3] if len(sys.argv) > 3 else "Puck"; speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0; os.makedirs(out, exist_ok=True)
    try: r = V.make(text, who, STYLE, speed)
    except V.VoiceStopped as e: print("NO VOICE:", json.dumps(e.plain())); sys.exit(4)
    shutil.copy2(r["file"], os.path.join(out, "voice.wav")); json.dump({k: r[k] for k in ("length", "credits", "paid", "voice", "style", "speed", "model", "words", "not_heard")}, open(os.path.join(out, "take.json"), "w", encoding="utf-8"), indent=1)
    d = times(text, r["words"], r["length"]); json.dump(d, open(os.path.join(out, "words.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"{who}, {r['length']} s, {len(d['words']) / r['length'] * 60:.0f} words a minute, {r['credits']} credits, not heard: {r['not_heard']}")
