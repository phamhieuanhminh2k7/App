# python stills.py HOME out.png  way:file [way:file ...]   (b:rows,drawings   a|c:file   suffix @archive)
import sys, json
H=sys.argv[1]; sys.path.insert(0,"engine"); sys.path.insert(0,H)
import safe
from PIL import Image, ImageDraw, ImageFont
from heist import *
from rows import compile_rows
MOMENTS=[2.5,16,27,41,56,59.5]
def scene(spec,job):
    way,files=spec.split(":",1)
    if way.startswith("b"):
        r,d=files.split(","); return compile_rows(job,load(f"{H}/{r}"),load(f"{H}/{d}")["drawings"])[0]
    return compile_free(job,load(f"{H}/{files}"))
def sheet(out,rows,W=270,H_=480,home="gallery"):
    J=Job(home)
    with safe.heavy("stills of a test animation"):
        font=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",18)
        im=Image.new("RGB",(W*6+7*6,(H_+44)*len(rows)+6),"#ffffff"); g=ImageDraw.Draw(im)
        for r,(label,spec) in enumerate(rows):
            S=scene(spec,J); y=r*(H_+44)+6
            g.text((8,y+8),label+"   |   "+"   ".join(f"{t:g} s" for t in MOMENTS),font=font,fill="#000000")
            for k,t in enumerate(MOMENTS): im.paste(draw(J,S,t).resize((W,H_)),(6+k*(W+6),y+36))
        im.save(out)
if __name__=="__main__": sheet(sys.argv[2],[(a,a) for a in sys.argv[3:]])
