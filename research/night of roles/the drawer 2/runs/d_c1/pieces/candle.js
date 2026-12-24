// 1 STATES: 0 tall unlit candle on a dish; 1 flame and glow; 2 half height with drips and a wax pool; 3 short stub, wide pool, small flame; 4 no flame, smoke curl.
// 2 MOVES: height, pool width, drip length, flame size and smoke length glide with s; halfway shows a small flame, a shorter candle, a growing pool or a shrinking flame under rising smoke.
// 3 BOX: k=min(w/960,h/1100); width 660k (69%); height from the highest of wick, flame, glow or smoke down to the label bottom at 530k (about 73% new, 52% out).
// 4 ANCHORS: wick, top, dish and label, from the same geometry, in frame px.
// 5 INPUTS: only the label varies; it shrinks, wraps to two lines, then is width-limited inside its plate.
// 6 LEAST SIZES: text >=40 px; wick 24, drips 28, smoke 26 design units (slot-scaled).
// 7 DEPTH: candle light and shaded side, dish two tones; contact shadow under dish; rim line and candle band.
// 8 EDGES: all extents are fixed inside 960x1100; glow radius <=150 and smoke <=260 stay below the top.
KINDS["candle"] = (function(){
  const cl=(v,a,b)=>Math.max(a,Math.min(b,v));
  const kf=(s,a)=>{s=cl(s,0,a.length-1);const i=Math.min(a.length-2,Math.floor(s));return a[i]+(a[i+1]-a[i])*(s-i);};
  const mix=(a,b,t)=>{const n=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));const x=n(a),y=n(b);return "rgb("+x.map((v,i)=>Math.round(v+(y[i]-v)*t)).join(",")+")";};
  function geo(p){
    const s=cl(p.s||0,0,4),t=p.t||0,k=Math.min(p.w/960,p.h/1100);
    const H=kf(s,[500,500,250,90,90]),ty=270-H,a=kf(s,[0,1,1,.6,0]),m=kf(s,[0,0,0,0,1]);
    const fh=150*a*(1+.05*Math.sin(t*11)),base=ty-30,gy=base-fh*.45,gr=150*a;
    let top=ty-48;
    if(a>0) top=Math.min(top,base-fh,gy-gr);
    if(m>0) top=Math.min(top,ty-36-260*m-13);
    return {s,t,k,H,ty,a,m,fh,base,gy,gr,top,pool:kf(s,[0,0,150,250,250]),drip:kf(s,[0,0,1,1,1])};
  }
  function ell(c,x,y,rx,ry,f){c.fillStyle=f;c.beginPath();c.ellipse(x,y,rx,ry,0,0,Math.PI*2);c.fill();}
  function label(c,p,k){
    const col=p.col,min=40/k,ph=110,y=420,text=String(p.label==null?"":p.label);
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
  return {
    draw(c,p,kit){
      const g=geo(p),col=p.col,{ty,a,m,t}=g;
      c.save();c.translate(p.x,p.y);c.scale(g.k,g.k);
      ell(c,0,350,330,30,"rgba(0,0,0,0.22)");
      ell(c,0,310,300,55,mix(col.second,col.ink,.35));
      c.fillStyle=mix(col.second,col.ink,.35);c.fillRect(-300,280,600,30);
      ell(c,0,280,300,55,col.second);
      c.strokeStyle=mix(col.second,col.paper,.5);c.lineWidth=10;c.beginPath();c.ellipse(0,280,276,43,0,0,Math.PI*2);c.stroke();
      if(a>0){c.save();c.globalAlpha*=.16;ell(c,0,g.gy,g.gr,g.gr,col.accent);ell(c,0,g.gy,g.gr*.68,g.gr*.68,col.accent);c.restore();}
      const wax=mix(col.paper,col.third,.18),shade=mix(col.paper,col.ink,.25);
      if(g.pool>0)ell(c,0,276,g.pool,g.pool*.17,shade);
      ell(c,0,270,85,24,wax);
      c.fillStyle=wax;c.fillRect(-85,ty,170,270-ty);
      c.fillStyle=shade;c.fillRect(35,ty,50,270-ty);
      c.fillStyle=col.third;c.fillRect(-85,270-Math.min(44,g.H*.4),170,14);
      ell(c,0,ty,85,24,mix(col.paper,col.ink,.08));
      if(g.drip>0){
        c.lineCap="round";c.lineWidth=28;
        [[-78,.75,wax],[-28,.45,wax],[72,.9,shade]].forEach(d=>{
          const len=Math.max(0,g.H-20)*d[1]*g.drip;
          c.strokeStyle=d[2];c.globalAlpha=Math.min(1,g.drip*4);c.beginPath();c.moveTo(d[0],ty+12);c.lineTo(d[0],ty+12+len);c.stroke();
        });
        c.globalAlpha=1;
      }
      c.lineCap="round";c.strokeStyle=col.ink;c.lineWidth=24;c.beginPath();c.moveTo(0,ty);c.lineTo(0,ty-36);c.stroke();
      if(a>0){
        const flame=(fw,fh,fill)=>{const b=g.base,sw=Math.sin(t*9)*7*a;c.fillStyle=fill;c.beginPath();c.moveTo(sw,b-fh);c.bezierCurveTo(fw*.4,b-fh*.65,fw,b-fh*.45,fw*.8,b-fh*.2);c.bezierCurveTo(fw*.5,b+fh*.04,-fw*.5,b+fh*.04,-fw*.8,b-fh*.2);c.bezierCurveTo(-fw,b-fh*.45,-fw*.4,b-fh*.65,sw,b-fh);c.fill();};
        flame(52*a,g.fh,col.accent);flame(26*a,g.fh*.55,mix(col.accent,"#ffffff",.65));
      }
      if(m>0){
        c.strokeStyle=mix(col.ink,col.paper,.5);c.globalAlpha=Math.min(1,m*2);c.lineWidth=26;c.lineJoin="round";c.beginPath();
        for(let i=0;i<=30;i++){const u=i/30,x=Math.sin(u*7-t*2)*40*u*m,y=ty-36-260*m*u;i?c.lineTo(x,y):c.moveTo(x,y);}
        c.stroke();c.globalAlpha=1;
      }
      label(c,p,g.k);
      c.restore();
    },
    box(p){const g=geo(p),k=g.k;return [p.x-330*k,p.y+g.top*k,p.x+330*k,p.y+530*k];},
    report(p){const g=geo(p),k=g.k,q=(x,y)=>[p.x+x*k,p.y+y*k];
      return {state:["new","lit","half","stub","out"][Math.round(g.s)],anchors:{wick:q(0,g.ty-36),top:q(0,g.ty),dish:q(0,280),label:q(0,475)}};}
  };
})();
