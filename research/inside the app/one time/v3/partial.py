import finish as F, menu, subprocess, os
from PIL import Image
if __name__ == "__main__":
    n = [f for s in F.Q.SH if s.__name__ in ("s01","s02","s03","s04","s05","s06","s07","s08","s10","s11","s13") for f in range(s.a, s.b + 1)]
    print("menu pictures among them:", len(menu.bad([f"{F.OUT}/full/f{f:05d}.png" for f in n])))
    os.makedirs(F.OUT + "/part", exist_ok=True)
    for i, f in enumerate(n): F.paint(f); os.replace(f"{F.OUT}/done/f{f:05d}.png", f"{F.OUT}/part/f{i+1:05d}.png")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate","30","-i",F.OUT+"/part/f%05d.png","-frames:v",str(len(n)),"-c:v","libx264","-threads","6","-pix_fmt","yuv420p","-crf","17",F.D+"PARTIAL 11 of 21 shots, silent.mp4"],check=True)
    k = list(range(1, len(n)+1, 30)); s = Image.new("RGB", (1800, 320*-(-len(k)//10)))
    for i, f in enumerate(k): s.paste(Image.open(f"{F.OUT}/part/f{f:05d}.png").resize((180,320)), (180*(i%10), 320*(i//10)))
    s.save(F.D+"PARTIAL sheet.png"); s.save("C:/Users/Quan/mc-film/out/ot/v3 look/PS.png"); print(len(n), "pictures")
