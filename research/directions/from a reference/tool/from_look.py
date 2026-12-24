"""The same evidence as apart.py leaves, put together from what research/raw to short/tool/analyse.py measured before (raw-work/look): no film is opened, so nobody has to wait for the PC.
  python from_look.py <person> <first letters of the id> <out folder>"""
import glob, json, os, sys
from PIL import Image
L = "C:/Users/Quan/raw-work/look/"
def main(who, vid, out):
    os.makedirs(out, exist_ok=True); a = next(x for x in json.load(open(f"{L}{who}/facts.json", encoding="utf-8")) if x["id"].startswith(vid)); w0, h0 = map(int, a["size"].split("x")); tall = h0 > w0; T = json.load(open(glob.glob(f"{L}{who}/{vid}*.words.json")[0], encoding="utf-8")); json.dump(T, open(out + "/words.json", "w"))
    assert a["length"] < 200; w = 200 if tall else 300; h = round(w * h0 / w0 / 2) * 2; cols = 10 if tall else 6; per = 40 if tall else 36; S = []
    for f in sorted(glob.glob(f"{L}{who}/{vid}* sheet *.jpg"), key=lambda f: int(f.split()[-1][:-4])):
        im = Image.open(f).convert("RGB"); n = int(f.split()[-1][:-4]) - 1
        for k in range(per):
            if n * per + k < a["length"]: x, y = k % cols * (w + 3), k // cols * (h + 3); S.append(im.crop((x, y, x + w, y + h)))
    step = 1 if len(S) <= 75 else 2; S = S[::step]; c = 7 if tall else 5; r = 4 if tall else 5
    for n in range(0, min(len(S), 4 * c * r), c * r):
        P = Image.new("RGB", (c * (w + 3), r * (h + 3)), "white"); [P.paste(im, (k % c * (w + 3), k // c * (h + 3))) for k, im in enumerate(S[n:n + c * r])]; P.save(f"{out}/sheet {n // (c * r) + 1}.jpg", quality=85)
    cuts = glob.glob(f"{L}{who}/{vid}* cuts.jpg"); cuts and Image.open(cuts[0]).save(out + "/moves.jpg", quality=85); rows = {}
    for q in T: rows.setdefault(int(q[1]), []).append(q[0])
    u = a.get("between_under_speech")
    E = [f"LENGTH {a['length']} s; {a['size']} ({'upright' if tall else 'wide'})", f"CUTS seen by code (hard ones only; a soft join is missed): {a['cuts']}, one every {a['shot_mean']} s; at {a['cut_at']}", f"A FACE is found on {a['face_seen_share']:.0%} of the stills, usually {a['face_size_share_of_frame']:.0%} of the picture large",
         f"WORDS HEARD {a.get('words', 0)} ({a.get('words_a_minute', 0)} a minute); first at {a.get('first_word_at')} s, after the last one {a.get('after_last_word')} s; silences of the voice, longest [at, seconds]: {a.get('longest_pauses')}",
         f"BETWEEN THE WORDS it is {u} dB quieter than the voice (over 35: silence; 15 to 35: a room or a place; under 12: music, wind or a machine lies under it)" if u is not None else "BETWEEN THE WORDS: could not be measured, the voice hardly ever pauses",
         "WHAT IS SAID (a machine heard it: names and songs may be wrong), by second:\n" + ("\n".join(f"{t:>4} s  {' '.join(v)}" for t, v in sorted(rows.items())) or "nobody speaks")]
    open(out + "/evidence.txt", "w", encoding="utf-8", newline="\n").write("\n".join(E) + "\n"); print("DONE", out, len(S), "stills")
if __name__ == "__main__": main(*sys.argv[1:4])
