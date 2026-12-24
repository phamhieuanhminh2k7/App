KINDS["candle"] = (function(){
  const clamp=v=>Math.max(0,Math.min(1,v));
  const S=p=>Math.max(0,Math.min(4,p.s||0));
  const at=(s,a)=>{const i=Math.min(3,Math.floor(s)),f=s-i;return a[i]+(a[i+1]-a[i])*f;};
  function geo(p){
    const s=S(p),u=Math.min(p.w/960,p.h/1100),f=Math.max(40,64*u),txt=String(p.label==null?"":p.label);
    const H=at(s,[560,560,290,100,100]),top=300-H,fl=at(s,[0,1,1,.55,0]);
    return {s,u,f,txt,top,fl,
      pool:at(s,[0,0,130,285,285]),drip:at(s,[0,0,1,1,1]),smoke:clamp(s-3),
      lw:Math.min(p.w*.92,txt.length*f*.62+f),ly:p.y+470*u};
  }
  function ell(c,x,y,rx,ry,fill,ink){
    c.beginPath();c.ellipse(x,y,Math.max(0,rx),Math.max(0,ry),0,0,Math.PI*2);
    c.fillStyle=fill;c.fill();if(ink){c.strokeStyle=ink;c.stroke();}
  }
  function draw(c,p,kit){
    const g=geo(p),k=p.col,t=p.t||0,top=g.top;
    c.save();c.translate(p.x,p.y);c.scale(g.u,g.u);
    c.lineWidth=8;c.lineJoin="round";c.lineCap="round";
    const flick=1+.07*Math.sin(t*11)+.04*Math.sin(t*17),fy=top-95;
    if(g.fl>0){
      const a=c.globalAlpha;
      for(let i=0;i<4;i++){c.globalAlpha=a*.07*clamp(g.fl*2);ell(c,0,fy,(170-i*30)*g.fl*(.98+.02*flick),(170-i*30)*g.fl,k.accent);}
      c.globalAlpha=a;
    }
    ell(c,0,310,330,60,k.second,k.ink);
    ell(c,0,300,295,42,k.second,k.ink);
    if(g.pool>0)ell(c,0,300,g.pool,g.pool*.13,k.paper,k.ink);
    c.beginPath();c.moveTo(-85,top);c.lineTo(-85,295);c.quadraticCurveTo(0,330,85,295);c.lineTo(85,top);
    c.closePath();c.fillStyle=k.paper;c.fill();c.strokeStyle=k.ink;c.stroke();
    ell(c,0,top,85,22,k.paper,k.ink);
    if(g.drip>0){
      const room=300-top;
      [[-72,.7],[-28,.4],[48,.55],[76,.85]].forEach(d=>{
        const len=Math.max(0,(room*d[1]-10)*g.drip),x=d[0],y=top+14;
        c.globalAlpha=clamp(g.drip*4);
        c.beginPath();c.moveTo(x-11,y);c.lineTo(x-9,y+len);c.arc(x,y+len,11,Math.PI,0,true);c.lineTo(x+11,y);
        c.fillStyle=k.paper;c.fill();c.stroke();
      });
      c.globalAlpha=1;
    }
    c.beginPath();c.moveTo(0,top);c.quadraticCurveTo(-3,top-18,4,top-32);c.strokeStyle=k.ink;c.stroke();
    if(g.fl>0){
      const h=150*g.fl*flick,w=52*g.fl,b=top-22,sw=7*Math.sin(t*7)*g.fl;
      const shape=(hh,ww,col)=>{
        c.beginPath();c.moveTo(sw,b-hh);
        c.bezierCurveTo(ww*.5,b-hh*.65,ww,b-hh*.35,ww*.7,b-hh*.12);
        c.quadraticCurveTo(0,b+hh*.08,-ww*.7,b-hh*.12);
        c.bezierCurveTo(-ww,b-hh*.35,-ww*.5,b-hh*.65,sw,b-hh);
        c.fillStyle=col;c.fill();
      };
      shape(h,w,k.accent);shape(h*.55,w*.5,k.paper);
    }
    if(g.smoke>0){
      const b=top-36,h=300*g.smoke,w=45*Math.sin(t*2);
      c.globalAlpha=.7*g.smoke;c.strokeStyle=k.ink;c.lineWidth=12;
      c.beginPath();c.moveTo(4,b);
      c.bezierCurveTo(60+w*.3,b-h*.25,-60+w*.5,b-h*.45,w*.3,b-h*.65);
      c.bezierCurveTo(55+w*.4,b-h*.8,25+w,b-h*.95,-20+w*.6,b-h);
      c.stroke();c.globalAlpha=1;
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
    let t=g.top-36;
    if(g.fl>0)t=Math.min(t,g.top-95-170*g.fl,g.top-22-161*g.fl);
    if(g.smoke>0)t=Math.min(t,g.top-42-300*g.smoke);
    const hw=Math.max(334*u,g.txt?g.lw/2:0);
    return [p.x-hw,p.y+t*u,p.x+hw,g.txt?g.ly+g.f*.75:p.y+374*u];
  }
  function report(p){
    const g=geo(p);
    return {state:["new","lit","half","stub","out"][Math.round(g.s)],
      anchors:{wick:[p.x,p.y+(g.top-30)*g.u],dish:[p.x,p.y+310*g.u],label:[p.x,g.ly]}};
  }
  return {draw,box,report};
})();
