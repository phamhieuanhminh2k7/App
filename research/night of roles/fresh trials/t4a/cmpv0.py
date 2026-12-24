import sys, subprocess, numpy as np, io
sys.path.insert(0,"engine"); sys.path.insert(0,"research/night of roles/fresh trials/t4a/code"); sys.path.insert(0,"tools")
import safe, kin, stage
from PIL import Image
T="research/night of roles/fresh trials/t4a/"
with safe.heavy("fresh trial t4a: stills"):
    F=kin.Film(T+"code/runs/v0/score.json")
    for sec in (1.5,14.5,17.5,20.5):
        f=round(sec*30)
        raw=subprocess.run(["ffmpeg","-v","error","-i",T+"original video.mp4","-vf",f"select=eq(n\\,{f}),scale=324:576","-frames:v","1","-f","image2pipe","-vcodec","png","-"],capture_output=True).stdout
        a=np.asarray(Image.open(io.BytesIO(raw)).convert("RGB"),float)
        p=F.picture(f,.3,blur=False); p=Image.fromarray(np.clip(p,0,255).astype(np.uint8)) if not isinstance(p,Image.Image) else p
        b=np.asarray(p.convert("RGB").resize((324,576)),float)
        print(sec, float(np.abs(a-b).mean()))
