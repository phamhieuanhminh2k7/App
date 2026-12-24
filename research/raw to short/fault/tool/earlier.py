# From old videos to a person, the code half: the sheets and numbers that research/raw to short/tool/analyse.py made -> one text of numbers, and one sheet of 24 stills for each video (its first 6 seconds, its last 6, 12 between).
# (The day lead's earlier.py cuts sheets of UPRIGHT videos in the wrong places: it knows only the wide ones.)
#   python earlier.py C:/Users/Quan/raw-work/look/<person> out_folder [id not to use ...]
import glob, json, os, re, sys
from PIL import Image, ImageDraw
def tiles(src, d):
    F = sorted(glob.glob(os.path.join(src, d["id"] + " sheet *.jpg")), key=lambda f: int(re.findall(r"(\d+)\.jpg", f)[0])); L = float(d["length"]); w, h = map(int, str(d["size"]).split("x")); tall = h > w; long = L >= 200; cols = (15 if tall else 9) if long else (10 if tall else 6); every = 5 if long else 1; T, n = {}, 0
    for f in F:
        I = Image.open(f).convert("RGB"); tw = I.width // cols; th = round((tw - 3) * h / w) + 3; rows = round(I.height / th); th = I.height / rows
        for i in range(rows * cols):
            x, y = i % cols * tw, int(i // cols * th); c = I.crop((x, y, x + tw - 3, int(y + th) - 3))
            if n * every <= L and min(c.convert("L").resize((8, 8)).getdata()) < 250: T[n * every] = c
            n += 1
    return T
def main(src, out, *leave):
    os.makedirs(out, exist_ok=True); D = json.load(open(os.path.join(src, "facts.json"), encoding="utf-8")); D = D if isinstance(D, list) else list(D.values()); N = []
    for f in glob.glob(os.path.join(out, "*.jpg")): os.remove(f)
    for d in D:
        if any(d["id"].startswith(x) for x in leave): continue
        T = tiles(src, d); S = sorted(T)
        if not S: continue
        pick = S if len(S) <= 24 else sorted(set(S[:6]) | set(S[-6:]) | {S[6 + round((len(S) - 13) * (i + .5) / 12)] for i in range(12)}); w, h = T[S[0]].size; k = 200 / w if h > w else 330 / w; W_, H_ = int(w * k), int(h * k); cols = 8 if h > w else 5; rows = -(-len(pick) // cols)
        P = Image.new("RGB", (cols * (W_ + 4), 34 + rows * (H_ + 4)), (20, 20, 20)); ImageDraw.Draw(P).text((8, 8), f"{d['id'][:8]}   {d['title'][:90]}   {d['length']} s; the yellow number is the second", fill=(255, 255, 255), font_size=18)
        for i, s in enumerate(pick): P.paste(T[s].resize((W_, H_)), (i % cols * (W_ + 4), 34 + i // cols * (H_ + 4)))
        P.save(os.path.join(out, d["id"][:8] + ".jpg"), quality=88); m = max(float(d["length"]) / 60, .1); q = d["cuts"] if isinstance(d["cuts"], int) else len(d["cuts"])
        N.append(f"## {d['id'][:8]}: {d['title']}\n{d['length']} s, {d['size']}; cuts seen by code {q} ({q / m:.1f} a minute), at {str(d['cut_at'])[:160]}; a face in {float(d['face_seen_share']):.0%} of the looked-at pictures\nwords a minute {d['words_a_minute']}, without pauses {d['words_a_minute_without_pauses_over_half_s']}; talks {float(d['talk_share']):.0%} of the time; longest silences [at, long]: {str(d['longest_pauses'])[:140]}; first word at {d['first_word_at']}, silent after the last word {d['after_last_word']}; between the words {d['between_under_speech']} dB quieter than the voice\nsays (heard by a machine): {(d.get('_text') or '')[:900]}\n")
    open(os.path.join(out, "numbers.txt"), "w", encoding="utf-8").write("\n".join(N)); print(len(N), "videos ->", out)
if __name__ == "__main__": main(*sys.argv[1:])
