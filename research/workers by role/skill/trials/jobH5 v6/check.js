const fs=require("fs"),vm=require("vm"),path=require("path");
const C=["sky","white","black","grey","darkgrey","blue","lightblue","navy","green","darkgreen","brown","red","orange","yellow","beige"];
const PL=["rain","hills","reservoir","works","tower","house1","house2","house3","factory","sewage","river"];
const H=["house1","house2","house3"];
const PIPES={p_stream:[["hills"],["reservoir"]],p_intake:[["reservoir"],["works"]],p_lift:[["works"],["tower"]],p_houses:[["tower"],H],p_factory:[["tower"],["factory"]],p_leak:null,p_drain:[H,["sewage"]],p_waste:[["factory"],["sewage"]],p_out:[["sewage"],["river"]]};
const LINES=[[0,4.5],[4.5,9],[9,13.5],[13.5,18.5],[18.5,23],[23,27.5],[27.5,32],[32,37],[37,42],[42,47],[47,52],[52,56],[56,60]];
const SPEAK=[["rain","hills"],["reservoir","gauge_res"],["reservoir"],["works"],["tower","gauge_tower"],H,H,["factory"],["p_leak"],["sewage"],["sewage","river"],["tower","gauge_tower"],[]];
const FLOW={2:["p_stream"],3:["p_intake"],4:["p_intake"],5:["p_lift"],6:["p_houses"],7:["p_houses"],8:["p_factory"],9:["p_leak"],10:["p_drain","p_waste"],11:["p_out"],12:["p_lift"]};
const NUM={lbl_in:["900,000",9.0,3],lbl_houses:["500,000",28.5,7],lbl_factory:["300,000",34.5,8],lbl_lost:["100,000",37.5,9]};
function load(file){ if(file.endsWith(".json")){const kit=require("./kit.js");return kit(JSON.parse(strip(fs.readFileSync(file,"utf8"))));}
  const box={Math,JSON,Array,Object,Number,String,console:{log(){}}};vm.createContext(box);vm.runInContext(strip(fs.readFileSync(file,"utf8"))+"\n;this.__f=frame;",box,{timeout:5000});
  return t=>{box.__t=t;return JSON.parse(vm.runInContext("JSON.stringify(__f(__t))",box,{timeout:2000}))}; }
function strip(s){const m=s.match(/```[a-z]*\n([\s\S]*?)```/);return (m?m[1]:s).trim();}
const tw=it=>0.55*it.size*String(it.text).length;
function bbox(it){ if(it.type==="rect")return [it.x,it.y,it.x+it.w,it.y+it.h];
  if(it.type==="circle")return [it.x-it.r,it.y-it.r,it.x+it.r,it.y+it.r];
  if(it.type==="text")return [it.x-tw(it)/2,it.y-it.size/2,it.x+tw(it)/2,it.y+it.size/2];
  const xs=it.pts.map(p=>p[0]),ys=it.pts.map(p=>p[1]);return [Math.min(...xs),Math.min(...ys),Math.max(...xs),Math.max(...ys)];}
const uni=(a,b)=>a?[Math.min(a[0],b[0]),Math.min(a[1],b[1]),Math.max(a[2],b[2]),Math.max(a[3],b[3])]:b;
const hit=(a,b,m=0)=>a[0]<b[2]-m&&b[0]<a[2]-m&&a[1]<b[3]-m&&b[1]<a[3]-m;
function segd(p,a,b){const dx=b[0]-a[0],dy=b[1]-a[1],l=dx*dx+dy*dy;let u=l?((p[0]-a[0])*dx+(p[1]-a[1])*dy)/l:0;u=Math.max(0,Math.min(1,u));return Math.hypot(p[0]-a[0]-u*dx,p[1]-a[1]-u*dy);}
const lined=(p,pts)=>Math.min(...pts.slice(1).map((q,i)=>segd(p,pts[i],q)));
const boxd=(p,b)=>Math.hypot(Math.max(b[0]-p[0],0,p[0]-b[2]),Math.max(b[1]-p[1],0,p[1]-b[3]));
function samples(pts){const o=[];for(let i=1;i<pts.length;i++){const a=pts[i-1],b=pts[i],n=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/8)+1;for(let k=0;k<=n;k++)o.push([a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n]);}return o;}
const scr=(b,c)=>{const s=1080/c.w,x0=c.x-c.w/2,y0=c.y-c.w*16/18;return [(b[0]-x0)*s,(b[1]-y0)*s,(b[2]-x0)*s,(b[3]-y0)*s];};
function check(file,opt={}){
 const F={},add=(k,t,msg)=>{if(!F[k])F[k]={t,msg,n:0};F[k].n++;};
 let fr;try{fr=load(file)}catch(e){return ["does not load: "+e.message.slice(0,200)]}
 const S=[];for(let i=0;i<240;i++){const t=i*0.25;let f;try{f=fr(t);if(!f||!f.camera||!Array.isArray(f.items))throw Error("frame() must return {camera,items}");
   for(const n of ["x","y","w"])if(!isFinite(f.camera[n]))throw Error("camera."+n+" is not a number");
   for(const it of f.items){if(!["rect","circle","poly","line","text"].includes(it.type))throw Error("unknown type "+it.type);if(it.type==="text"&&(it.text===undefined||!isFinite(it.size)))throw Error("text item needs text and size");const b=bbox(it);if(b.some(v=>!isFinite(v)))throw Error("NaN or missing number in item "+it.id);}
  }catch(e){return [`t=${t}: error: ${e.message.slice(0,200)}`]} S.push({t,f});}
 let first={};
 for(const {t,f} of S){
  const P={},I={};for(const it of f.items){if(it.thing){P[it.thing]=uni(P[it.thing],bbox(it));(P[it.thing+"#"]=P[it.thing+"#"]||{n:0}).n++;}I[it.id]=it;for(const k of ["fill","stroke"])if(it[k]&&it[k]!=="none"&&!C.includes(it[k]))add("colour "+it[k],t,`colour "${it[k]}" is not in the list`);}
  f.P=P;f.I=I;
  for(const p of PL){if(!P[p]){add("missing "+p,t,`no shape with thing "${p}"`);continue;}if(P[p+"#"].n<3)add("few "+p,t,`${p} has fewer than 3 shapes`);
    if(p!=="rain"){if(!first[p])first[p]=P[p];else if(P[p].some((v,i)=>Math.abs(v-first[p][i])>3))add("moves "+p,t,`${p} moves or changes its box`);}}
  const pl=PL.filter(p=>P[p]);for(let i=0;i<pl.length;i++)for(let j=i+1;j<pl.length;j++){const a=pl[i],b=pl[j];if((a==="rain"&&b==="hills")||(opt.towerOnHills&&a==="hills"&&b==="tower"))continue;if(hit(P[a],P[b],4))add(`overlap ${a}/${b}`,t,`boxes of ${a} [${P[a].map(Math.round)}] and ${b} [${P[b].map(Math.round)}] overlap`);}
  for(const [id,e] of Object.entries(PIPES)){const q=I[id];if(!q||q.type!=="line"||!q.pts||q.pts.length<2){add("nopipe "+id,t,`pipe ${id} (type line) missing`);continue;}
    const a=q.pts[0],z=q.pts[q.pts.length-1];
    if(e){[[a,e[0],"starts"],[z,e[1],"ends"]].forEach(([pt,names,w])=>{if(!names.some(n=>P[n]&&boxd(pt,P[n])<=80))add(`${w} ${id}`,t,`${id} ${w} at ${pt.map(Math.round)}, not within 80 of ${names.join("/")}`);});}
    else if(!["p_houses","p_factory","p_lift"].some(n=>I[n]&&I[n].pts&&lined(a,I[n].pts)<=30))add("leakstart",t,"p_leak does not start on p_houses, p_factory or p_lift");
    const own=e?[...e[0],...e[1]]:["tower","works","factory",...H];
    for(const pt of samples(q.pts))for(const n of pl)if(!own.includes(n)&&n!=="rain"&&pt[0]>P[n][0]+4&&pt[0]<P[n][2]-4&&pt[1]>P[n][1]+4&&pt[1]<P[n][3]-4&&!(opt.towerOnHills&&n==="hills"&&e&&[...e[0],...e[1]].includes("tower")))add(`thru ${id} ${n}`,t,`pipe ${id} runs through ${n}`);
  }
  f.D={};for(const it of f.items){const m=String(it.id).match(/^drop-(p_[a-z]+)-(\d+)/);if(!m)continue;(f.D[m[1]]=f.D[m[1]]||[]).push(it);const q=I[m[1]];if(q&&q.pts&&it.type==="circle"&&lined([it.x,it.y],q.pts)>20)add("offpipe "+m[1],t,`a drop of ${m[1]} is ${Math.round(lined([it.x,it.y],q.pts))} units off its pipe`);}
  for(const g of ["gauge_res","gauge_tower"]){const q=I[g];if(!q||!(q.level>=0&&q.level<=1))add("nogauge "+g,t,`${g} missing or level outside 0..1`);}
  for(const it of f.items){if(it.type!=="text")continue;const sb=scr(bbox(it),f.camera);const vis=hit(sb,[0,0,1080,1920]);
    const nums=String(it.text).match(/\d[\d,.]*\d|\d/g)||[];for(const n of nums){const k=Object.keys(NUM).find(k=>NUM[k][0]===n);if(!k)add("digits "+n,t,`digits "${n}" are not one of the four numbers`);else if(t<NUM[k][1]-0.3&&(vis||!opt.hiddenOk))add("early "+n,t,`${n} is on screen before the voice says it (second ${NUM[k][1]})`);}
    if(!vis)continue;
    if(it.size*1080/f.camera.w<32)add("small "+it.id,t,`words ${it.id} are ${Math.round(it.size*1080/f.camera.w)} screen px, under 32`);
    for(const p of pl)if(p!=="rain"&&hit(bbox(it),P[p],3))add(`onplace ${it.id} ${p}`,t,`words ${it.id} [${bbox(it).map(Math.round)}] lie on ${p} [${P[p].map(Math.round)}]`);
    for(const id in PIPES){const q=I[id];if(q&&q.pts&&samples(q.pts).some(pt=>{const b=bbox(it);return pt[0]>b[0]&&pt[0]<b[2]&&pt[1]>b[1]&&pt[1]<b[3]}))add(`onpipe ${it.id} ${id}`,t,`words ${it.id} lie on pipe ${id}`);}
    for(const o of f.items)if(o!==it&&o.type==="text"&&o.id<it.id&&hit(bbox(it),bbox(o),2))add(`wordswords ${it.id}`,t,`words ${it.id} and ${o.id} overlap`);
  }
 }
 const at=t=>S[Math.min(239,Math.round(t*4))];
 LINES.forEach(([a,b],i)=>{const n=i+1;
  for(const t of [(a+b)/2,b-0.5]){const {f}=at(t);for(const s of SPEAK[i]){const bx=f.P[s]||(f.I[s]&&bbox(f.I[s]));if(!bx)continue;const sb=scr(bx,f.camera);
     if(sb[0]<-2||sb[1]<-2||sb[2]>1082||sb[3]>1582)add(`cam ${n} ${s}`,t,`line ${n}: ${s} is not wholly on screen above y 1580 (screen box ${sb.map(Math.round)})`);
     else if(!s.startsWith("gauge")&&Math.max(sb[2]-sb[0],sb[3]-sb[1])<180)add(`camsmall ${n} ${s}`,t,`line ${n}: ${s} is only ${Math.round(Math.max(sb[2]-sb[0],sb[3]-sb[1]))} screen px`);}}
  for(const p of FLOW[n]||[]){const ds=[];for(let t=a+0.5;t<b-0.3;t+=0.25)ds.push(at(t).f.D[p]||[]);const on=ds.filter(d=>d.length).length;
     if(on<ds.length*0.6)add(`noflow ${n} ${p}`,(a+b)/2,`line ${n}: no drops on ${p}`);else{const m=Math.floor(ds.length/2);if(JSON.stringify(ds[m].map(d=>[d.x,d.y]))===JSON.stringify(ds[m+1].map(d=>[d.x,d.y])))add("still "+p,(a+b)/2,`drops of ${p} do not move`);}}
 });
 const lv=(g,t)=>{const q=at(t).f.I[g];return q?q.level:0};
 if(lv("gauge_res",8.75)-lv("gauge_res",4.5)<0.099)add("resrise",4.5,"reservoir does not rise by 0.1 in line 2");
 for(const [a,b,n] of [[18.5,22.75,5],[52,55.75,12]])if(lv("gauge_tower",b)-lv("gauge_tower",a)<0.199)add("towrise "+n,a,`tower does not rise by 0.2 in line ${n}`);
 if(lv("gauge_tower",23)-lv("gauge_tower",42)<0.199)add("towfall",23,"tower does not fall by 0.2 from second 23 to 42");
 for(let i=1;i<240;i++){const t=i*0.25,D=S[i].f.D,E=S[i-1].f.D,has=p=>D[p]||E[p];
  for(const [g,inn,out] of [["gauge_res",["p_stream"],["p_intake"]],["gauge_tower",["p_lift"],["p_houses","p_factory"]]]){const d=lv(g,t)-lv(g,t-0.25),i_=inn.some(has),o=out.some(has);
    if(d<-0.002&&i_&&!o)add("fallsin "+g,t,`${g} falls while water only comes in`);if(d>0.002&&o&&!i_)add("risesout "+g,t,`${g} rises while water only goes out`);
    if(g==="gauge_tower"&&Math.abs(d)>0.002&&!i_&&!o)add("nodrops "+g,t,`${g} changes with no drops flowing in or out`);}}
 for(const [k,[n,say,ln]] of Object.entries(NUM))for(const [t,l] of [[LINES[ln-1][1]-0.25,ln],[58,13]]){const {f}=at(t),q=f.I[k];if(!q||q.type!=="text"||!String(q.text).includes(n)){add(`nonum ${k} ${l}`,t,`line ${l}: ${k} with ${n} is not there`);continue;}const sb=scr(bbox(q),f.camera);if(sb[0]<0||sb[1]<0||sb[2]>1080||sb[3]>1580)add(`numoff ${k} ${l}`,t,`line ${l}: ${n} is not wholly on screen above y 1580 (screen box ${sb.map(Math.round)})`);}
 LINES.forEach(([a,b],i)=>{for(const t of [(a+b)/2,b-0.5]){const {f}=at(t);for(const q of f.items){if(q.type!=="text")continue;const sb=scr(bbox(q),f.camera);if(hit(sb,[0,0,1080,1920])&&(sb[0]<0||sb[1]<0||sb[2]>1080||sb[3]>1580))add(`cut ${q.id} ${i+1}`,t,`line ${i+1}: words ${q.id} are cut by the edge of the screen or lie in the subtitle strip`);}}});
 for(const k of Object.keys(NUM)){const {f}=at(58),q=f.I[k];if(q&&q.type==="text"&&q.size*1080/f.camera.w<46)add("point "+k,58,`line 13 is the point of the video: ${k} is only ${Math.round(q.size*1080/f.camera.w)} screen px, at least 46`);}
 {const {f}=at(58),H3=["house1","house2","house3"];const own={lbl_in:["reservoir","works","p_intake","p_stream"],lbl_houses:[...H3,"p_houses"],lbl_factory:["factory","p_factory"],lbl_lost:["p_leak"]};
  for(const k in own){const q=f.I[k];if(!q||q.type!=="text")continue;const b=bbox(q);const gap=n=>{const x=f.P[n];if(x)return Math.hypot(Math.max(x[0]-b[2],b[0]-x[2],0),Math.max(x[1]-b[3],b[1]-x[3],0));const l=f.I[n];if(!l||!l.pts)return 1e9;return Math.min(...samples(l.pts).map(pt=>boxd(pt,b)));};
   const mine=Math.min(...own[k].map(gap));const other=PL.filter(n=>n!=="rain"&&!own[k].includes(n)&&f.P[n]).map(n=>[gap(n),n]).sort((u,v)=>u[0]-v[0])[0];if(other&&mine>other[0]+40)add("far "+k,58,`${k} stands ${Math.round(mine)} from what it counts but ${Math.round(other[0])} from ${other[1]}: it reads as that one's number`);}}
 for(let t=0;t<=56;t+=4){const s=x=>JSON.stringify([at(x).f.camera,at(x).f.items]);if([1,2,3,3.75].every(d=>s(t+d)===s(t)))add("dead",t,"nothing changes for 4 s");}
 return Object.entries(F).map(([k,v])=>`t=${v.t}: ${v.msg}`);
}
module.exports={check,load,strip,bbox,scr,LINES};
if(require.main===module){const r=check(process.argv[2],{towerOnHills:process.argv.includes("--hills")});console.log(r.length+" faults");console.log(r.slice(0,60).join("\n"));}
