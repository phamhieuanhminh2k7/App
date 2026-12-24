// 1 STATES: whole = land with named dots; pin = pin on focus; near = focus central and large; distance = dashed line with the distance, view framing both places.
// 2 MOVES: pin falls (half: in mid air); camera and sizes glide (half: partly zoomed); line grows while the camera reframes, distance fades in.
// 3 BOX: every state 100% x 100% of slot (map card plus shadow); box = [x-w/2, y-h/2, x+w/2, y+h/2].
// 4 ANCHORS: each place name -> its dot after the current camera transform.
// 5 INPUTS: long names and distance wrap; extra places find free spots; the last view's zoom adapts to how far apart the two places are.
// 6 LEAST SIZES: text 40 px; dots 32 px; pin 56 px wide; line 10 px.
// 7 DEPTH: card, land, tags, dots and pin have two tones and a contact shadow; details are coastline, fields, highlights and the pin's hole.
// 8 EDGES: the map is clipped to the card; a name fades out before its tag reaches the edge.
KINDS["zoom"] = (function(){
  const cl=v=>Math.max(0,Math.min(1,v)), ez=v=>{v=cl(v);return v*v*(3-2*v);}, lp=(a,b,t)=>a+(b-a)*t;
  const mix=(a,b,t)=>{const f=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));const A=f(a),B=f(b);return "rgb("+A.map((v,i)=>Math.round(v+(B[i]-v)*t)).join(",")+")";};
  const rr=(c,x,y,w,h,r)=>{c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath();};
  const hit=(a,b)=>a[0]<b[2]&&a[2]>b[0]&&a[1]<b[3]&&a[3]>b[1];
  function geo(p){
    const x0=p.x-p.w/2,y0=p.y-p.h/2,H=p.h-14,cy=y0+H/2;
    const P=p.places.map(q=>({n:String(q[0]),x:x0+p.w*(0.18+0.64*cl(q[1])),y:y0+H*(0.16+0.68*cl(q[2]))}));
    let fi=P.findIndex(q=>q.n===String(p.focus)),oi=P.findIndex(q=>q.n===String(p.other));
    if(fi<0)fi=0;if(oi<0)oi=P.length>1?(fi+1)%P.length:fi;
    const F=P[fi],O=P[oi];
    const z3=Math.max(1,Math.min(2.2,(p.w-340)/(Math.abs(O.x-F.x)||1),(H-420)/(Math.abs(O.y-F.y)||1)));
    const views=[{z:1,fx:F.x,fy:F.y,big:0},{z:2.4,fx:p.x,fy:cy,big:1},{z:z3,fx:p.x-(O.x-F.x)*z3/2,fy:cy-(O.y-F.y)*z3/2,big:0.4}];
    return {x0,y0,H,cy,P,F,O,fi,oi,views};
  }
  function view(g,s){
    const e=ez(s-1),d=ez(s-2),[a,b,c]=g.views;
    const m=k=>lp(lp(a[k],b[k],e),c[k],d);
    return {z:m("z"),fx:m("fx"),fy:m("fy"),big:m("big")};
  }
  const proj=(g,v,q)=>({x:v.fx+(q.x-g.F.x)*v.z,y:v.fy+(q.y-g.F.y)*v.z});
  const dotR=(i,g,v)=>i===g.fi?18+18*v.big:i===g.oi?18+6*v.big:16+4*v.big;
  function wrap(c,s,max){
    const out=[];let cur="";
    for(let word of s.split(/\s+/)){
      const t=cur?cur+" "+word:word;
      if(c.measureText(t).width<=max){cur=t;continue;}
      if(cur)out.push(cur);cur="";
      for(const ch of word){if(cur&&c.measureText(cur+ch).width>max){out.push(cur);cur="";}cur+=ch;}
    }
    if(cur)out.push(cur);
    if(out.length>3){out.length=3;let l=out[2];while(l&&c.measureText(l+"…").width>max)l=l.slice(0,-1);out[2]=l+"…";}
    return out;
  }
  function tag(c,p,s,size){
    c.font="bold "+size+"px sans-serif";
    const lines=wrap(c,s,p.w*0.3);
    return {lines,size,bw:Math.max(0,...lines.map(l=>c.measureText(l).width))+28,bh:lines.length*size*1.15+14};
  }
  function layout(c,p,g,vi,tags,dist){
    const v=g.views[vi],S=g.P.map(q=>proj(g,v,q)),B=[g.x0+32,g.y0+32,g.x0+p.w-32,g.y0+g.H-32];
    const obs=S.map((q,i)=>{const r=dotR(i,g,v)+4;return [q.x-r,q.y-r,q.x+r,q.y+r];});
    const F=S[g.fi],R=28+24*v.big;obs.push([F.x-R,F.y-R*3.1,F.x+R,F.y]);
    const out=[];let dp=null;
    const clampBox=(x,y,t)=>({x:Math.max(B[0]+t.bw/2,Math.min(B[2]-t.bw/2,x)),y:Math.max(B[1]+t.bh/2,Math.min(B[3]-t.bh/2,y))});
    const free=(x,y,t)=>{const r=[x-t.bw/2,y-t.bh/2,x+t.bw/2,y+t.bh/2];return obs.some(o=>hit(r,o))?null:r;};
    const place=i=>{
      const t=tags[i],q=S[i],r=dotR(i,g,v);
      if(q.x<g.x0||q.x>g.x0+p.w||q.y<g.y0||q.y>g.y0+g.H){out[i]={x:0,y:r+12+t.bh/2};return;}
      let got=null;
      for(const d of [12,44,90]){
        const hw=t.bw/2+r+d,hh=t.bh/2+r+d;
        for(const [a,b] of [[0,hh],[-hw,0],[hw,0],[0,-hh],[hw*0.8,hh],[-hw*0.8,hh],[hw*0.8,-hh],[-hw*0.8,-hh]]){
          const n=clampBox(q.x+a,q.y+b,t),box=free(n.x,n.y,t);if(box){got={n,box};break;}
        }
        if(got)break;
      }
      if(!got){let best=1e12;for(let x=B[0]+t.bw/2;x<=B[2]-t.bw/2;x+=20)for(let y=B[1]+t.bh/2;y<=B[3]-t.bh/2;y+=20){const d=(x-q.x)**2+(y-q.y)**2;if(d<best){const box=free(x,y,t);if(box){got={n:{x,y},box};best=d;}}}}
      const n=got?got.n:clampBox(q.x,q.y+r+t.bh,t);
      if(got)obs.push(got.box);
      out[i]={x:n.x-q.x,y:n.y-q.y};
    };
    place(g.fi);if(g.oi!==g.fi)place(g.oi);
    if(vi===2){
      const O=S[g.oi],dx=O.x-F.x,dy=O.y-F.y,L=Math.hypot(dx,dy)||1,nx=-dy/L,ny=dx/L;
      search:for(const off of [0,80,-80,150,-150,230,-230,320,-320])for(const t of [0.5,0.38,0.62]){
        const n=clampBox(F.x+dx*t+nx*off,F.y+dy*t+ny*off,dist),box=free(n.x,n.y,dist);
        if(box){obs.push(box);dp={x:n.x-(F.x+O.x)/2,y:n.y-(F.y+O.y)/2};break search;}
      }
      if(!dp){const n=clampBox((F.x+O.x)/2,B[1],dist);obs.push([n.x-dist.bw/2,n.y-dist.bh/2,n.x+dist.bw/2,n.y+dist.bh/2]);dp={x:n.x-(F.x+O.x)/2,y:n.y-(F.y+O.y)/2};}
    }
    g.P.forEach((q,i)=>{if(i!==g.fi&&i!==g.oi)place(i);});
    return {out,dp};
  }
  function draw(c,p){
    const col=p.col,g=geo(p),v=view(g,p.s),{x0,y0,H}=g;
    c.save();c.lineJoin="round";c.lineCap="round";c.textAlign="center";c.textBaseline="middle";
    const tags=g.P.map((q,i)=>tag(c,p,q.n,i===g.fi?50:44)),dist=tag(c,p,String(p.distance),52);
    const lay=[0,1,2].map(i=>layout(c,p,g,i,tags,dist));
    const e=ez(p.s-1),d=ez(p.s-2);
    rr(c,x0,y0+14,p.w,H,36);c.fillStyle=mix(col.second,col.ink,0.45);c.fill();
    rr(c,x0,y0,p.w,H,36);c.fillStyle=mix(col.second,col.paper,0.55);c.fill();
    c.save();c.clip();
    c.save();c.translate(v.fx,v.fy);c.scale(v.z,v.z);c.translate(-g.F.x,-g.F.y);
    const land=dy=>{c.beginPath();for(let i=0;i<=96;i++){const a=i/96*Math.PI*2,ca=Math.cos(a),sa=Math.sin(a),k=0.455+0.014*Math.sin(a*7+1)+0.01*Math.sin(a*13);const x=p.x+Math.sign(ca)*Math.pow(Math.abs(ca),0.4)*p.w*k,y=g.cy+Math.sign(sa)*Math.pow(Math.abs(sa),0.4)*H*k+dy;i?c.lineTo(x,y):c.moveTo(x,y);}c.closePath();};
    land(14);c.fillStyle=mix(col.third,col.ink,0.35);c.fill();
    land(0);c.fillStyle=mix(col.third,col.paper,0.45);c.fill();c.strokeStyle=col.paper;c.lineWidth=7;c.stroke();
    c.fillStyle=mix(col.third,col.paper,0.3);
    for(let i=0;i<18;i++){c.beginPath();c.ellipse(x0+p.w*(0.12+0.76*((i*0.618)%1)),y0+H*(0.12+0.76*((i*0.287+0.1)%1)),22,11,0,0,7);c.fill();}
    c.restore();
    const S=g.P.map(q=>proj(g,v,q)),F=S[g.fi],O=S[g.oi];
    if(d>0){
      c.strokeStyle=col.ink;c.lineWidth=10;c.setLineDash([24,22]);c.beginPath();c.moveTo(F.x,F.y);c.lineTo(lp(F.x,O.x,d),lp(F.y,O.y,d));c.stroke();c.setLineDash([]);
    }
    S.forEach((q,i)=>{
      const r=dotR(i,g,v);
      c.fillStyle=mix(col.third,col.ink,0.6);c.beginPath();c.arc(q.x,q.y+6,r,0,7);c.fill();
      c.fillStyle=i===g.fi?col.accent:col.ink;c.beginPath();c.arc(q.x,q.y,r,0,7);c.fill();
      c.fillStyle=col.paper;c.beginPath();c.arc(q.x-r*0.3,q.y-r*0.3,r*0.3,0,7);c.fill();
    });
    const k=cl(p.s);
    if(k>0){
      const R=28+24*v.big,tip=lp(y0+R*3.2,F.y,k*k);
      c.globalAlpha=cl(k*4);
      c.fillStyle=mix(col.third,col.ink,0.6);c.beginPath();c.ellipse(F.x,F.y+4,R*0.7*k,R*0.2*k,0,0,7);c.fill();
      const by=tip-R*2;
      const shape=()=>{c.beginPath();c.moveTo(F.x,tip);c.lineTo(F.x-R*0.87,by+R*0.5);c.arc(F.x,by,R,Math.PI*5/6,Math.PI/6);c.closePath();};
      shape();c.fillStyle=col.accent;c.fill();
      c.save();shape();c.clip();c.fillStyle=mix(col.accent,col.ink,0.3);c.fillRect(F.x,by-R,R,R*3);c.restore();
      shape();c.strokeStyle=col.paper;c.lineWidth=5;c.stroke();
      c.fillStyle=col.paper;c.beginPath();c.arc(F.x,by,R*0.36,0,7);c.fill();
      c.globalAlpha=1;
    }
    const pill=(t,x,y,alpha)=>{
      const inset=Math.min(x-t.bw/2-x0,x0+p.w-x-t.bw/2,y-t.bh/2-y0,y0+H-y-t.bh/2),a=alpha*cl(inset/30);
      if(a<=0)return;
      c.globalAlpha=a;
      rr(c,x-t.bw/2,y-t.bh/2+6,t.bw,t.bh,16);c.fillStyle=mix(col.third,col.ink,0.55);c.fill();
      rr(c,x-t.bw/2,y-t.bh/2,t.bw,t.bh,16);c.fillStyle=col.paper;c.fill();
      c.fillStyle=col.ink;c.font="bold "+t.size+"px sans-serif";
      t.lines.forEach((l,i)=>c.fillText(l,x,y+(i-(t.lines.length-1)/2)*t.size*1.15));
      c.globalAlpha=1;
    };
    g.P.forEach((q,i)=>{
      const m=ax=>lp(lp(lay[0].out[i][ax],lay[1].out[i][ax],e),lay[2].out[i][ax],d);
      pill(tags[i],S[i].x+m("x"),S[i].y+m("y"),1);
    });
    pill(dist,(F.x+O.x)/2+lay[2].dp.x,(F.y+O.y)/2+lay[2].dp.y,cl((p.s-2.6)/0.35));
    c.restore();
    c.restore();
  }
  return {draw,
    box:p=>[p.x-p.w/2,p.y-p.h/2,p.x+p.w/2,p.y+p.h/2],
    report:p=>{const g=geo(p),v=view(g,p.s),anchors={};for(const q of g.P){const s=proj(g,v,q);anchors[q.n]=[s.x,s.y];}return {state:["whole","pin","near","distance"][Math.round(Math.max(0,Math.min(3,p.s)))],anchors};}
  };
})();
