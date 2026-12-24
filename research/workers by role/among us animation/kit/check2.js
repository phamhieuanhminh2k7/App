// node check.js <folder with the files> [right]   -> JSON {faults:[{file,type,msg}], summary}
const fs=require('fs'), path=require('path'), vm=require('vm');
const P=require('./player.js');
const ORDER2=true;
const dir=process.argv[2]; const powerSide=process.argv[3]==='right'?'right':'left';
const faults=[]; const seen=new Set();
function bad(file,type,msg,key){ const k=file+type+(key??msg); if(seen.has(k))return; seen.add(k); faults.push({file,type,msg}); }
const IDS=['red','blue','green','yellow','purple'], ROOMS=['mess','lab','power','engine','store'];
const num=v=>typeof v==='number'&&isFinite(v);
function load(name){ try{ return JSON.parse(fs.readFileSync(path.join(dir,name),'utf8')); }catch(e){ bad(name,'file',fs.existsSync(path.join(dir,name))?name+' is not valid JSON: '+e.message:name+' is missing'); return null; } }
const d={map:load('map.json'),events:load('events.json'),paths:load('paths.json'),camera:load('camera.json'),words:load('words.json')};
function shape(file,ok){ if(!ok) bad(file,'format',file+' does not have the asked fields/numbers'); return ok; }
const rectOK=r=>r&&num(r.x)&&num(r.y)&&num(r.w)&&num(r.h)&&r.w>0&&r.h>0;
let map=d.map, ev=d.events, paths=d.paths, cam=d.camera, words=d.words;
if(map && !shape('map.json', Array.isArray(map.rooms)&&Array.isArray(map.corridors)&&[...map.rooms,...map.corridors].every(rectOK))) map=null;
if(ev && !shape('events.json', ev.kill&&num(ev.kill.t)&&ev.report&&num(ev.report.t)&&ev.meeting&&num(ev.meeting.t)&&ev.eject&&num(ev.eject.t)&&Array.isArray(ev.votes)&&ev.votes.every(v=>num(v.t)&&v.who&&v.for)&&Array.isArray(ev.tasks)&&ev.tasks.every(k=>num(k.t0)&&num(k.t1)&&num(k.x)&&num(k.y)&&k.who))) ev=null;
if(paths && !shape('paths.json', Array.isArray(paths.crew)&&IDS.every(i=>paths.crew.some(c=>c.id===i))&&paths.crew.every(c=>IDS.includes(c.id)&&Array.isArray(c.keys)&&c.keys.length&&c.keys.every(k=>num(k.t)&&num(k.x)&&num(k.y))))) paths=null;
if(cam && !shape('camera.json', Array.isArray(cam.keys)&&cam.keys.length&&cam.keys.every(k=>num(k.t)&&num(k.x)&&num(k.y)&&num(k.zoom)&&k.zoom>0))) cam=null;
if(words && !shape('words.json', Array.isArray(words.labels)&&words.labels.every(l=>num(l.t0)&&num(l.t1)&&typeof l.text==='string'&&num(l.y)&&num(l.size)))) words=null;
const R=id=>map&&map.rooms.find(r=>r.id===id);
const inR=(r,x,y)=>x>=r.x-0.5&&x<=r.x+r.w+0.5&&y>=r.y-0.5&&y<=r.y+r.h+0.5;
const walk=()=>[...map.rooms,...map.corridors];
const inside=(x,y)=>walk().some(r=>inR(r,x,y));
const circleIn=(x,y)=>{ if(!inside(x,y))return false; for(let a=0;a<8;a++){ if(!inside(x+36*Math.cos(a*Math.PI/4), y+36*Math.sin(a*Math.PI/4))) return false; } return true; };
const overlap=(a,b)=>[Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x), Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y)];
// ---- map
if(map){
  for(const id of ROOMS) if(!R(id)) bad('map.json','rooms','room '+id+' is missing',id);
  for(const r of walk()) if(r.x<0||r.y<0||r.x+r.w>2000||r.y+r.h>2600) bad('map.json','outside','rectangle '+r.id+' leaves the 2000x2600 world',r.id);
  map.rooms.forEach((a,i)=>map.rooms.slice(i+1).forEach(b=>{const [w,h]=overlap(a,b); if(w>0&&h>0) bad('map.json','rooms overlap','rooms '+a.id+' and '+b.id+' overlap',a.id+b.id);}));
  for(const c of map.corridors) if(Math.min(c.w,c.h)<110) bad('map.json','narrow','corridor '+c.id+' is narrower than 110 ('+c.w+'x'+c.h+')',c.id);
  const all=walk(), got=new Set([0]); let more=true;
  const joined=(a,b)=>{const [w,h]=overlap(a,b); return (w>=90&&h>=1)||(h>=90&&w>=1);};
  while(more){more=false; all.forEach((a,i)=>{ if(got.has(i)) all.forEach((b,j)=>{ if(!got.has(j)&&joined(a,b)){got.add(j);more=true;} }); });}
  map.rooms.forEach(r=>{ if(!got.has(all.indexOf(r))) bad('map.json','not joined','room '+r.id+' is not joined to '+map.rooms[0].id+' by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)',r.id); });
  const p=R('power'); if(p){ const cx=p.x+p.w/2; if(powerSide==='left'?cx>=1000:cx<=1000) bad('map.json','side','the power room must be in the '+powerSide+' half of the map'); }
}
const pos=(id,t)=>P.posOf(d,id,t);
const fmt=p=>'('+Math.round(p.x)+','+Math.round(p.y)+')';
const roomAt=p=>map&&map.rooms.find(r=>inR(r,p.x,p.y));
const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
// ---- paths
if(paths){
  for(const c of paths.crew){
    for(let i=1;i<c.keys.length;i++){ const a=c.keys[i-1],b=c.keys[i]; if(b.t<a.t) bad('paths.json','order',c.id+': keys are not in time order',c.id);
      if(!b.jump && b.t>=a.t){ const sp=Math.hypot(b.x-a.x,b.y-a.y)/Math.max(b.t-a.t,0.001); if(sp>510) bad('paths.json','too fast',c.id+' moves '+Math.round(sp)+' units/s between t='+a.t+' and t='+b.t+' (max 500)',c.id); }
      if(b.jump && ev && Math.abs(b.t-ev.meeting.t)>0.6 && !(c.id==='red'&&b.t>ev.kill.t&&b.t<ev.report.t)) bad('paths.json','jump',c.id+' jumps at t='+b.t+' which is not the meeting',c.id);
    }
    if(c.keys.some(k=>k.t<0||k.t>20)) bad('paths.json','time',c.id+' has a key outside 0..20',c.id);
    if(map && R('mess') && !inR(R('mess'),c.keys[0].x,c.keys[0].y)) bad('paths.json','start',c.id+' does not start in mess',c.id);
  }
  if(map){ for(const c of paths.crew){ for(let t=0;t<=20.001;t+=0.05){ const p=pos(c.id,t); if(!circleIn(p.x,p.y)){ const near=roomAt(p); bad('paths.json','through wall',c.id+' is in or through a wall at t='+t.toFixed(1)+' at '+fmt(p)+(near?' (centre closer than 40 to a wall of '+near.id+')':' (outside every room and corridor)'),c.id); break; } } } }
  const still={};
  for(let t=0;t<=20.001;t+=0.1){ for(let i=0;i<IDS.length;i++)for(let j=i+1;j<IDS.length;j++){ const a=IDS[i],b=IDS[j];
      const gone=id=>ev&&((id===ev.kill.victim&&t>=ev.kill.t)||(id===ev.eject.who&&t>=ev.eject.t));
      if(gone(a)||gone(b))continue; const pa=pos(a,t),pb=pos(b,t);
      const k=a+b; if(dist(pa,pb)<80 && dist(pa,pos(a,t+0.1))<2 && dist(pb,pos(b,t+0.1))<2){ still[k]=(still[k]||0)+1; if(still[k]===6) bad('paths.json','on top',a+' and '+b+' stand on top of each other (closer than 80) around t='+t.toFixed(1)+' at '+fmt(pa),k); } else still[k]=0; } }
}
// ---- events
if(ev){
  const k=ev.kill, rp=ev.report, m=ev.meeting, ej=ev.eject;
  if(ev.impostor!=='red'||k.killer!=='red'||k.victim!=='blue'||rp.by!=='yellow'||ej.who!=='red') bad('events.json','story','killer red, victim blue, reporter yellow, ejected red as ordered');
  if(!(k.t>0&&rp.t>=k.t+1&&m.t>=rp.t+0.3&&ej.t>m.t&&ej.t<=19)) bad('events.json','times','times must be: kill, report at least 1 s later, meeting after it, ejection at 19 at the latest (kill '+k.t+', report '+rp.t+', meeting '+m.t+', eject '+ej.t+')');
  const living=IDS.filter(i=>i!=='blue');
  if(!(living.every(i=>ev.votes.filter(v=>v.who===i).length===1)&&ev.votes.length===4&&ev.votes.every(v=>living.includes(v.for)&&v.t>=m.t&&v.t<=ej.t))) bad('events.json','votes','each of the four living votes once, for a living one, between the meeting and the ejection');
  const n=i=>ev.votes.filter(v=>v.for===i).length; if(living.some(i=>i!=='red'&&n(i)>=n('red'))) bad('events.json','votes majority','red must get the most votes');
  const g=ev.tasks.find(t=>t.who==='green');
  if(!g) bad('events.json','task','green has no task');
  else{ if(g.t1-g.t0<3||g.t0<0||g.t1>20) bad('events.json','task length','the task is shorter than 3 seconds or outside 0..20');
    if(map&&R('lab')&&!inR(R('lab'),g.x,g.y)) bad('events.json','task place','the task spot '+fmt(g)+' is not inside the lab'); }
  if(paths){
    if(g) for(let t=g.t0;t<=g.t1;t+=0.2){ const p=pos('green',t); if(dist(p,g)>60){ bad('paths.json','task stand','green is '+Math.round(dist(p,g))+' from the task spot '+fmt(g)+' at t='+t.toFixed(1)+' (he stands there from '+g.t0+' to '+g.t1+')','g'); break; } }
    const pk=pos('red',k.t), pv=pos('blue',k.t);
    if(dist(pk,pv)>150) bad('paths.json','kill far','at the kill t='+k.t+' red '+fmt(pk)+' is '+Math.round(dist(pk,pv))+' from blue '+fmt(pv));
    if(map&&R('power')){ const pw=R('power');
      if(!inR(pw,pk.x,pk.y)||!inR(pw,pv.x,pv.y)) bad('paths.json','kill room','at the kill t='+k.t+' red and blue must both be in power (red '+fmt(pk)+', blue '+fmt(pv)+')');
      for(const i of ['green','yellow','purple']) for(const t of [k.t-0.2,k.t,k.t+0.2]) { const p=pos(i,t); if(inR(pw,p.x,p.y)) bad('paths.json','witness',i+' is in power at the kill t='+k.t,i); }
      const r2=pos('red',rp.t); if(inR(pw,r2.x,r2.y)) bad('paths.json','killer stays','red is still in power at the report t='+rp.t);
      const py=pos('yellow',rp.t); if(!inR(pw,py.x,py.y)||dist(py,pv)>220) bad('paths.json','report far','at the report t='+rp.t+' yellow '+fmt(py)+' must be in power within 220 of the body '+fmt(pv));
    }
    for(let t=k.t;t<m.t-0.05;t+=0.2) if(dist(pos('blue',t),pv)>15){ bad('paths.json','dead walks','blue moves after his death at t='+k.t,'b'); break; }
    if(map&&R('mess')) for(const i of living) for(let t=m.t+0.1;t<=ej.t;t+=0.2){ const p=pos(i,t); if(!inR(R('mess'),p.x,p.y)){ bad('paths.json','meeting',i+' is not in mess during the meeting ('+m.t+'..'+ej.t+'), at t='+t.toFixed(1)+' he is at '+fmt(p),i); break; } }
  }
}
// ---- camera
const view=(t)=>P.camOf(d,t);
const onScreen=(t,p,m=40)=>{const c=view(t); return Math.abs(p.x-c.x)<=540/c.zoom-m+0.5 && Math.abs(p.y-c.y)<=960/c.zoom-m+0.5;};
if(cam){
  for(let i=1;i<cam.keys.length;i++){const a=cam.keys[i-1],b=cam.keys[i]; if(b.t<a.t) bad('camera.json','order','camera keys not in time order','o'); else if(Math.hypot(b.x-a.x,b.y-a.y)/Math.max(b.t-a.t,0.001)>1500) bad('camera.json','camera fast','the view centre moves faster than 1500 units/s between t='+a.t+' and '+b.t,a.t);}
  if(cam.keys.some(k=>k.zoom<0.3||k.zoom>2.5)) bad('camera.json','zoom','zoom outside 0.3..2.5');
  if(map) for(const r of map.rooms) if(!onScreen(0,{x:r.x,y:r.y},0)||!onScreen(0,{x:r.x+r.w,y:r.y+r.h},0)) bad('camera.json','wide start','at t=0 the room '+r.id+' is not wholly on screen',r.id);
  if(ev&&paths){
    const g=ev.tasks.find(t=>t.who==='green'), moments=[['kill',ev.kill.t,[pos('red',ev.kill.t),pos('blue',ev.kill.t)]],['report',ev.report.t,[pos('yellow',ev.report.t),pos('blue',ev.kill.t)]]];
    if(g) moments.push(['task',(g.t0+g.t1)/2,[pos('green',(g.t0+g.t1)/2)]]);
    for(const [n,t,ps] of moments){ const c=view(t); if(c.zoom<0.89) bad('camera.json','not close','at the '+n+' t='+t.toFixed(1)+' zoom is '+c.zoom.toFixed(2)+' (at least 0.9)',n); ps.forEach(p=>{ if(!onScreen(t,p)) bad('camera.json','off screen','at the '+n+' t='+t.toFixed(1)+' someone at '+fmt(p)+' is off screen; the camera looks at '+fmt(c)+' zoom '+c.zoom.toFixed(2),n); }); }
    const t=ev.meeting.t+0.5; IDS.filter(i=>i!=='blue').forEach(i=>{ if(!onScreen(t,pos(i,t))) bad('camera.json','off screen','at the meeting t='+t.toFixed(1)+' '+i+' at '+fmt(pos(i,t))+' is off screen','m'); });
  }
}
// ---- words
if(words){
  const L=words.labels;
  if(L.length<3) bad('words.json','few','fewer than 3 labels');
  const box=l=>({w:l.text.length*l.size*0.6,top:l.y-l.size*0.7,bot:l.y+l.size*0.7});
  L.forEach((l,i)=>{ const b=box(l);
    if(l.text.length>30) bad('words.json','long','label "'+l.text+'" is longer than 30 characters',i);
    if(l.t0<0||l.t1>20||l.t1-l.t0<1.19) bad('words.json','short time','label "'+l.text+'" must be inside 0..20 and last at least 1.2 s',i);
    if(b.w>1040||b.top<0||b.bot>1920||l.y<100||l.y>1800) bad('words.json','out of frame','label "'+l.text+'" does not fit the frame (width '+Math.round(b.w)+', y '+l.y+')',i);
    L.slice(i+1).forEach((m,j)=>{const c=box(m); if(Math.min(l.t1,m.t1)-Math.max(l.t0,m.t0)>0.05&&Math.min(b.bot,c.bot)>Math.max(b.top,c.top)) bad('words.json','labels collide','labels "'+l.text+'" and "'+m.text+'" lie on each other',i+'-'+j);});
  });
  if(ev){
    const has=(t,a,b,f)=>L.some(l=>l.t0>=t-a&&l.t0<=t+b&&(!f||l.text.toUpperCase().includes(f)));
    if(!has(ev.kill.t,0.1,1.0)) bad('words.json','kill label','no label starts within 1 s after the kill t='+ev.kill.t);
    if(!has(ev.report.t,0.1,0.7,'BODY FOUND')) bad('words.json','report label','"BODY FOUND" must start within 0.7 s after the report t='+ev.report.t);
    if(!has(ev.eject.t,0.1,1.0,'RED WAS THE IMPOSTOR')) bad('words.json','eject label','"RED WAS THE IMPOSTOR" must start within 1 s after the ejection t='+ev.eject.t);
    if(cam&&paths){ const g=ev.tasks.find(t=>t.who==='green'); const ms=[['kill',ev.kill.t+0.3,['red','blue']],['report',ev.report.t+0.3,['yellow','blue']]]; if(g)ms.push(['task',(g.t0+g.t1)/2,['green']]);
      for(const [n,t,who] of ms) for(const l of L) if(t>=l.t0&&t<l.t1){ const c=view(t),b=box(l); for(const i of who){ const p=pos(i,i==='blue'?ev.kill.t:t); const sx=540+(p.x-c.x)*c.zoom, sy=960+(p.y-c.y)*c.zoom, r=40*c.zoom; if(sy+r>b.top&&sy-r<b.bot&&sx+r>540-b.w/2&&sx-r<540+b.w/2) bad('words.json','covers','label "'+l.text+'" (screen y '+l.y+') covers '+i+' at the '+n+' (he is at screen y '+Math.round(sy)+')',n+i); } } }
  }
}

// ---- the five things of the harder order
if(map&&ev){
  const door=map.corridors.find(c=>c.id==='door'), pv=(map.vents||[]).find(v=>v.room==='power'), nv=(map.vents||[]).find(v=>v.room==='engine');
  if(!door) bad('map.json','door','no corridor has the id "door"');
  if(!pv||!nv||!num(pv.x)||!num(nv.x)) bad('map.json','vents','"vents" with one in power and one in engine is missing');
  else for(const [v,id] of [[pv,'power'],[nv,'engine']]) if(R(id)&&(v.x<R(id).x+40||v.x>R(id).x+R(id).w-40||v.y<R(id).y+40||v.y>R(id).y+R(id).h-40)) bad('map.json','vents','the '+id+' vent must lie inside '+id+', 40 from its walls',id);
  const dr=ev.door; if(!dr||!num(dr.from)||!num(dr.to)) bad('events.json','door','events.json lacks "door":{"from","to"}');
  else if(!(dr.from<=ev.kill.t&&dr.to>=ev.kill.t&&dr.to-dr.from>=3)) bad('events.json','door','the door must be shut at the kill (t='+ev.kill.t+') and at least 3 s');
  if(paths){
    if(door&&dr&&num(dr.from)) for(const id of IDS){ for(let t=dr.from;t<=dr.to;t+=0.05){ if(id==='blue'&&t>=ev.kill.t)break; const p=pos(id,t); const dx=Math.max(door.x-p.x,0,p.x-door.x-door.w), dy=Math.max(door.y-p.y,0,p.y-door.y-door.h); if(Math.hypot(dx,dy)<36){ bad('paths.json','shut door',id+' touches the shut door at t='+t.toFixed(1)+' at '+fmt(p)+' (shut '+dr.from+'..'+dr.to+'; door x '+door.x+'..'+(door.x+door.w)+', y '+door.y+'..'+(door.y+door.h)+')',id); break; } } }
    let jt=null;
    const red=paths.crew.find(c=>c.id==='red').keys; for(let i=1;i<red.length;i++) if(red[i].jump&&red[i].t>ev.kill.t&&red[i].t<ev.report.t&&pv&&nv&&Math.hypot(red[i-1].x-pv.x,red[i-1].y-pv.y)<=60&&Math.hypot(red[i].x-nv.x,red[i].y-nv.y)<=60) jt=red[i].t;
    if(jt===null&&pv&&nv) bad('paths.json','vent','red must walk to the power vent ('+pv.x+','+pv.y+') and after the kill, before the report, have a key with jump:true at the engine vent ('+nv.x+','+nv.y+')');
    for(let t=4;t<=ev.meeting.t-0.1;t+=0.2){ const d_=dist(pos('yellow',t),pos('purple',t)); if(d_<79||d_>301){ bad('paths.json','company','purple is '+Math.round(d_)+' from yellow at t='+t.toFixed(1)+' (80 to 300 from second 4 to the meeting at '+ev.meeting.t+'; yellow is at '+fmt(pos('yellow',t))+')','c'); break; } }
    if(cam){
      const end=jt??ev.kill.t+1;
      for(let t=Math.max(0,ev.kill.t-2);t<end-0.05;t+=0.1){ const c=view(t); if(c.zoom<0.79||!onScreen(t,pos('red',t))){ bad('camera.json','follow','at t='+t.toFixed(1)+' red at '+fmt(pos('red',t))+' is not followed (view '+fmt(c)+' zoom '+c.zoom.toFixed(2)+'; from '+(ev.kill.t-2)+' to '+end+' red on screen, zoom 0.8 or more)','f'); break; } }
      const g=ev.tasks.find(t=>t.who==='green'); if(g&&g.t1>ev.kill.t-2&&g.t0<end) bad('events.json','overlap','the task ('+g.t0+'..'+g.t1+') overlaps the following of red ('+(ev.kill.t-2)+'..'+end+')');
    }
    if(cam&&words) for(const l of words.labels){ const w_=l.text.length*l.size*0.6, top=l.y-l.size*0.7, bot=l.y+l.size*0.7; for(let t=l.t0;t<l.t1;t+=0.1){ const c=view(t); const hit=IDS.find(i=>{ if((i==='blue'&&t>=ev.kill.t)||(i===ev.eject.who&&t>=ev.eject.t+0.6))return false; const p=pos(i,t), sx=540+(p.x-c.x)*c.zoom, sy=960+(p.y-c.y)*c.zoom, r_=40*c.zoom; return sy+r_>top&&sy-r_<bot&&sx+r_>540-w_/2&&sx-r_<540+w_/2; }); if(hit){ const p=pos(hit,t); bad('words.json','covers crew','label "'+l.text+'" (y '+l.y+') covers '+hit+' at t='+t.toFixed(1)+' (he is at screen y '+Math.round(960+(p.y-c.y)*c.zoom)+')','cv'+l.text); break; } } }
  }
}
// ---- look: parse, then step the whole timeline
let look=null;
try{ const src=fs.readFileSync(path.join(dir,'look.js'),'utf8'); const box={module:{exports:{}},Math}; vm.runInNewContext(src,box,{timeout:2000}); look=box.module.exports; }
catch(e){ bad('look.js','code','look.js does not parse or load: '+e.message); }
const FN=['drawRoom','drawCorridor','drawCrew','drawBody','drawTaskBar','drawVotes','drawLabel'];
if(look) for(const f of FN) if(typeof look[f]!=='function'){ bad('look.js','code','look.js lacks the function '+f,f); look=null; break; }
const METHODS='save restore translate scale rotate transform setTransform resetTransform beginPath closePath moveTo lineTo arc arcTo ellipse rect roundRect quadraticCurveTo bezierCurveTo fill stroke clip fillRect strokeRect clearRect fillText strokeText setLineDash'.split(' ');
function mock(log){ const o={ measureText:s=>({width:String(s).length*20}), createLinearGradient:()=>({addColorStop(){}}), createRadialGradient:()=>({addColorStop(){}}) };
  for(const m of METHODS) o[m]=(...a)=>{ if(a.some(v=>typeof v==='number'&&!isFinite(v))) log.nan=m; if(a.some(v=>v===undefined)) log.undef=m; if(/^(fill|stroke)/.test(m)) log.paint++; if(/Text$/.test(m)) log.texts.push(String(a[0])); if(m==='arc'&&a[2]<0) throw new Error('arc with a negative radius'); };
  let fs_=''; Object.defineProperty(o,'fillStyle',{set(v){fs_=v; log.colors.add(v);},get(){return fs_;}}); return o; }
if(look){
  const one=(name,args)=>{ const log={paint:0,texts:[],colors:new Set()}; try{ look[name](mock(log),...args); }catch(e){ bad('look.js','code',name+' throws: '+e.message,name); return; }
    if(!log.paint) bad('look.js','draws nothing',name+' draws nothing',name); if(log.nan) bad('look.js','code',name+' passes NaN to ctx.'+log.nan,name+'n'); if(log.undef) bad('look.js','code',name+' passes undefined to ctx.'+log.undef,name+'u'); return log; };
  const room={id:'lab',name:'LAB',x:100,y:100,w:400,h:300};
  const a=one('drawRoom',[room]); if(a&&!a.texts.includes('LAB')) bad('look.js','no name','drawRoom does not write room.name');
  one('drawCorridor',[{x:0,y:0,w:100,h:300}]);
  for(const f of ['drawCrew','drawBody']){ const l=one(f,f==='drawCrew'?['#123456',1.3,-1]:['#123456']); if(l&&!l.colors.has('#123456')) bad('look.js','colour',f+' does not fill with the given colour',f); }
  one('drawTaskBar',[0.5]); one('drawVotes',[3]);
  const b=one('drawLabel',['BODY FOUND',540,300,60]); if(b&&!b.texts.join(' ').includes('BODY FOUND')) bad('look.js','no text','drawLabel does not write the text');
  if(map&&ev&&paths&&cam&&words){ const log={paint:0,texts:[],colors:new Set()}; const ctx=mock(log);
    for(let t=0;t<=20.001;t+=0.1){ try{ P.frame(ctx,d,look,t); }catch(e){ bad('look.js','code','playing the timeline throws at t='+t.toFixed(1)+': '+e.message,'play'); break; } } }
}
// ---- a short summary for the manager (no picture)
let summary='';
if(map) summary+='rooms: '+map.rooms.map(r=>r.id+'['+r.x+','+r.y+' '+r.w+'x'+r.h+']').join(' ')+'; corridors '+map.corridors.length+'\n';
if(ev) summary+='task '+ev.tasks.map(k=>k.who+' '+k.t0+'-'+k.t1).join()+'; kill '+ev.kill.t+'; report '+ev.report.t+'; meeting '+ev.meeting.t+'; eject '+ev.eject.t+'\n';
if(paths&&map) for(const id of IDS){ let s=id+':',last=''; for(let t=0;t<=20;t+=0.5){ const p=pos(id,t), r=roomAt(p); const n=r?r.id:'corridor'; if(n!==last){s+=' '+t+'s '+n+';'; last=n;} } summary+=s+'\n'; }
if(cam) summary+='camera: '+cam.keys.map(k=>k.t+'s('+Math.round(k.x)+','+Math.round(k.y)+') z'+k.zoom).join(' ')+'\n';
if(words) summary+='labels: '+words.labels.map(l=>l.t0+'-'+l.t1+' "'+l.text+'" y'+l.y).join(' | ')+'\n';
console.log(JSON.stringify({faults,summary}));
