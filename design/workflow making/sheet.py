"""The two sheets from the pictures in shots/ (1280 wide): two pictures a row, each with the number of its step."""
import pathlib
from PIL import Image, ImageDraw, ImageFont
H = pathlib.Path(__file__).resolve().parent; W, HH, G, T = 1280, 720, 36, 74; f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 44)
S = [("1", "1  Empty"), ("2", "2  References given"), ("3", "3  Taken apart"), ("4", "4  The workflow appears"), ("5", "5  An agent clicked"), ("5r", "5  A resource clicked"), ("6", "6  One change in the chat"), ("7", "7  What he gives"), ("7r", "7  It runs"), ("8", "8  First video"), ("a3", "Admired video: taken apart"), ("a5", "Admired video: guesses to adjust")]
for l in (1, 2):
    R = -(-len(S) // 2); im = Image.new("RGB", (W * 2 + G * 3, R * (HH + T + G) + G), "#000"); d = ImageDraw.Draw(im)
    for i, (s, t) in enumerate(S):
        x, y = G + i % 2 * (W + G), G + i // 2 * (HH + T + G); d.text((x, y), t, font=f, fill="#fff"); im.paste(Image.open(H / "shots" / f"layout {l} step {s} 1280.png").convert("RGB"), (x, y + T))
    im.save(H / f"layout {l}.png", optimize=True); print(im.size)
