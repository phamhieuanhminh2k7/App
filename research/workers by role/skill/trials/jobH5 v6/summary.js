const {load,bbox,scr,LINES}=require("./check.js");const fr=load(process.argv[2]);const r=b=>b.map(Math.round);
const f0=fr(30),P={};for(const it of f0.items){if(it.thing){const b=bbox(it),a=P[it.thing];P[it.thing]=a?[Math.min(a[0],b[0]),Math.min(a[1],b[1]),Math.max(a[2],b[2]),Math.max(a[3],b[3])]:b;}}
console.log("PLACES [x0,y0,x1,y1]:",JSON.stringify(Object.fromEntries(Object.entries(P).map(([k,v])=>[k,r(v)]))));
console.log("PIPES:",JSON.stringify(f0.items.filter(i=>i.type==="line"&&i.id.startsWith("p_")).map(i=>[i.id,i.pts.map(r)])));
LINES.forEach(([a,b],i)=>{const f=fr(b-0.5),I=Object.fromEntries(f.items.map(x=>[x.id,x]));
 const seen=Object.entries(P).filter(([n,bx])=>{const s=scr(bx,f.camera);return s[2]>0&&s[0]<1080&&s[3]>0&&s[1]<1920}).map(([n,bx])=>{const s=scr(bx,f.camera);return n+"("+Math.round(s[2]-s[0])+"px at y "+Math.round((s[1]+s[3])/2)+")"});
 console.log(`line ${i+1} ${a}-${b}: on screen ${seen.join(" ")}; flowing ${[...new Set(f.items.filter(x=>x.id&&x.id.startsWith("drop-")).map(x=>x.id.split("-")[1]))]}; tank levels res ${(I.gauge_res.level).toFixed(2)} tower ${I.gauge_tower.level.toFixed(2)}; words ${f.items.filter(x=>x.type==="text").map(x=>x.text+"@"+r(scr(bbox(x),f.camera))).join(" | ")}`);});
