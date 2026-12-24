// 1 STATES: s0 land in water with a dot per place; s1 names beside the dots; s2 thick route through them in order; s3 truck standing at the last place.
// 2 MOVES: 0-1 names slide out from their dots and fade in (half: half faded); 1-2 line grows along the path (half: half drawn); 2-3 truck grows at the first place, then drives (half: on the road).
// 3 BOX: 96% of slot width and height in every state; box = [x-.48w, y-.48h, x+.48w, y+.48h], which is the map card plus its 12px shadow.
// 4 ANCHORS: each name -> the dot centre, mapped from 0..1 into the inner part of the card.
// 5 INPUTS: more places use 40px text and search for free spots; long names end in an ellipsis; no numbers are shown; a tiny x or y stays inside the margin.
// 6 LEAST SIZES: text 40px; dots 36px across, route 24px thick, truck 100px wide.
// 7 DEPTH: land has a side tone and water shadow plus an inner shore line; dots have a shadow and highlight; truck has a shadow, two tones, window and wheel hubs.
// 8 EDGES: everything is clipped to the card; places sit 14% inside it; labels are searched only within it.
KINDS["route"] = (function(){
  const cl=v=>Math.max(0,Math.min(1,v)), ez=v=>{v=cl(v);return v*v*(3-2*v);};
  function mix(a,b,t){const h=s=>[1,3,5].map(i=>parseInt(s.slice(i,i+2),16));const A=h(a),B=h(b);return "rgb("+A.map((v,i)=>Math.round(v+(B[i]-v)*t)).join(",")+")";}
  function geo(p){
    const x0=p.x-p.w*0.48,y0=p.y-p.h*0.48,W=p.w*0.96,H=p.h*0.96-12;
    const pts=(p.places||[]).map(a=>({n:String(a[0]),x:x0+W*(0.14+0.72*cl(a[1])),y:y0+H*(0.14+0.72*cl(a[2]))}));
    return {x0,y0,W,H,pts};
  }
  function rr(c,x,y,w,h,r){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath();}
  function land(G,k){
    const out=[];
    for(let i=0;i<120;i++){const a=i/120*Math.PI*2,u=Math.cos(a),v=Math.sin(a),w=k*(1+0.018*Math.sin(a*7)+0.012*Math.sin(a*13+2));
      out.push([G.x0+G.W/2+Math.sign(u)*Math.pow(Math.abs(u),0.3)*G.W*0.46*w,G.y0+G.H/2+Math.sign(v)*Math.pow(Math.abs(v),0.3)*G.H*0.46*w]);}
    return out;
  }
  function path(c,a,dy){c.beginPath();a.forEach((q,i)=>i?c.lineTo(q[0],q[1]+dy):c.moveTo(q[0],q[1]+dy));c.closePath();}
  const over=(a,b)=>Math.max(0,Math.min(a[2],b[2])-Math.max(a[0],b[0]))*Math.max(0,Math.min(a[3],b[3])-Math.max(a[1],b[1]));
  function place(q,tw,th,obs,B){
    const D=[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]];
    let best=null,bs=1e18;
    const test=(cx,cy)=>{cx=Math.max(B[0]+tw/2,Math.min(B[2]-tw/2,cx));cy=Math.max(B[1]+th/2,Math.min(B[3]-th/2,cy));
      const r=[cx-tw/2-4,cy-th/2-4,cx+tw/2+4,cy+th/2+4];let s=0;obs.forEach(o=>s+=over(r,o));return {cx,cy,s};};
    for(const g of [8,30,64,110]) for(const d of D){
      const t=test(q.x+d[0]*(18+g+tw/2)*(d[1]?0.7:1),q.y+d[1]*(18+g+th/2));
      if(t.s<bs){bs=t.s;best=t;} if(!t.s)return t;}
    let near=1e18,found=null;
    for(let y=B[1]+th/2;y<=B[3]-th/2;y+=20) for(let x=B[0]+tw/2;x<=B[2]-tw/2;x+=30){
      const d=Math.hypot(x-q.x,y-q.y); if(d<near&&!test(x,y).s){near=d;found={cx:x,cy:y};}}
    return found||best;
  }
  function fit(c,s,max){if(c.measureText(s).width<=max)return s;let a=Array.from(s);while(a.length>1&&c.measureText(a.join("")+"…").width>max)a.pop();return a.join("")+"…";}
  function along(pts,f){
    let tot=0;const L=[];for(let i=1;i<pts.length;i++){const l=Math.hypot(pts[i].x-pts[i-1].x,pts[i].y-pts[i-1].y);L.push(l);tot+=l;}
    let d=cl(f)*tot;const line=[pts[0]];
    for(let i=0;i<L.length;i++){const a=pts[i],b=pts[i+1];
      if(d>=L[i]){d-=L[i];line.push(b);continue;}
      const t=L[i]?d/L[i]:0;line.push({x:a.x+(b.x-a.x)*t,y:a.y+(b.y-a.y)*t});break;}
    return {line,end:line[line.length-1],tot};
  }
  return {
    draw(c,p,kit){
      const G=geo(p),col=p.col,s=p.s,P=G.pts;
      c.save();
      rr(c,G.x0,G.y0+12,G.W,G.H,40);c.fillStyle=mix(col.second,col.ink,0.4);c.fill();
      rr(c,G.x0,G.y0,G.W,G.H,40);c.fillStyle=mix(col.second,col.paper,0.55);c.fill();c.clip();
      const L=land(G,1);
      path(c,L,18);c.fillStyle=mix(col.second,col.ink,0.25);c.fill();
      path(c,L,9);c.fillStyle=mix(col.third,col.ink,0.3);c.fill();
      path(c,L,0);c.fillStyle=mix(col.third,col.paper,0.55);c.fill();
      path(c,land(G,0.965),0);c.strokeStyle=mix(col.third,col.paper,0.3);c.lineWidth=6;c.stroke();
      const f=cl(s-1);
      if(P.length>1&&f>0){const r=along(P,f);c.lineJoin=c.lineCap="round";
        [[36,col.paper],[24,col.accent]].forEach(a=>{c.beginPath();r.line.forEach((q,i)=>i?c.lineTo(q.x,q.y):c.moveTo(q.x,q.y));c.lineWidth=a[0]*Math.min(1,f*10);c.strokeStyle=a[1];c.stroke();});}
      P.forEach(q=>{
        c.fillStyle="rgba(0,0,0,0.22)";c.beginPath();c.ellipse(q.x+3,q.y+9,20,13,0,0,7);c.fill();
        c.fillStyle=col.ink;c.beginPath();c.arc(q.x,q.y,18,0,7);c.fill();
        c.fillStyle=col.paper;c.beginPath();c.arc(q.x-5,q.y-5,6,0,7);c.fill();});
      if(P.length&&s>2){
        const u=cl(s-2),g=ez(u/0.2),f2=ez((u-0.2)/0.8),r=along(P,f2);
        const ax=along(P,f2-60/(r.tot||1)).end,bx=along(P,f2+60/(r.tot||1)).end;
        let face=(bx.x-ax.x)/30;face=Math.max(-1,Math.min(1,face));
        if(Math.abs(face)<0.35)face=face<0?-0.35:0.35;
        face=face+(Math.sign(face)-face)*ez((u-0.9)/0.1);
        c.save();c.translate(r.end.x,r.end.y);c.scale(g*face,g);
        const b=Math.sin((p.t||0)*5)*1.5;
        c.fillStyle="rgba(0,0,0,0.25)";c.beginPath();c.ellipse(0,2,56,10,0,0,7);c.fill();
        c.fillStyle=col.paper;rr(c,-52,-72+b,64,56,8);c.fill();
        c.fillStyle=col.accent;c.fillRect(-52,-38+b,64,12);
        c.fillStyle=mix(col.accent,col.ink,0.3);rr(c,14,-56+b,38,40,9);c.fill();
        c.fillStyle=col.paper;c.fillRect(26,-49+b,20,15);
        c.strokeStyle=col.ink;c.lineWidth=3;rr(c,-52,-72+b,64,56,8);c.stroke();
        [-32,30].forEach(x=>{c.fillStyle=col.ink;c.beginPath();c.arc(x,-13,14,0,7);c.fill();c.fillStyle=col.paper;c.beginPath();c.arc(x,-13,5,0,7);c.fill();});
        c.restore();}
      const size=P.length>7?40:50;
      c.font="bold "+size+"px sans-serif";c.textAlign="center";c.textBaseline="middle";
      const obs=P.map(q=>[q.x-20,q.y-20,q.x+20,q.y+20]);
      if(P.length){const e=P[P.length-1];obs.push([e.x-56,e.y-78,e.x+56,e.y+10]);}
      const B=[G.x0+14,G.y0+14,G.x0+G.W-14,G.y0+G.H-14],k=ez(s);
      P.forEach(q=>{
        const t=fit(c,q.n,G.W*0.4),tw=c.measureText(t).width+24,th=size+16,at=place(q,tw,th,obs,B);
        obs.push([at.cx-tw/2,at.cy-th/2,at.cx+tw/2,at.cy+th/2]);
        if(k<=0)return;
        const x=q.x+(at.cx-q.x)*(0.7+0.3*k),y=q.y+(at.cy-q.y)*(0.7+0.3*k);
        c.globalAlpha=k;
        if(Math.hypot(at.cx-q.x,at.cy-q.y)>tw/2+70){c.beginPath();c.moveTo(q.x,q.y);c.lineTo(x,y);c.strokeStyle=col.ink;c.lineWidth=4;c.stroke();}
        rr(c,x-tw/2,y-th/2,tw,th,16);c.fillStyle=col.paper;c.fill();
        c.fillStyle=col.ink;c.fillText(t,x,y+2);c.globalAlpha=1;});
      c.restore();
    },
    box(p){return [p.x-p.w*0.48,p.y-p.h*0.48,p.x+p.w*0.48,p.y+p.h*0.48];},
    report(p){const a={};geo(p).pts.forEach(q=>a[q.n]=[q.x,q.y]);return {state:["land","named","route","arrived"][Math.round(cl(p.s/3)*3)],anchors:a};}
  };
})();
