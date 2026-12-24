# The edges in motion: a stretch cut every picture, every 2nd and every 3rd; how much the edge shimmers where nothing moved,
# how far the quicker ways are from cutting every picture; sheets of pictures in a row into raw-work.
#   python motion.py NAME FROM TO
import os, sys
import common as c
import cutout, prove
np, cv2 = c.np, c.cv2

def shimmer(masks, greys):
    """of 1000 edge dots whose picture did not change, how many jump by more than a third between two pictures"""
    jumps = still = 0
    for (m0, m1), (g0, g1) in zip(zip(masks, masks[1:]), zip(greys, greys[1:])):
        edge = cv2.dilate(((m1 > 0.1) & (m1 < 0.9)).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        quiet = edge & (cv2.blur(cv2.absdiff(g0, g1), (7, 7)) < 3)
        jumps += int((np.abs(m1 - m0)[quiet] > 0.33).sum()); still += int(quiet.sum())
    return 1000 * jumps / max(1, still), still // max(1, len(masks) - 1)

def main():
    name, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); cutter = cutout.Cutter(); runs = {}
    for every in (1, 2, 3):
        clock = {}; got = list(cutout.stretch(prove.VIDEO, a, b, every, cutter=cutter, clock=clock))
        runs[every] = ([m for _, _, m in got], [f for _, f, _ in got], clock["work"] / len(got))
    frames = runs[1][1]; greys = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames]
    with c.turn("numbers and sheets of the edges in motion"):
        for every, (masks, _, sec) in runs.items():
            j, n = shimmer(masks, greys)
            off = [float((np.abs(m - r) > 0.5).sum()) / (r > 0.5).sum() * 100 for m, r in zip(masks, runs[1][0]) if (r > 0.5).mean() > 0.01]      # pictures with a person in them
            print(f"{name} every {every}: {len(masks)} pictures, {sec:.3f} s a picture, shimmer {j:.1f} of 1000 still edge dots ({n} a picture), differs from every-picture by {np.mean(off):.2f}% of the person (worst picture {max(off):.2f}%)")
        for every in (1, 3):
            cells = [prove.label(cv2.resize(cutout.on_green(f, m), (640, 360), interpolation=cv2.INTER_AREA), str(k)) for k, (f, m) in enumerate(zip(frames, runs[every][0]))]
            prove.sheet(f"motion_{name}_every{every}.jpg", cells, cols=6, w=480)
        raw = [cutter.fine(f, cutter.rough(f)) for f in frames]       # nothing carried, nothing kept: what calming is worth
        print(f"{name} without calming: shimmer {shimmer(raw, greys)[0]:.1f} of 1000")
    cutter.close()
if __name__ == "__main__": main()
