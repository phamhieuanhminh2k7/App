// 1 STATES: s0 pale regions with names; s1 side 0 regions in accent; s2 side 1 regions in the second colour; s3 two large counts with side names above the map.
// 2 MOVES: 0-1 and 1-2 colour circles spread from each place (half: discs inside regions); 2-3 count cards fade in and rise 24px in the space above the map while numbers count up (half: half faded).
// 3 BOX: width 96% always; height from the map top to the slot's 96% bottom, plus, once k = ease(s-2) > 0, the cards above (200 + 24*k px).
// 4 ANCHORS: each name -> its place point, mapped from 0..1 into the inner part of the map.
// 5 INPUTS: more places make smaller cells and 40px names with free-spot search; long names end in an ellipsis; counts are shrunk to fit their card.
// 6 LEAST SIZES: text 40px; borders are 6px lines, the smallest region or card that matters is well over 24px.
// 7 DEPTH: land has a side tone and shadow plus border lines; cards have a shadow, two tones and a colour stripe.
// 8 EDGES: room for the cards is reserved above the map and their text never enters the map; regions and names stay within the map card.
KINDS["sides"] = (function(){
  const cl=v=>Math.max(0,Math.min(1,v)), ez=v=>{v=cl(v);return v*v*(3-2*v);};
  function mix(a,b,t){const h=s=>[1,3,5].map(i=>parseInt(s.slice(i,i+2),16));const A=h(a),B=h(b);return "rgb("+A.map((v,i)=>Math.round(v+(B[i]-v)*t)).join(",")+")";}
  function geo(p){
    const x0=p.x-p.w*0.48,y0=p.y-p.h*0.48+224,W=p.w*0.96,H=p.y+p.h*0.48-12-y0;
    const pts=(p.places||[]).map(a=>({n:String(a[0]),side:Number(a[3])===1?1:0,x:x0+W*(0.14+0.72*cl(a[1])),y:y0+H*(0.12+0.76*cl(a[2]))}));
    return {x0,y0,W,H,pts};
  }
  function rr(c,x,y,w,h,r){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath();}
  function path(c,a,dy){c.beginPath();a.forEach((q,i)=>i?c.lineTo(q[0],q[1]+dy):c.moveTo(q[0],q[1]+dy));c.closePath();}
  function land(G){
    const out=[];
    for(let i=0;i<120;i++){const a=i/120*Math.PI*2,u=Math.cos(a),v=Math.sin(a),w=1+0.018*Math.sin(a*7)+0.012*Math.sin(a*13+2);
      out.push([G.x0+G.W/2+Math.sign(u)*Math.pow(Math.abs(u),0.35)*G.W*0.455*w,G.y0+G.H/2+Math.sign(v)*Math.pow(Math.abs(v),0.35)*G.H*0.455*w]);}
    return out;
  }
  function clip(poly,a,b){
    const nx=b.x-a.x,ny=b.y-a.y,mx=(a.x+b.x)/2,my=(a.y+b.y)/2,f=q=>(q[0]-mx)*nx+(q[1]-my)*ny,out=[];
    poly.forEach((q,i)=>{const r=poly[(i+1)%poly.length],u=f(q),v=f(r);
      if(u<=0)out.push(q);
      if((u<0&&v>0)||(u>0&&v<0)){const t=u/(u-v);out.push([q[0]+(r[0]-q[0])*t,q[1]+(r[1]-q[1])*t]);}});
    return out;
  }
  const over=(a,b)=>Math.max(0,Math.min(a[2],b[2])-Math.max(a[0],b[0]))*Math.max(0,Math.min(a[3],b[3])-Math.max(a[1],b[1]));
  function place(q,tw,th,obs,B){
    let best=null,bs=1e18,near=1e18,found=null;
    const test=(cx,cy)=>{cx=Math.max(B[0]+tw/2,Math.min(B[2]-tw/2,cx));cy=Math.max(B[1]+th/2,Math.min(B[3]-th/2,cy));
      const r=[cx-tw/2-4,cy-th/2-4,cx+tw/2+4,cy+th/2+4];let s=0;obs.forEach(o=>s+=over(r,o));return {cx,cy,s};};
    const t=test(q.x,q.y);if(!t.s)return t;
    for(let y=B[1]+th/2;y<=B[3]-th/2;y+=16) for(let x=B[0]+tw/2;x<=B[2]-tw/2;x+=24){
      const u=test(x,y),d=Math.hypot(x-q.x,y-q.y);
      if(u.s<bs){bs=u.s;best=u;} if(!u.s&&d<near){near=d;found=u;}}
    return found||best||t;
  }
  function fit(c,s,max){if(c.measureText(s).width<=max)return s;let a=Array.from(s);while(a.length>1&&c.measureText(a.join("")+"…").width>max)a.pop();return a.join("")+"…";}
  return {
    draw(c,p,kit){
      const G=geo(p),col=p.col,s=p.s,P=G.pts,k=ez(s-2);
      c.save();c.textAlign="center";c.textBaseline="middle";
      if(k>0){
        const cw=(G.W-104)/2,top=G.y0-200-24*k;
        c.save();c.globalAlpha*=k;
        [0,1].forEach(i=>{
          const x=G.x0+40+i*(cw+24),tone=i?col.second:col.accent,n=Math.round(P.filter(q=>q.side===i).length*cl((s-2)/0.95));
          rr(c,x,top+8,cw,200,28);c.fillStyle=mix(tone,col.ink,0.45);c.fill();
          rr(c,x,top,cw,200,28);c.fillStyle=col.paper;c.fill();
          rr(c,x+20,top+14,cw-40,16,8);c.fillStyle=tone;c.fill();
          c.fillStyle=col.ink;c.font="bold 100px sans-serif";c.fillText(String(n),x+cw/2,top+88,cw-30);
          c.font="bold 44px sans-serif";c.fillText(fit(c,String((p.sideNames||[])[i]||""),cw-30),x+cw/2,top+164);});
        c.restore();
      }
      rr(c,G.x0,G.y0+12,G.W,G.H,40);c.fillStyle=mix(col.third,col.ink,0.4);c.fill();
      rr(c,G.x0,G.y0,G.W,G.H,40);c.fillStyle=mix(col.third,col.paper,0.6);c.fill();c.clip();
      const L=land(G);
      path(c,L,16);c.fillStyle=mix(col.third,col.ink,0.3);c.fill();
      path(c,L,8);c.fillStyle=mix(col.paper,col.ink,0.45);c.fill();
      const pale=mix(col.paper,col.ink,0.1);
      path(c,L,0);c.fillStyle=pale;c.fill();
      const cells=P.map((a,i)=>{let poly=L;P.forEach((b,j)=>{if(i!==j&&Math.hypot(a.x-b.x,a.y-b.y)>1)poly=clip(poly,a,b);});return poly;});
      P.forEach((q,i)=>{
        const f=ez(s-q.side),poly=cells[i];
        if(poly.length<3)return;
        if(f>0){c.save();path(c,poly,0);c.clip();
          const R=Math.max(...poly.map(v=>Math.hypot(v[0]-q.x,v[1]-q.y)))+2;
          c.beginPath();c.arc(q.x,q.y,R*f,0,7);c.fillStyle=q.side?col.second:col.accent;c.fill();c.restore();}});
      cells.forEach(poly=>{if(poly.length<3)return;path(c,poly,0);c.strokeStyle=col.ink;c.lineWidth=6;c.lineJoin="round";c.stroke();});
      const size=P.length>7?40:50;
      c.font="bold "+size+"px sans-serif";
      const obs=[],B=[G.x0+14,G.y0+14,G.x0+G.W-14,G.y0+G.H-14];
      P.forEach(q=>{
        const t=fit(c,q.n,G.W*(P.length>7?0.32:0.4)),tw=c.measureText(t).width+24,th=size+16,at=place(q,tw,th,obs,B);
        obs.push([at.cx-tw/2,at.cy-th/2,at.cx+tw/2,at.cy+th/2]);
        rr(c,at.cx-tw/2,at.cy-th/2,tw,th,16);c.fillStyle=col.paper;c.fill();
        c.fillStyle=col.ink;c.fillText(t,at.cx,at.cy+2);});
      c.restore();
    },
    box(p){const y0=p.y-p.h*0.48+224,k=ez(p.s-2);return [p.x-p.w*0.48,k>0?y0-200-24*k:y0,p.x+p.w*0.48,p.y+p.h*0.48];},
    report(p){const a={};geo(p).pts.forEach(q=>a[q.n]=[q.x,q.y]);return {state:["plain","first","both","counted"][Math.round(cl(p.s/3)*3)],anchors:a};}
  };
})();
