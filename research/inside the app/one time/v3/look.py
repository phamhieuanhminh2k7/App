import sys
from PIL import Image
r="C:/Users/Quan/mc-film/out/ot/v3 look/"; n=sys.argv[2:]
im=Image.new("RGB",(1890,560*-(-len(n)//2)))
for j,s in enumerate(n): im.paste(Image.open(r+s+".png").resize((945,560)),(945*(j%2),560*(j//2)))
im.save(r+sys.argv[1]+".png")
