# The step "from old videos to a look and rules", its code half: tool/analyse.py's results of the earlier videos -> one text of numbers and one sheet of 24 stills for each (its first 8 seconds, its last 8, 8 between).
#   python earlier.py C:/Users/Quan/raw-work/look/<person> out_folder [id not to use ...]
import glob, json, os, sys
from PIL import Image, ImageDraw
def main(src, out, *leave):
    os.makedirs(out, exist_ok=True); D = json.load(open(os.path.join(src, "facts.json"), encoding="utf-8")); D = D if isinstance(D, list) else list(D.values()); T = []
    for d in D:
        if any(d["id"].startswith(x) for x in leave): continue
        F = sorted(glob.glob(os.path.join(src, d["id"] + " sheet *.jpg")), key=lambda f: int(f.split()[-1][:-4])); n = int(float(d["length"])); tiles = {}; w = h = 0
        for k, f in enumerate(F):
            I = Image.open(f).convert("RGB"); w = I.width // 6; h = 171 if I.width == 1818 else max(I.height // 6, 1)
            for i in range(36):
                x, y = i % 6 * w, i // 6 * h
                if y + h <= I.height + 2 and k * 36 + i <= n: tiles[k * 36 + i] = I.crop((x, y, x + w, y + h))
        S = sorted(tiles); pick = sorted(set(S[:8]) | set(S[-8:]) | {S[8 + round((len(S) - 17) * (i + .5) / 8)] for i in range(8)}) if len(S) > 24 else S
        P = Image.new("RGB", (6 * w, 34 + 4 * h), (20, 20, 20)); ImageDraw.Draw(P).text((8, 8), f"{d['id'][:8]}   {d['title'][:90]}   {d['length']} s; the yellow number is the second", fill=(255, 255, 255), font_size=18)
        for i, s in enumerate(pick[:24]): P.paste(tiles[s], (i % 6 * w, 34 + i // 6 * h))
        P.save(os.path.join(out, d["id"][:8] + ".jpg"), quality=85); t = d.get("_text") or ""
        T.append(f"## {d['id'][:8]}: {d['title']}\n{d['length']} s, {d['size']}; cuts seen by code (soft joins are missed): {d['cuts']}, at {str(d['cut_at'])[:160]}; face in {float(d['face_seen_share']):.0%} of the looked-at pictures, {float(d['face_size_share_of_frame']):.0%} of the picture large\nwords: {d['words']}, a minute {d['words_a_minute']}, a minute without pauses {d['words_a_minute_without_pauses_over_half_s']}; talks {float(d['talk_share']):.0%} of the time; longest pauses [at, long]: {str(d['longest_pauses'])[:140]}; first word at {d['first_word_at']}, silent after the last word {d['after_last_word']}\nsays (heard by a machine; songs are written down too): {t[:900]}\n")
    open(os.path.join(out, "numbers.txt"), "w", encoding="utf-8").write("\n".join(T)); print(len(T), "videos ->", out)
if __name__ == "__main__": main(*sys.argv[1:])
