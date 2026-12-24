// 1 STATES: 0 pig with slot and empty window; 1 falling coins and a few inside; 2 window half full; 3 window full and pig bulging; 4 cracked halves and coins on the floor.
// 2 MOVES: coin level, swelling, split and spill glide with s; halfway shows a filling window, a widening pig or parting halves with coins on their way out.
// 3 BOX: k=min(w/960,h/1100); width is body plus tail and snout plus split, or spilled coins (about 67% to 99%); top is ears or falling coins, bottom 500k.
// 4 ANCHORS: slot, window, floor and label from the same geometry, in frame px.
// 5 INPUTS: only the label varies; it shrinks, wraps to two lines, then is width-limited inside its plate.
// 6 LEAST SIZES: text >=40 px; coins at least 36 across, slot 24 high.
// 7 DEPTH: pig and coins have two tones; floor contact shadow; ear folds, nostrils, window shine, coin rims.
// 8 EDGES: spill stays within +-474, falling coins below -475, swollen pig within +-430.
KINDS["piggy"] = (function(){
  const cl=(v,a,b)=>Math.max(a,Math.min(b,v));
  const kf=(s,a)=>{s=cl(s,0,a.length-1);const i=Math.min(a.length-2,Math.floor(s));return a[i]+(a[i+1]-a[i])*(s-i);};
  const mix=(a,b,t)=>{const n=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));const x=n(a),y=n(b);return "rgb("+x.map((v,i)=>Math.round(v+(y[i]-v)*t)).join(",")+")";};
  const ENDS=[[-440,305],[440,300],[-350,330],[345,332],[-60,322],[70,336],[-250,300],[250,305],[-150,338],[160,326],[-400,338],[405,338],[0,292],[-20,340]];
  function geo(p){
    const s=cl(p.s||0,0,4),t=p.t||0,k=Math.min(p.w/960,p.h/1100);
    const sw=kf(s,[1,1,1,1.14,1.14]),rx=270*sw,ry=210*sw,cy=240-ry,cr=cl(s-3,0,1),gap=70*cr;
    const falling=[],spill=[],f=kf(s,[0,1,1,0,0]);
    if(f>0)for(let i=0;i<3;i++){
      const u=((s*1.5+t*.7+i/3)%1+1)%1,r=34*f*Math.min(1,u*5,(1-u)*5);
      if(r>0)falling.push({x:0,y:-440+(cy-ry+440)*u,r});
    }
    if(cr>0)ENDS.forEach((e,i)=>{
      const u=cl(cr*1.35-(i%5)*.08,0,1);if(u<=0)return;
      const sx=(i%5-2)*30,sy=cy+(i%3)*30;
      spill.push({x:sx+(e[0]-sx)*u,y:sy+(e[1]-sy)*u*u,r:34*Math.min(1,u*4),q:1-.47*u});
    });
    let x0=-rx-54-gap,x1=rx+50+gap,y0=cy-ry-40;
    falling.concat(spill).forEach(o=>{x0=Math.min(x0,o.x-o.r);x1=Math.max(x1,o.x+o.r);y0=Math.min(y0,o.y-o.r);});
    return {s,t,k,sw,rx,ry,cy,cr,gap,falling,spill,x0,x1,y0,level:kf(s,[0,.14,.5,1,1])*(1-cr)};
  }
  function ell(c,x,y,rx,ry,f){c.fillStyle=f;c.beginPath();c.ellipse(x,y,rx,ry,0,0,Math.PI*2);c.fill();}
  function coin(c,col,x,y,r,q){
    if(r<=0)return;
    ell(c,x,y,r,r*q,mix(col.accent,col.ink,.35));
    ell(c,x,y-r*q*.08,r*.8,r*q*.8,col.accent);
    ell(c,x,y-r*q*.08,r*.35,r*q*.35,mix(col.accent,"#ffffff",.4));
  }
  function label(c,p,k){
    const col=p.col,min=40/k,ph=110,y=390,text=String(p.label==null?"":p.label);
    c.fillStyle=col.paper;c.strokeStyle=col.ink;c.lineWidth=6;c.beginPath();c.rect(-317,y+3,634,ph-6);c.fill();c.stroke();
    const font=f=>c.font="bold "+f+"px sans-serif";
    let f=Math.max(68,min);font(f);
    while(f>min&&c.measureText(text).width>590){f=Math.max(min,f-2);font(f);}
    let lines=[text];
    if(c.measureText(text).width>590&&min*2.2<=ph-8){
      const w=text.split(" ");let best=null;
      for(let i=1;i<w.length;i++){const l=[w.slice(0,i).join(" "),w.slice(i).join(" ")];const m=Math.max(c.measureText(l[0]).width,c.measureText(l[1]).width);if(!best||m<best.m)best={m,l};}
      if(best)lines=best.l;else{const h=Math.ceil(text.length/2);lines=[text.slice(0,h),text.slice(h)];}
    }
    c.fillStyle=col.ink;c.textAlign="center";c.textBaseline="middle";
    lines.forEach((l,i)=>c.fillText(l,0,y+ph/2+(i-(lines.length-1)/2)*f*1.1,590));
  }
  function pig(c,g,col){
    const {rx,ry,cy}=g,body=mix(col.third,col.paper,.3),dark=mix(col.third,col.ink,.25);
    c.fillStyle=dark;[-.6,-.25,.3,.62].forEach(a=>c.fillRect(a*rx-32,200,64,80));
    c.strokeStyle=dark;c.lineWidth=24;c.lineCap="round";c.beginPath();c.arc(-rx-20,cy-20,22,0,Math.PI*1.6);c.stroke();
    ell(c,0,cy,rx,ry,dark);
    ell(c,-8,cy-10,rx-12,ry-14,body);
    c.fillStyle=dark;c.beginPath();c.moveTo(rx*.45,cy-ry*.8);c.lineTo(rx*.72,cy-ry-40);c.lineTo(rx*.82,cy-ry*.5);c.closePath();c.fill();
    c.fillStyle=body;c.beginPath();c.moveTo(rx*.55,cy-ry*.78);c.lineTo(rx*.7,cy-ry-10);c.lineTo(rx*.76,cy-ry*.6);c.closePath();c.fill();
    ell(c,rx+5,cy-10,45,65,dark);ell(c,rx-3,cy-10,34,54,body);
    ell(c,rx,cy-32,12,16,col.ink);ell(c,rx,cy+12,12,16,col.ink);
    ell(c,rx*.68,cy-ry*.35,15,18,col.ink);
    c.fillStyle=col.ink;c.fillRect(-55,cy-ry+8,110,24);
    const wx=-175,wy=cy-105,ww=320,wh=220;
    c.save();c.beginPath();c.rect(wx,wy,ww,wh);c.fillStyle=col.paper;c.fill();c.clip();
    for(let i=0;i<30;i++){
      const a=cl(g.level*30-i,0,1),row=Math.floor(i/6);
      if(a>0)coin(c,col,wx+28+(i%6)*52+(row%2?5:-1),wy+wh-26-row*43-(1-a)*40,30*a,1);
    }
    c.restore();
    c.strokeStyle=col.ink;c.lineWidth=12;c.strokeRect(wx,wy,ww,wh);
    c.strokeStyle="rgba(255,255,255,0.6)";c.lineWidth=10;c.beginPath();c.moveTo(wx+22,wy+70);c.lineTo(wx+70,wy+22);c.stroke();
  }
  return {
    draw(c,p,kit){
      const g=geo(p),col=p.col;
      c.save();c.translate(p.x,p.y);c.scale(g.k,g.k);
      ell(c,0,280,g.rx*1.05+g.gap,22,"rgba(0,0,0,0.22)");
      if(g.cr<=0)pig(c,g,col);
      else{
        const zig=[[0,-600],[0,g.cy-g.ry],[-35,g.cy-110],[30,g.cy-40],[-30,g.cy+40],[35,g.cy+120],[0,300],[0,340]];
        [-1,1].forEach(z=>{
          c.save();c.translate(z*g.gap,0);
          c.beginPath();zig.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));
          c.lineTo(z*600,340);c.lineTo(z*600,-600);c.closePath();c.clip();
          pig(c,g,col);
          c.strokeStyle=col.ink;c.lineWidth=14*Math.min(1,g.cr*5);c.lineJoin="round";
          if(c.lineWidth>0){c.beginPath();zig.slice(1,7).forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.stroke();}
          c.restore();
        });
      }
      g.falling.forEach(o=>coin(c,col,o.x,o.y,o.r,1));
      g.spill.forEach(o=>coin(c,col,o.x,o.y,o.r,o.q));
      label(c,p,g.k);
      c.restore();
    },
    box(p){const g=geo(p),k=g.k;return [p.x+g.x0*k,p.y+g.y0*k,p.x+g.x1*k,p.y+500*k];},
    report(p){const g=geo(p),k=g.k,q=(x,y)=>[p.x+x*k,p.y+y*k];
      return {state:["empty","coins","half","full","broken"][Math.round(g.s)],anchors:{slot:q(0,g.cy-g.ry+20),window:q(-15,g.cy+5),floor:q(0,300),label:q(0,445)}};}
  };
})();
