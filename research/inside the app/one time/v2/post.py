"""subtitles, labels, a light grade, blur at the edges on fast shots, voice"""
import sys,os,io,json,zipfile,subprocess
from shots import *
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance,ImageChops
from concurrent.futures import ThreadPoolExecutor
Z=zipfile.ZipFile(os.path.expanduser("~/.gradle/caches/fabric-loom/26.4.1/minecraft-client.jar"))
A=Image.open(io.BytesIO(Z.read("assets/minecraft/textures/font/ascii.png"))).convert("RGBA").split()[3]; C=A.width//16
def glyph(c):
    o=ord(c) if ord(c)<128 else 63; g=A.crop((o%16*C,o//16*C,o%16*C+C,o//16*C+C)); b=g.getbbox(); return g.crop((0,0,(b[2] if b else 3),C))
def text(t,k,col=(255,255,255)):
    gs=[glyph(c) for c in t]; W=sum(g.width+1 for g in gs); m=Image.new("L",(W+3,C+3)); x=1
    for g in gs: m.paste(g,(x,1)); x+=g.width+1
    m=m.resize((m.width*k,m.height*k),0); im=Image.new("RGBA",m.size)
    e=m.filter(ImageFilter.MaxFilter(k//2*2+1)); im.paste((0,0,0,255),mask=e)
    sh=ImageChops.offset(m,k,k); im.paste((40,40,48,255),mask=sh); im.paste(col+(255,),mask=m); return im
SUB={}
def plan():
    for l,W in WD.items():
        i=0; n=len(W)-1
        while i<n:
            j=i+1
            if j<n and len(W[i][0]+W[j][0])<=10 and W[i][0][-1] not in ",." : j+=1
            t=" ".join(q[0] for q in W[i:j]); a=W[i][1]; b=W[j][1] if j<n else W[n][1]+4
            for f in range(a,max(a+1,b)): SUB[f]=(t,f-a)
            i=j
plan()
FAST={"s01":1,"s02":0,"s14":1,"s19":0}
def shot_of(f):
    n=SH[0][1]
    for q in SH:
        if q[0]<=f: n=q[1]
    return n
L={}
for q in SH:
    p=f"{OUT}/lab/{q[1]}.json"
    if os.path.exists(p): L.update({int(a):b for a,b in json.load(open(p)).items()})
c0=w(8,2)-30
for f in range(max(c0,w(8,0)-2),w(8,5)-1): L[f]=[[f"{min(73,round(2.4243*(f-c0)))} blocks",360,330,f-w(8,0)+3,1.5]]
for f in list(L):
    for q in L[f]:
        if q[0]=="28.8 km/h": q[2]-=130
        if q[0]=="72.7 m": q[1],q[2]=250,300
    L[f]=[q for q in L[f] if not(q[0]=="44.7 km/h" and (q[1]>690 or q[1]<0 or f>w(6,5)))]
yy,xx=np.mgrid[0:1280,0:720]; RR=np.clip((np.hypot((xx-360)/360,(yy-600)/680)-.55)/.6,0,1); VG=(1-.20*np.clip(np.hypot((xx-360)/420,(yy-640)/760)-.55,0,1))[...,None]
MASK=Image.fromarray((RR*255).astype("uint8"))
def one(f):
    im=Image.open(f"{OUT}/film/f{f:05d}.png").convert("RGB"); s=shot_of(f)
    if FAST.get(s):                               # radial streaks at the edges only
        acc=np.zeros((1280,720,3),np.float32)
        for i in range(7):
            z=1+i*.018; w_,h_=720/z,1280/z; cx,cy=360,560; x0=cx-cx/z; y0=cy-cy/z
            acc+=np.asarray(im.transform((720,1280),Image.EXTENT,(x0,y0,x0+w_,y0+h_),Image.BILINEAR),np.float32)
        im=Image.composite(Image.fromarray((acc/7).astype("uint8")),im,MASK)
    im=ImageEnhance.Color(im).enhance(1.14); im=ImageEnhance.Contrast(im).enhance(1.06)
    im=Image.fromarray(np.clip(np.asarray(im,np.float32)*VG,0,255).astype("uint8"))
    for t,x,y,age,size in L.get(f,[]):
        g=text(t,max(4,round(5*size)),(255,221,74)); p=min(1.12,.35+.2*age) if age<5 else 1
        g=g.resize((max(1,round(g.width*p)),max(1,round(g.height*p))),0)
        x=min(max(x,g.width//2+14),706-g.width//2); y=min(max(y,150),690)
        im.paste(g,(round(x-g.width/2),round(y-g.height)),g)
        d=ImageDraw.Draw(im); h=g.width/2*min(1,age/8); d.rectangle((x-h,y+4,x+h,y+9),fill=(255,255,255),outline=(20,20,20))
        for e in(-1,1): d.rectangle((x+e*h-3,y-5,x+e*h+3,y+18),fill=(255,255,255),outline=(20,20,20))
    if f in SUB:
        t,age=SUB[f]; k=9
        while text(t,k).width>660: k-=1
        g=text(t,k); p=[.8,1.08][age] if age<2 else 1
        g=g.resize((round(g.width*p),round(g.height*p)),0); im.paste(g,(360-g.width//2,(785 if f<w(11,0) else 1050)-g.height//2),g)
    im.save(f"{OUT}/done/f{f:05d}.png",compress_level=1)
if __name__=="__main__":
    os.makedirs(OUT+"/done",exist_ok=True); miss=[f for f in range(1,TOTAL+1) if not os.path.exists(f"{OUT}/film/f{f:05d}.png")]; print("missing",len(miss),miss[:5])
    if not miss:
        with ThreadPoolExecutor(6) as e: list(e.map(one,range(1,TOTAL+1)))
        V_=sys.argv[1]; O="research/inside the app/one time/v2/"
        subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate","30","-i",OUT+"/done/f%05d.png","-i",V_,"-map","0:v","-map","1:a","-threads","6","-c:v","libx264","-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-t",f"{TOTAL/30:.3f}","-movflags","+faststart",O+"film.mp4"],check=True)
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i",O+"film.mp4","-threads","6","-vf","fps=1,scale=216:-1,tile=9x4","-frames:v","1",O+"sheet.png"],check=True)
        import shutil; shutil.copy(O+"sheet.png",LOOK+"/final.png"); print("ok")
