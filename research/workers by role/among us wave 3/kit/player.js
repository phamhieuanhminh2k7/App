// One player for every way: data (made by world.py) + look.js (the kit) -> the picture at second t, 1080x1920.
(function(root){
function pos(k,t){ if(t<=k[0].t) return k[0]; let lo=0,hi=k.length-1; if(t>=k[hi].t) return k[hi];
  while(hi-lo>1){const m=(lo+hi)>>1; if(k[m].t<=t) lo=m; else hi=m;}
  const a=k[lo],b=k[hi]; if(b.jump) return a; const f=(t-a.t)/((b.t-a.t)||1); return {x:a.x+(b.x-a.x)*f,y:a.y+(b.y-a.y)*f}; }
function target(d,shot,t){ const R=d.map.byname, W=d.wide; const looks=Array.isArray(shot.look)?shot.look:[shot.look]; const pts=[];
  for(const l of looks){ if(d.paths[l]) pts.push(pos(d.paths[l],Math.min(t,d.gone[l]??999))); else if(R[l]) pts.push({x:R[l].cx,y:R[l].cy}); }
  if(!pts.length) return {x:W.x,y:W.y,z:W.z};
  let z={wide:W.z,mid:1.05,close:1.6}[shot.zoom]??1.05; const xs=pts.map(p=>p.x),ys=pts.map(p=>p.y);
  z=Math.max(W.z,Math.min(z,900/(Math.max(...xs)-Math.min(...xs)+260),1300/(Math.max(...ys)-Math.min(...ys)+300)));
  return {x:(Math.max(...xs)+Math.min(...xs))/2,y:(Math.max(...ys)+Math.min(...ys))/2,z:Math.max(z,0.76)}; }
function camera(d,t){ const S=d.shots; let i=0; while(i+1<S.length&&S[i+1].t<=t) i++; const b=target(d,S[i],t);
  const f=(t-S[i].t)/0.9; if(i===0||f>=1) return b; const a=target(d,S[i-1],t); const e=f<0?0:f*f*(3-2*f);
  return {x:a.x+(b.x-a.x)*e,y:a.y+(b.y-a.y)*e,z:a.z*Math.pow(b.z/a.z,e)}; }
const clamp=v=>Math.max(0,Math.min(1,v));
function frame(ctx,d,L,t){
  const s=d.story, cam=camera(d,t), me=s.meeting.t, ej=s.eject.t, end=s.end.t;
  const call=(name,...a)=>{ctx.save(); L[name](ctx,...a); ctx.restore();};
  const colour=n=>d.cast.find(c=>c.name===n).colour;
  call('background',t);
  const sx=x=>540+(x-cam.x)*cam.z, sy=y=>900+(y-cam.y)*cam.z;
  ctx.save(); ctx.translate(540,900); ctx.scale(cam.z,cam.z); ctx.translate(-cam.x,-cam.y);
  for(const c of d.map.corridors) call('corridor',c);
  for(const r of d.map.rooms){ call('room',r,{meeting:r.id===d.map.meeting,zoom:cam.z});
    for(const p of r.props){ const active=s.tasks.some(k=>k.room===r.id&&t>=k.t0&&t<=k.t1)&&p===r.props[0]; call('prop',p.kind,p.x,p.y,t,active); } }
  for(const k of d.kills) if(t>=k.t&&t<k.until){ ctx.save(); ctx.translate(k.x,k.y); call('body',{colour:colour(k.victim),name:k.victim,zoom:cam.z}); ctx.restore(); }
  const living=[];
  for(const c of d.cast){ const n=c.name; if(t>=(d.gone[n]??999)) continue; const k=d.paths[n]; const p=pos(k,t), q=pos(k,t+0.1); const moving=Math.hypot(q.x-p.x,q.y-p.y)>2&&Math.hypot(q.x-p.x,q.y-p.y)<150;
    let state=moving?'walk':'stand'; const task=s.tasks.find(x=>x.who===n&&t>=x.t0&&t<=x.t1); if(task&&!moving) state='task';
    const kill=d.kills.find(x=>n===d.impostor&&t>=x.t-0.35&&t<x.t+0.6); if(kill) state='kill';
    let facing=q.x<p.x-0.5?-1:1; if(kill) facing=kill.x<p.x?-1:1;
    living.push({n,p,state});
    ctx.save(); ctx.translate(p.x,p.y); call('crew',{colour:c.colour,name:n,state,phase:t,facing,zoom:cam.z,progress:task?clamp((t-task.t0)/(task.t1-task.t0)):0}); ctx.restore(); }
  ctx.restore();
  const dark=clamp((t-s.lights.off)/0.3)*clamp((s.lights.on+0.3-t)/0.3);
  if(dark>0) call("darkness",living.map(a=>({x:sx(a.p.x),y:sy(a.p.y)-40*cam.z,r:150*cam.z})),dark*0.68,t);
  for(const k of d.kills) if(t>=k.t&&t<k.t+1.2){ call('killFlash',sx(k.x),sy(k.y)-40*cam.z,(t-k.t)/1.2,cam.z); }
  const meeting=t>=me&&t<ej+4;
  if(t>=me&&t<me+1.3) call('alert','BODY REPORTED',(t-me)/1.3);
  if(t>=me+1.3&&t<ej){
    const rows=d.cast.map(c=>{ const v=s.votes.filter(v=>v.for===c.name&&v.t<=t); return {name:c.name,colour:c.colour,dead:c.name===s.kill1.victim,voted:s.votes.some(v=>v.who===c.name&&v.t<=t),voters:v.map(v=>colour(v.who)),votes:v.length,out:false,leading:false}; });
    const top=Math.max(...rows.map(r=>r.votes)); for(const r of rows) r.leading=top>0&&r.votes===top;
    const first=Math.min(...s.votes.map(v=>v.t));
    call('voteTable',{title:t<first?'WHO IS IT?':'VOTING',rows,p:clamp((t-me-1.3)/0.4),t});
  }
  if(t>=ej&&t<ej+4) call('eject',{name:s.eject.who,colour:colour(s.eject.who),line:s.eject.who+' was not the impostor.',p:(t-ej)/4,t});
  if(t>=end){ call('ending',{title:'IMPOSTOR WINS',name:d.impostor,colour:colour(d.impostor),line:d.impostor+' was the impostor.',p:clamp((t-end)/1.2),t}); }
  const done=s.tasks.reduce((a,x)=>a+clamp((t-x.t0)/(x.t1-x.t0)),0)/Math.max(1,s.tasks.length+2);
  if(!meeting&&t<end) call('taskBar',done);
  for(const w of d.words) if(t>=w.t0&&t<w.t1) { ctx.save(); ctx.translate(0,w.dy||0); L.caption(ctx,w.text,clamp((t-w.t0)/0.25),t); ctx.restore(); }
}
const api={frame,camera,pos};
if(typeof module!=='undefined') module.exports=api; else root.Player=api;
})(this);
