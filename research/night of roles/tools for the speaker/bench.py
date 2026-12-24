# Seconds of this PC, measured on 2 seconds of the example: the cut-out at both sizes and both --every, the writing of the files, the face table.
import os, time, sys
import common as c
import cutout, face, prove
np, cv2 = c.np, c.cv2
def main():
    cutter = cutout.Cutter(); out = os.path.expanduser(r"~\raw-work\tools-env\bench"); os.makedirs(out, exist_ok=True)
    for width in (None, 960):
        for every in (1, 2, 3):
            clock = {}; got = list(cutout.stretch(prove.VIDEO, 22.0, 24.0, every, width, cutter=cutter, clock=clock))
            print(f"cut {width or 1920} every {every}: {clock['work'] / len(got):.3f} s a picture ({len(got)} pictures)")
        with c.turn("writing cut-out pictures (bench)"):
            for what, im in (("see-through", cutout.see_through(got[0][1], got[0][2])), ("mask only", (got[0][2] * 255).astype(np.uint8))):
                t = time.perf_counter()
                for k in range(8): data = cv2.imencode(".png", im, [cv2.IMWRITE_PNG_COMPRESSION, 1])[1]; data.tofile(os.path.join(out, "a.png"))
                print(f"write {width or 1920} {what}: {(time.perf_counter() - t) / 8:.3f} s, {len(data) // 1024} KB a picture")
    clock = time.perf_counter(); rows, v = face.run(prove.VIDEO, 22.0, 32.0, look=cutter.faces); print(f"face table of 10 s: {time.perf_counter() - clock:.1f} s (waiting for the lock included)")
    cutter.close()
if __name__ == "__main__": main()
