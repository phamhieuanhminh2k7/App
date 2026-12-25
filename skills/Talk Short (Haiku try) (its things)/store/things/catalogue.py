# The sheet of the things (free, no model):  python engine/kinds/talk/things/catalogue.py [name ...]   -> catalogue.jpg beside this file (or, with names, the given pictures into cache/things/)
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")); sys.path.insert(0, os.path.join(APP, "engine"))
import bench as B, safe
from PIL import Image
def sheet(names=None, folder=HERE, out=None, size=(960, 960)):
    """every thing of a folder of things, lit on paper -> (the sheet, what the page said). folder: where the .js files lie"""
    names = names or sorted(f[:-3] for f in os.listdir(folder) if f.endswith(".js")); d = os.path.join(APP, "cache", "things"); os.makedirs(d, exist_ok=True); stage = "file:///" + os.path.join(HERE, "..", "stage").replace("\\", "/") + "/"; page = os.path.join(d, f"sheet{os.getpid()}.html")
    J = "".join(f'<script src="{stage}{f}.js"></script>' for f in ("gl", "geo", "text", "map", "thing"))
    safe.write_text(page, f"""<!doctype html><meta charset=utf-8><meta name="camera" content="gpu"><style>body{{margin:0;background:#000}}canvas{{position:absolute;left:0;top:0}}</style><body><script>const TALK={{w:{size[0]},h:{size[1]}}};</script>{J}<script>
const L={json.dumps(names)};TH.base="file:///"+{json.dumps(folder.replace(chr(92), "/"))}+"/";
window.ready=(async()=>{{await fontsReady;floorMesh.m=makeFloor()}})();
window.seek=async t=>{{const n=L[Math.round(t*30)],S=[];await TH.load([n]);const d=TH.info(n),[w,h,p]=d.size,r=Math.max(w,h,p*.8)*.62,cy=d.origin=='feet'?h/2:d.origin=='hang'?-h/2:0,lie=h<.3*w&&p>.5*w,hang=d.origin!='feet';
 const lift=hang?h/2-cy+.02*h:0,c=[0,cy+lift,0],eye=lie?[0,r*3.4,r*2.6]:hang?[0,cy+lift,r*4.6]:[r*1.8,cy+r*1.1,r*4.0];
 gather(0,{{a:0,b:1,n:()=>48,post:()=>({{vig:.3}}),draw(){{full(pBack,{{uC:[.708,.706,.716],uCam:[0,0,1,0],uT:.6}});
  const s={{key:{{d:[-.62,1.15,.55],c:[.83,.82,.81],r:.10}},sky:[.345,.345,.36],amb:[.05,.05,.052],pap:[.70,.70,.71],eye,tgt:c,fov:.42,c,r:r*2.2,near:r*.05,floor:!hang}};
  s.objs=TH.objs(n,M4.T(0,lift,0),{{eye,says:d.writes?['my','parents']:[],state:d.states&&d.states.tight?{{tight:1}}:{{}},from:[-.5,-.1,0],to:[.5,-.1,0]}});scene(s)}}}})}};
</script>"""); F = [os.path.join(d, n + ".jpg") for n in names]
    r = B.camera(d, page, [{"t": k / 30, "file": f} for k, f in enumerate(F)], *size, moves=True, wait=400); im = B.board([[(f, n) for f, n in list(zip(F, names))[k:k + 6]] for k in range(0, len(F), 6)], min(6, len(F)), 300); im.save(out or os.path.join(HERE, "catalogue.jpg"), quality=88); os.remove(page); return out or os.path.join(HERE, "catalogue.jpg"), r["said"]
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with safe.heavy("drawing the shelf of things", sort="stills"): im, said = sheet(sys.argv[1:] or None, out=os.path.join(APP, "cache", "things", "some.jpg") if sys.argv[1:] else None)
    print(os.path.basename(im), said)
