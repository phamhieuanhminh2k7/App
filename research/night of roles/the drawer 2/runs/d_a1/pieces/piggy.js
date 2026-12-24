KINDS["piggy"] = (function(){
  const clamp=v=>Math.max(0,Math.min(1,v));
  const at=(s,a)=>{const i=Math.min(3,Math.floor(s)),f=s-i;return a[i]+(a[i+1]-a[i])*f;};
  function geo(p){
    const s=Math.max(0,Math.min(4,p.s||0)),u=Math.min(p.w/960,p.h/1100),f=Math.max(40,64*u),txt=String(p.label==null?"":p.label);
    const rx=at(s,[300,300,300,345,345]),ry=at(s,[230,230,230,275,275]);
    return {s,u,f,txt,rx,ry,cy:280-ry,
      level:at(s,[0,.22,.5,1,.12]),fall:clamp(s)*clamp(3-s),br:clamp(s-3),
      lw:Math.min(p.w*.92,txt.length*f*.62+f),ly:p.y+480*u};
  }
  function ell(c,x,y,rx,ry,fill,ink){
    c.beginPath();c.ellipse(x,y,rx,ry,0,0,Math.PI*2);c.fillStyle=fill;c.fill();
    if(ink){c.strokeStyle=ink;c.stroke();}
  }
  function draw(c,p,kit){
    const g=geo(p),k=p.col,t=p.t||0,rx=g.rx,ry=g.ry,cy=g.cy;
    c.save();c.translate(p.x,p.y);c.scale(g.u,g.u);
    c.lineWidth=8;c.lineJoin="round";c.lineCap="round";
    [-.62,-.3,.3,.6].forEach(q=>{
      c.fillStyle=k.accent;c.fillRect(q*rx-34,cy+ry*.6,68,330-cy-ry*.6);
      c.strokeStyle=k.ink;c.strokeRect(q*rx-34,cy+ry*.6,68,330-cy-ry*.6);
    });
    c.strokeStyle=k.ink;c.beginPath();c.moveTo(-rx+5,cy-20);
    c.bezierCurveTo(-rx-65,cy-10,-rx-45,cy-95,-rx-15,cy-55);c.stroke();
    c.beginPath();c.moveTo(rx*.4,cy-ry*.8);c.lineTo(rx*.65,cy-ry*.8-80);c.lineTo(rx*.77,cy-ry*.55);c.closePath();
    c.fillStyle=k.accent;c.fill();c.stroke();
    ell(c,0,cy,rx,ry,k.accent,k.ink);
    ell(c,rx,cy+15,50,72,k.accent,k.ink);
    ell(c,rx+8,cy-8,9,15,k.ink);ell(c,rx+8,cy+38,9,15,k.ink);
    ell(c,rx*.7,cy-65,15,15,k.ink);
    c.fillStyle=k.ink;c.fillRect(-55,cy-ry+16,110,18);
    const wr=ry*.62,wx=-45;
    ell(c,wx,cy+10,wr,wr,k.paper);
    c.save();c.beginPath();c.arc(wx,cy+10,wr,0,Math.PI*2);c.clip();
    const edge=cy+10+wr-2*wr*g.level;
    let row=0;
    for(let y=cy+10+wr-18;y>cy+10-wr-30;y-=30,row++){
      const a=clamp((y-edge+20)/30);
      if(a<=0)continue;
      c.globalAlpha=a;
      for(let x=wx-wr+(row%2)*31;x<wx+wr+31;x+=62)ell(c,x,y,32,19,k.third,k.ink);
    }
    c.restore();
    c.beginPath();c.arc(wx,cy+10,wr,0,Math.PI*2);c.strokeStyle=k.ink;c.lineWidth=14;c.stroke();c.lineWidth=8;
    if(g.fall>0){
      for(let i=0;i<3;i++){
        const q=(((t*.8+i/3+g.s*1.5+.17)%1)+1)%1;
        c.globalAlpha=g.fall*clamp(q*5)*clamp((1-q)*8);
        ell(c,0,cy-ry-200+215*q*q,30*(.45+.55*Math.abs(Math.cos(q*5))),30,k.third,k.ink);
      }
      c.globalAlpha=1;
    }
    if(g.br>0){
      const x=rx*.55,h=ry*.82,w=65*g.br;
      const zig=[0,35,-25,30,-30,20,0];
      c.globalAlpha=clamp(g.br*4);
      c.beginPath();
      zig.forEach((z,i)=>{const y=cy-h+2*h*i/6;i?c.lineTo(x+z-(i<6?w:0),y):c.moveTo(x+z,y);});
      for(let i=5;i>0;i--)c.lineTo(x+zig[i]+w,cy-h+2*h*i/6);
      c.closePath();c.fillStyle=k.ground;c.fill();c.strokeStyle=k.ink;c.stroke();
      const e=1-(1-g.br)*(1-g.br);
      [-430,-365,-300,-235,-170,-100,-30,45,120,195,260,325,385,440].forEach((tx,i)=>{
        const ty=355+(i%3)*15,x0=x,y0=cy+60;
        const px=x0+(tx-x0)*e,py=y0+(ty-y0)*e*e;
        ell(c,px,py,34,22,k.third,k.ink);
        ell(c,px,py,17,9,k.third,k.ink);
      });
      c.globalAlpha=1;
    }
    c.restore();
    if(g.txt){
      c.save();c.fillStyle=k.paper;c.fillRect(p.x-g.lw/2,g.ly-g.f*.75,g.lw,g.f*1.5);
      c.fillStyle=k.ink;c.font="bold "+g.f+"px sans-serif";c.textAlign="center";c.textBaseline="middle";
      c.fillText(g.txt,p.x,g.ly,g.lw-g.f*.5);c.restore();
    }
  }
  function box(p){
    const g=geo(p),u=g.u;
    let l=-g.rx-54,r=g.rx+54,t=Math.min(g.cy-g.ry,g.cy-g.ry*.8-80)-4,b=334;
    if(g.fall>0)t=Math.min(t,g.cy-g.ry-234);
    if(g.br>0){l=Math.min(l,-468);r=Math.max(r,478);b=411;}
    const hw=g.txt?g.lw/2:0;
    return [Math.min(p.x+l*u,p.x-hw),p.y+t*u,Math.max(p.x+r*u,p.x+hw),g.txt?g.ly+g.f*.75:p.y+b*u];
  }
  function report(p){
    const g=geo(p);
    return {state:["empty","coins","half","full","broken"][Math.round(g.s)],
      anchors:{slot:[p.x,p.y+(g.cy-g.ry+25)*g.u],window:[p.x-45*g.u,p.y+(g.cy+10)*g.u],label:[p.x,g.ly]}};
  }
  return {draw,box,report};
})();
