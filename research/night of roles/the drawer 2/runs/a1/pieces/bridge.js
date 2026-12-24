KINDS["bridge"] = (function(){
  const clamp=v=>Math.max(0,Math.min(1,v));
  const ease=v=>{v=clamp(v);return v*v*(3-2*v);};
  function geo(p){
    const s=Math.max(0,Math.min(4,p.s||0)),u=Math.min(p.w/960,p.h/1100),f=Math.max(40,64*u),txt=String(p.label==null?"":p.label);
    return {s,u,f,txt,oy:p.y-60*u,
      mid:ease(s),side:ease(s-1),deck:ease(s-2),truck:clamp(s-3),
      tx:-385+385*ease(s-3),
      lw:Math.min(p.w*.92,txt.length*f*.62+f),ly:p.y+420*u};
  }
  function draw(c,p,kit){
    const g=geo(p),k=p.col,t=p.t||0;
    c.save();c.translate(p.x,g.oy);c.scale(g.u,g.u);
    c.lineWidth=8;c.lineJoin="round";c.lineCap="round";
    const rect=(x,y,w,h,fill)=>{c.fillStyle=fill;c.fillRect(x,y,w,h);c.strokeStyle=k.ink;c.strokeRect(x,y,w,h);};
    c.fillStyle=k.second;c.fillRect(-340,200,680,140);
    [[-200,g.side],[0,g.mid],[200,g.side]].forEach(a=>{
      const h=200*a[1];
      if(h<=0)return;
      const y=240-h;
      rect(a[0]-36,y,72,h,k.paper);
      rect(a[0]-48,y,96,Math.min(22,h),k.paper);
      for(let q=y+65;q<230;q+=50){c.beginPath();c.moveTo(a[0]-36,q);c.lineTo(a[0]+36,q);c.stroke();}
    });
    c.fillStyle=k.second;c.fillRect(-340,230,680,110);
    c.strokeStyle=k.paper;c.lineWidth=6;
    for(let r=0;r<3;r++){
      const y=215+r*42,d=12*Math.sin(t*1.5+r*2);
      for(let x=-290+(r%2)*60;x<260;x+=150){c.beginPath();c.moveTo(x+d,y);c.quadraticCurveTo(x+30+d,y-12,x+60+d,y);c.stroke();}
    }
    c.lineWidth=8;
    [-1,1].forEach(d=>{
      c.beginPath();c.moveTo(d*476,0);c.lineTo(d*330,0);c.lineTo(d*345,110);c.lineTo(d*315,340);c.lineTo(d*476,340);c.closePath();
      c.fillStyle=k.third;c.fill();c.strokeStyle=k.ink;c.stroke();
    });
    if(g.deck>0){
      const w=760*g.deck;
      rect(-380,0,w,40,k.paper);
      c.fillStyle=k.ink;c.fillRect(-380,0,w,14);
      for(let x=-370;x<=-380+w;x+=74){c.beginPath();c.moveTo(x,0);c.lineTo(x,-30);c.stroke();}
      c.beginPath();c.moveTo(-380,-30);c.lineTo(-380+w,-30);c.stroke();
    }
    if(g.truck>0){
      c.save();c.globalAlpha=clamp(g.truck*5);c.translate(g.tx,0);
      rect(-86,-125,110,90,k.accent);
      c.beginPath();c.moveTo(30,-35);c.lineTo(30,-100);c.lineTo(65,-100);c.lineTo(86,-68);c.lineTo(86,-35);c.closePath();
      c.fillStyle=k.accent;c.fill();c.stroke();
      rect(40,-90,23,25,k.paper);
      [-50,52].forEach(x=>{
        c.beginPath();c.arc(x,-26,26,0,Math.PI*2);c.fillStyle=k.ink;c.fill();
        const a=(g.tx+385)/26;
        c.strokeStyle=k.paper;c.beginPath();c.moveTo(x-14*Math.cos(a),-26-14*Math.sin(a));c.lineTo(x+14*Math.cos(a),-26+14*Math.sin(a));c.stroke();
      });
      c.restore();
    }
    c.restore();
    if(g.txt){
      c.save();c.fillStyle=k.paper;c.fillRect(p.x-g.lw/2,g.ly-g.f*.75,g.lw,g.f*1.5);
      c.fillStyle=k.ink;c.font="bold "+g.f+"px sans-serif";c.textAlign="center";c.textBaseline="middle";
      c.fillText(g.txt,p.x,g.ly,g.lw-g.f*.5);c.restore();
    }
  }
  function box(p){
    const g=geo(p),u=g.u,hw=Math.max(480*u,g.txt?g.lw/2:0);
    const t=g.truck>0?-129:g.deck>0?-34:-4;
    return [p.x-hw,g.oy+t*u,p.x+hw,g.txt?g.ly+g.f*.75:g.oy+344*u];
  }
  function report(p){
    const g=geo(p);
    return {state:["gap","pillar","pillars","deck","truck"][Math.round(g.s)],
      anchors:{middle:[p.x,g.oy],truck:[p.x+g.tx*g.u,g.oy-75*g.u],label:[p.x,g.ly]}};
  }
  return {draw,box,report};
})();
