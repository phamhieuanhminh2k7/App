exec(open('research/night of roles/fresh trials/t4a/apply.py',encoding='utf-8').read())
from PIL import Image
with safe.heavy("fresh trial t4a: stills"):
    ims=[pic("v4",round(s*30),.6).crop((0,250,360,700)) for s in (20.0,20.5,21.2)]
S=Image.new("RGB",(1100,450),(120,120,120))
for i,im in enumerate(ims): S.paste(im,(i*370,0))
S.save(T+"out/bird.png")
