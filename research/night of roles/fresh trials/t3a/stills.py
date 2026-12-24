import sys,subprocess
from check import run,F
from PIL import Image,ImageDraw,ImageFont
T="1,5,9,18.5"
rows=[]
for side,page in (("A",sys.argv[1]),("B",sys.argv[2])):
    d=f"{F}/{side}/stills"; run(f"{F}/{page}",d,T); rows.append([Image.open(f"{d}/{i}.png").convert("RGB").resize((405,720),Image.LANCZOS) for i in range(4)])
W,H=4*405+3*10,2*(720+44)
S=Image.new("RGB",(W,H),"white"); g=ImageDraw.Draw(S); f=ImageFont.truetype("arial.ttf",26)
for r,(row,name) in enumerate(zip(rows,("A: the skill's way","B: one Sonnet alone"))):
    for i,im in enumerate(row):
        x=i*415; y=r*764; S.paste(im,(x,y+44)); g.text((x+6,y+8),f"{name}, {T.split(',')[i]} s",fill="black",font=f)
S.save(f"{F}/{sys.argv[3]}")
