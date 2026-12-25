# things.json out of the .js files themselves (free):  python engine/kinds/talk/things/listing.py [folder]
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def listing(folder=HERE):
    """{name: {about, size, origin, states, colours, writes, files}}; a file that cannot be read is told"""
    js = r"""const fs=require('fs'),p=require('path'),d=process.argv[1],out={};
const THING=(n,x)=>{out[n]={about:x.about,size:x.size,origin:x.origin,states:x.states||{},colours:x.colours||[],...(x.writes?{writes:x.writes}:{}),files:F}};let F;
const PICTURE=(n,about,file,hx,hy,k,size,origin='feet')=>THING(n,{about,size,origin});
for(const f of fs.readdirSync(d).filter(f=>f.endsWith('.js'))){const n=f.slice(0,-3);F=[f];if(fs.existsSync(p.join(d,n)))F.push(...fs.readdirSync(p.join(d,n)).map(q=>n+'/'+q));try{eval(fs.readFileSync(p.join(d,f),'utf8'))}catch(e){out[n]={broken:String(e.message)}}}
console.log(JSON.stringify(out))"""
    r = subprocess.run(["node", "-e", js, folder], capture_output=True, text=True, encoding="utf-8", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)); T = json.loads(r.stdout)
    with open(os.path.join(folder, "things.json"), "w", encoding="utf-8", newline="\n") as h: json.dump(T, h, ensure_ascii=False, indent=1)
    return T
if __name__ == "__main__":
    for n, x in listing(sys.argv[1] if len(sys.argv) > 1 else HERE).items(): print(n, "|", x.get("broken") or x["size"], len(x.get("files", [])))
