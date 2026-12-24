// 1 STATES: land = island in water with a dot per place; named = a name tag by every dot; route = thick line through dots in order; arrived = truck at last dot.
// 2 MOVES: tags fade and slide in (half: faint, slightly low); line length grows (half: half the route); truck grows at first dot then drives (half: partway along).
// 3 BOX: every state 100% x 100% of slot (map card plus its shadow); box = [x-w/2, y-h/2, x+w/2, y+h/2].
// 4 ANCHORS: each place name -> its dot's frame px, from the same mapping draw uses.
// 5 INPUTS: names wrap only between words and are written whole; a long word widens its tag, then the letters shrink to 40 px; tags find free spots with a leader line; coordinates clamped to 0..1.
// 6 LEAST SIZES: text 40 px; dots 36 px; route 18 px; truck 120 x 76 px.
// 7 DEPTH: map card, tags, dots and truck have two tones and a contact shadow; details are coastline, waves, highlights, window and wheels.
// 8 EDGES: dots sit in an inner margin that holds the truck; tags are clamped inside the card; the card shadow stays in the slot.
KINDS["route"] = (function(){
  const cl=v=>Math.max(0,Math.min(1,v)), ez=v=>{v=cl(v);return v*v*(3-2*v);};
  const mix=(a,b,t)=>{const f=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));const A=f(a),B=f(b);return "rgb("+A.map((v,i)=>Math.round(v+(B[i]-v)*t)).join(",")+")";};
  const rr=(c,x,y,w,h,r)=>{c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath();};
  const hit=(a,b)=>a[0]<b[2]&&a[2]>b[0]&&a[1]<b[3]&&a[3]>b[1];
  function pts(p){const x0=p.x-p.w/2,y0=p.y-p.h/2,H=p.h-14;return p.places.map(q=>({n:String(q[0]),x:x0+p.w*(0.18+0.64*cl(q[1])),y:y0+H*(0.16+0.68*cl(q[2]))}));}
  const words=s=>s.split(/\s+/).filter(Boolean);
  function wrap(c,s,max){
    const out=[];let cur="";
    for(const word of words(s)){
      const t=cur?cur+" "+word:word;
      if(!cur||c.measureText(t).width<=max){cur=t;continue;}
      out.push(cur);cur=word;
    }
    if(cur)out.push(cur);
    return out;
  }
  function layout(c,p,P){
    const x0=p.x-p.w/2,y0=p.y-p.h/2,B=[x0+16,y0+16,x0+p.w-16,y0+p.h-30];
    const full=p.w-60;
    let res;
    for(const size of [52,46,40]){
      c.font="bold "+size+"px sans-serif";
      const longest=Math.max(0,...P.map(q=>Math.max(0,...words(q.n).map(w=>c.measureText(w).width))));
      if(longest>full&&size>40)continue;
      const obs=P.map(q=>[q.x-22,q.y-22,q.x+22,q.y+22]);
      const e=P[P.length-1];if(e)obs.push([e.x-70,e.y-106,e.x+70,e.y]);
      const tags=[];let ok=true;
      for(const q of P){
        const own=Math.max(0,...words(q.n).map(w=>c.measureText(w).width));
        const lines=wrap(c,q.n,Math.min(full,Math.max(p.w*0.32,own)));
        const bw=Math.min(full,Math.max(0,...lines.map(l=>c.measureText(l).width)))+28,bh=lines.length*size*1.15+14;
        const fit=(x,y)=>{x=Math.max(B[0]+bw/2,Math.min(B[2]-bw/2,x));y=Math.max(B[1]+bh/2,Math.min(B[3]-bh/2,y));const r=[x-bw/2,y-bh/2,x+bw/2,y+bh/2];return obs.some(o=>hit(r,o))?null:{x,y,r};};
        let got=null;
        for(const d of [28,56,96]){
          const hw=bw/2+d,hh=bh/2+d;
          for(const [a,b] of [[0,hh],[0,-hh],[hw,0],[-hw,0],[hw*0.8,hh],[-hw*0.8,hh],[hw*0.8,-hh],[-hw*0.8,-hh]]){got=fit(q.x+a,q.y+b);if(got)break;}
          if(got)break;
        }
        if(!got){
          let best=1e12;
          for(let x=B[0]+bw/2;x<=B[2]-bw/2;x+=16)for(let y=B[1]+bh/2;y<=B[3]-bh/2;y+=16){const d=(x-q.x)**2+(y-q.y)**2;if(d<best){const g=fit(x,y);if(g){got=g;best=d;}}}
        }
        if(!got){ok=false;got={x:Math.max(B[0]+bw/2,Math.min(B[2]-bw/2,q.x)),y:Math.max(B[1]+bh/2,Math.min(B[3]-bh/2,q.y+bh)),r:[0,0,0,0]};}
        obs.push(got.r);tags.push({q,lines,bw,bh,size,x:got.x,y:got.y});
      }
      res=tags;if(ok)break;
    }
    return res;
  }
  function draw(c,p){
    const col=p.col,x0=p.x-p.w/2,y0=p.y-p.h/2,H=p.h-14,P=pts(p),tags=layout(c,p,P);
    c.save();c.lineJoin="round";c.lineCap="round";
    rr(c,x0,y0+14,p.w,H,36);c.fillStyle=mix(col.second,col.ink,0.45);c.fill();
    rr(c,x0,y0,p.w,H,36);c.fillStyle=mix(col.second,col.paper,0.55);c.fill();
    c.save();c.clip();
    c.strokeStyle=mix(col.second,col.paper,0.25);c.lineWidth=5;
    for(let i=0;i<14;i++){const wx=x0+p.w*((i*0.381+0.07)%1),wy=i%2?y0+18+(i%3)*8:y0+H-20-(i%3)*8,dx=Math.sin(p.t*1.5+i)*5;c.beginPath();c.moveTo(wx+dx-20,wy);c.quadraticCurveTo(wx+dx,wy-10,wx+dx+20,wy);c.stroke();}
    const land=dy=>{c.beginPath();for(let i=0;i<=96;i++){const a=i/96*Math.PI*2,ca=Math.cos(a),sa=Math.sin(a),k=0.455+0.014*Math.sin(a*7+1)+0.01*Math.sin(a*13);const x=p.x+Math.sign(ca)*Math.pow(Math.abs(ca),0.4)*p.w*k,y=y0+H/2+Math.sign(sa)*Math.pow(Math.abs(sa),0.4)*H*k+dy;i?c.lineTo(x,y):c.moveTo(x,y);}c.closePath();};
    land(14);c.fillStyle=mix(col.third,col.ink,0.35);c.fill();
    land(0);c.fillStyle=mix(col.third,col.paper,0.45);c.fill();c.strokeStyle=col.paper;c.lineWidth=7;c.stroke();
    c.restore();
    const len=[0];for(let i=1;i<P.length;i++)len.push(len[i-1]+Math.hypot(P[i].x-P[i-1].x,P[i].y-P[i-1].y));
    const L=len[len.length-1]||0;
    const at=d=>{for(let i=1;i<P.length;i++)if(d<=len[i]){const t=(d-len[i-1])/((len[i]-len[i-1])||1);return {x:P[i-1].x+(P[i].x-P[i-1].x)*t,y:P[i-1].y+(P[i].y-P[i-1].y)*t};}return P[P.length-1];};
    const f=ez(p.s-1);
    if(f>0&&P.length>1){
      const path=dy=>{c.beginPath();c.moveTo(P[0].x,P[0].y+dy);for(let i=1;i<P.length&&len[i]<f*L;i++)c.lineTo(P[i].x,P[i].y+dy);const e=at(f*L);c.lineTo(e.x,e.y+dy);};
      path(6);c.strokeStyle=mix(col.accent,col.ink,0.5);c.lineWidth=18;c.stroke();
      path(0);c.strokeStyle=col.accent;c.stroke();
    }
    for(const q of P){
      c.fillStyle=mix(col.third,col.ink,0.6);c.beginPath();c.arc(q.x,q.y+5,18,0,7);c.fill();
      c.fillStyle=col.ink;c.beginPath();c.arc(q.x,q.y,18,0,7);c.fill();
      c.fillStyle=col.paper;c.beginPath();c.arc(q.x-5,q.y-5,6,0,7);c.fill();
    }
    const g=cl(p.s-2),k=ez(g/0.15);
    if(k>0&&P.length){
      const q=at(ez((g-0.1)/0.9)*L)||P[0],dir=P[P.length-1].x<P[0].x?-1:1;
      c.save();c.translate(q.x,q.y-14);c.scale(k*dir,k);
      c.fillStyle=mix(col.third,col.ink,0.65);c.beginPath();c.ellipse(0,0,62,9,0,0,7);c.fill();
      const b=Math.sin(p.t*8)*1.5;
      rr(c,-60,-84+b,76,66,9);c.fillStyle=col.paper;c.fill();c.strokeStyle=col.ink;c.lineWidth=5;c.stroke();
      c.fillStyle=col.accent;c.fillRect(-54,-48+b,64,14);
      rr(c,16,-66+b,44,48,12);c.fillStyle=col.accent;c.fill();c.stroke();
      rr(c,28,-58+b,24,20,5);c.fillStyle=mix(col.second,col.paper,0.5);c.fill();
      for(const wx of [-36,36]){c.fillStyle=col.ink;c.beginPath();c.arc(wx,-15,15,0,7);c.fill();c.fillStyle=col.paper;c.beginPath();c.arc(wx,-15,6,0,7);c.fill();}
      c.restore();
    }
    const a=ez(p.s);
    if(a>0){
      c.globalAlpha=a;c.textAlign="center";c.textBaseline="middle";
      for(const t of tags){
        const dy=(1-a)*12,ex=Math.max(t.x-t.bw/2,Math.min(t.x+t.bw/2,t.q.x)),ey=Math.max(t.y-t.bh/2,Math.min(t.y+t.bh/2,t.q.y));
        if(Math.hypot(ex-t.q.x,ey-t.q.y)>40){c.strokeStyle=col.ink;c.lineWidth=4;c.beginPath();c.moveTo(t.q.x,t.q.y);c.lineTo(ex,ey);c.stroke();}
        rr(c,t.x-t.bw/2,t.y-t.bh/2+6+dy,t.bw,t.bh,16);c.fillStyle=mix(col.third,col.ink,0.55);c.fill();
        rr(c,t.x-t.bw/2,t.y-t.bh/2+dy,t.bw,t.bh,16);c.fillStyle=col.paper;c.fill();
        c.fillStyle=col.ink;c.font="bold "+t.size+"px sans-serif";
        t.lines.forEach((l,i)=>c.fillText(l,t.x,t.y+dy+(i-(t.lines.length-1)/2)*t.size*1.15,p.w-60));
      }
    }
    c.restore();
  }
  return {draw,
    box:p=>[p.x-p.w/2,p.y-p.h/2,p.x+p.w/2,p.y+p.h/2],
    report:p=>{const anchors={};for(const q of pts(p))anchors[q.n]=[q.x,q.y];return {state:["land","named","route","arrived"][Math.round(Math.max(0,Math.min(3,p.s)))],anchors};}
  };
})();
