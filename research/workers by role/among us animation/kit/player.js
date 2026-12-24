// The one player of every run: data files + look.js -> a frame at second t. Used by the page and by the code check.
(function(root){
const COLORS={red:'#d8383b',blue:'#2f5fd6',green:'#2e9e53',yellow:'#e8c533',purple:'#8a4bc2'};
function lerp(keys,t,fields){
  const k=keys; if(t<=k[0].t) return k[0];
  for(let i=1;i<k.length;i++){ if(t<k[i].t){ const a=k[i-1],b=k[i]; if(b.jump) return a; const f=(t-a.t)/(b.t-a.t||1); const o={}; for(const n of fields) o[n]=a[n]+(b[n]-a[n])*f; return o; } }
  return k[k.length-1];
}
const posOf=(d,id,t)=>lerp(d.paths.crew.find(c=>c.id===id).keys,t,['x','y']);
const camOf=(d,t)=>lerp(d.camera.keys,t,['x','y','zoom']);
function frame(ctx,d,look,t){
  const e=d.events, cam=camOf(d,t);
  ctx.fillStyle='#10131c'; ctx.fillRect(0,0,1080,1920);
  ctx.save(); ctx.translate(540,960); ctx.scale(cam.zoom,cam.zoom); ctx.translate(-cam.x,-cam.y);
  for(const c of d.map.corridors){ctx.save(); look.drawCorridor(ctx,c); ctx.restore();}
  for(const r of d.map.rooms){ctx.save(); look.drawRoom(ctx,r); ctx.restore();}
  if(t>=e.kill.t && t<e.meeting.t){ const p=posOf(d,e.kill.victim,e.kill.t); ctx.save(); ctx.translate(p.x,p.y); look.drawBody(ctx,COLORS[e.kill.victim]); ctx.restore(); }
  for(const c of d.paths.crew){
    if(c.id===e.kill.victim && t>=e.kill.t) continue;
    if(c.id===e.eject.who && t>=e.eject.t+0.6) continue;
    const p=posOf(d,c.id,t), q=posOf(d,c.id,t+0.1), moving=Math.hypot(q.x-p.x,q.y-p.y)>1;
    ctx.save(); ctx.translate(p.x,p.y); look.drawCrew(ctx,COLORS[c.id],moving?t:0,q.x<p.x-0.5?-1:1); ctx.restore();
    for(const k of e.tasks) if(k.who===c.id && t>=k.t0 && t<=k.t1){ctx.save(); ctx.translate(p.x,p.y); look.drawTaskBar(ctx,(t-k.t0)/(k.t1-k.t0)); ctx.restore();}
    const n=e.votes.filter(v=>v.for===c.id && v.t<=t).length;
    if(n && t<e.eject.t+0.6){ctx.save(); ctx.translate(p.x,p.y); look.drawVotes(ctx,n); ctx.restore();}
  }
  ctx.restore();
  for(const l of d.words.labels) if(t>=l.t0 && t<l.t1){ctx.save(); look.drawLabel(ctx,l.text,540,l.y,l.size); ctx.restore();}
}
const api={COLORS,lerp,posOf,camOf,frame};
if(typeof module!=='undefined') module.exports=api; else root.Player=api;
})(this);
