KINDS["candle"] = (function(){
  var NAMES = ["new","lit","half","stub","out"];
  function cl(v){ return Math.max(0, Math.min(1, v)); }
  function lerp(a,b,t){ return a+(b-a)*t; }
  function kf(s,a){ s=Math.max(0,Math.min(a.length-1,s||0)); var i=Math.min(a.length-2,Math.floor(s)); return lerp(a[i],a[i+1],s-i); }
  function rgba(hex,a){ var h=String(hex).replace("#",""); if(h.length===3) h=h[0]+h[0]+h[1]+h[1]+h[2]+h[2]; var n=parseInt(h.slice(0,6),16); return "rgba("+(n>>16&255)+","+(n>>8&255)+","+(n&255)+","+a+")"; }
  function geo(p){
    var u=Math.min(p.w/960,p.h/1100), s=p.s||0;
    var fs=Math.max(40,Math.round(68*u)), txt=String(p.label==null?"":p.label);
    var tw=Math.min(p.w*0.96,txt.length*fs*0.65);
    var ly=Math.min(p.y+465*u,p.y+p.h/2-fs*0.7);
    var H=kf(s,[520,520,260,90,90]), top=300-H;
    return {u:u,s:s,fs:fs,txt:txt,tw:tw,ly:ly,H:H,top:top,
      fl:kf(s,[0,1,1,0.55,0]), pool:kf(s,[0,70,140,265,265]), drip:cl(s-1), smoke:cl(s-3)};
  }
  function ell(c,x,y,rx,ry,fill){ c.beginPath(); c.ellipse(x,y,Math.max(0.1,rx),Math.max(0.1,ry),0,0,Math.PI*2); c.fillStyle=fill; c.fill(); c.stroke(); }
  return {
    draw: function(c,p,kit){
      var g=geo(p), col=p.col, t=p.t||0, top=g.top;
      c.save();
      c.beginPath(); c.rect(p.x-p.w/2,p.y-p.h/2,p.w,p.h); c.clip();
      c.save(); c.translate(p.x,p.y); c.scale(g.u,g.u);
      c.lineJoin="round"; c.lineCap="round"; c.lineWidth=8; c.strokeStyle=col.ink;
      var fy=top-90;
      if(g.fl>0.001){
        var R=230*g.fl*(1+0.03*Math.sin(t*7));
        var gr=c.createRadialGradient(0,fy,0,0,fy,Math.max(1,R));
        gr.addColorStop(0,rgba(col.accent,0.55*cl(g.fl*2))); gr.addColorStop(1,rgba(col.accent,0));
        c.fillStyle=gr; c.beginPath(); c.arc(0,fy,R,0,Math.PI*2); c.fill();
      }
      ell(c,0,320,330,58,col.second);
      ell(c,0,310,280,40,col.second);
      if(g.pool>1) ell(c,0,305,g.pool,g.pool*0.13,col.paper);
      c.fillStyle=col.paper; c.beginPath();
      c.moveTo(-80,top); c.lineTo(-80,300); c.quadraticCurveTo(0,328,80,300); c.lineTo(80,top); c.closePath(); c.fill(); c.stroke();
      ell(c,0,top,80,20,col.paper);
      if(g.drip>0.001){
        var D=[[-66,0.55,17],[38,0.8,15],[70,0.4,13]];
        for(var i=0;i<D.length;i++){
          var d=D[i], len=Math.min(g.H-8,(40+g.H*d[1]*0.7))*g.drip, r=d[2]*g.drip;
          c.fillStyle=col.paper; c.beginPath();
          c.moveTo(d[0]-r,top+10); c.lineTo(d[0]-r,top+10+len);
          c.arc(d[0],top+10+len,r,Math.PI,0,true);
          c.lineTo(d[0]+r,top+10); c.fill(); c.stroke();
        }
      }
      c.beginPath(); c.moveTo(0,top); c.quadraticCurveTo(-3,top-20,6,top-36);
      c.strokeStyle=col.paper; c.lineWidth=16; c.stroke();
      c.strokeStyle=col.ink; c.lineWidth=7; c.stroke();
      c.lineWidth=8;
      if(g.fl>0.001){
        var k=g.fl, sway=Math.sin(t*9)*7*k, hh=140*k*(1+0.06*Math.sin(t*13)), by=top-24;
        c.fillStyle=col.accent; c.beginPath();
        c.moveTo(sway,by-hh);
        c.bezierCurveTo(16*k,by-hh*0.65,52*k,by-hh*0.4,42*k,by-hh*0.18);
        c.bezierCurveTo(30*k,by+12*k,-30*k,by+12*k,-42*k,by-hh*0.18);
        c.bezierCurveTo(-52*k,by-hh*0.4,-16*k,by-hh*0.65,sway,by-hh);
        c.fill(); c.lineWidth=5*cl(k*2)+0.1; c.stroke();
        c.fillStyle=col.paper; c.beginPath(); c.ellipse(0,by-hh*0.22,15*k,28*k,0,0,Math.PI*2); c.fill();
      }
      if(g.smoke>0.001){
        c.strokeStyle=col.paper;
        c.globalAlpha=0.85*cl(g.smoke*4); c.lineWidth=12; c.beginPath();
        var L=420*g.smoke;
        for(var j=0;j<=30;j++){
          var q=j/30, x=6+Math.sin(q*9-t*2)*55*q, y=top-42-L*q;
          if(j===0) c.moveTo(x,y); else c.lineTo(x,y);
        }
        c.stroke(); c.globalAlpha=1;
      }
      c.restore();
      if(g.txt){ c.font="bold "+g.fs+"px sans-serif"; c.textAlign="center"; c.textBaseline="middle"; c.fillStyle=col.paper; c.fillText(g.txt,p.x,g.ly,g.tw); }
      c.restore();
    },
    box: function(p){
      var g=geo(p), u=g.u, y0=g.top-44;
      if(g.fl>0.001) y0=Math.min(y0,g.top-90-230*g.fl,g.top-24-150*g.fl);
      if(g.smoke>0.001) y0=Math.min(y0,g.top-48-420*g.smoke);
      var hw=Math.max(334*u,g.txt?g.tw/2:0);
      var y1=p.y+382*u;
      if(g.txt) y1=Math.max(y1,g.ly+g.fs*0.5);
      return [p.x-hw, Math.max(p.y-p.h/2,p.y+y0*u), p.x+hw, y1];
    },
    report: function(p){
      var g=geo(p), u=g.u;
      return {state:NAMES[Math.max(0,Math.min(4,Math.round(g.s)))], anchors:{
        wick:[p.x,p.y+(g.top-36)*u], dish:[p.x,p.y+320*u], label:[p.x,g.ly]}};
    }
  };
})();
