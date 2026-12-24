# Lays drawn objects on the light grey page to look at them:  python look.py out.png file.png ...
import sys
from PIL import Image
def main(out, files, cell=560, cols=4):
    rows = (len(files) + cols - 1) // cols; cols = min(cols, len(files)); S = Image.new("RGB", (cols * cell, rows * cell), (221, 221, 223))
    for i, f in enumerate(files):
        im = Image.open(f).convert("RGBA"); im.thumbnail((cell - 16, cell - 16), Image.LANCZOS)
        S.paste(im, (i % cols * cell + (cell - im.width) // 2, i // cols * cell + (cell - im.height) // 2), im)
    S.save(out)
if __name__ == "__main__": main(sys.argv[1], sys.argv[2:])
