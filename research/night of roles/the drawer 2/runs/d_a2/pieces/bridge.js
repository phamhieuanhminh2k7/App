KINDS["bridge"] = (function(){
  var NAMES = ["gap","pillar","pillars","deck","truck"];
  var OY = -100;
  function cl(v){ return Math.max(0, Math.min(1, v)); }
  function lerp(a,b,t){ return a+(b-a)*t; }
  function geo(p){
    var u=Math.min(p.w/960,p.h/1100), s=p.s||0;
    var fs=Math.max(40,Math.round(68*u)), txt=String(p.label==null?"":p.label);
    var tw=Math.min(p.w*0.96,txt.length*fs*0.65);
    var ly=Math.min(p.y+(470+OY)*u,p.y+p.h/2-fs*0.7);
    var tr=cl(s-3);
    return {u:u,s:s,fs:fs,txt:txt,tw:tw,ly:ly,mid:cl(s),side:cl(s-1),deck:cl(s-2),tr:tr,tx:lerp(-600,0,tr)};
  }
  return {
    draw: function(c,p,kit){
      var g=geo(p), col=p.col, t=p.t||0;
      c.save();
      c.beginPath(); c.rect(p.x-p.w/2,p.y-p.h/2,p.w,p.h); c.clip();
      c.save(); c.translate(p.x,p.y+OY*g.u); c.scale(g.u,g.u);
      c.lineJoin="round"; c.lineCap="round"; c.lineWidth=7; c.strokeStyle=col.ink;
      function rect(x,y,w,h,f){ c.fillStyle=f; c.fillRect(x,y,w,h); c.strokeRect(x,y,w,h); }
      function water(alpha){
        c.globalAlpha=alpha; c.fillStyle=col.second; c.beginPath();
        c.moveTo(-340,380);
        for(var x=-340;x<=340;x+=20) c.lineTo(x,220+Math.sin(x/45+t*2)*9);
        c.lineTo(340,380); c.closePath(); c.fill(); c.globalAlpha=1;
      }
      water(1);
      function pillar(x,r){
        if(r<=0.001) return;
        var top=lerp(375,36,r);
        rect(x-36,top,72,380-top,col.paper);
        for(var y=top+55;y<375;y+=55){ c.beginPath(); c.moveTo(x-36,y); c.lineTo(x+36,y); c.stroke(); }
        rect(x-46,top,92,Math.min(20,380-top),col.paper);
      }
      pillar(-175,g.side); pillar(0,g.mid); pillar(175,g.side);
      water(0.5);
      c.beginPath();
      for(var x=-340;x<=340;x+=20){ var y=220+Math.sin(x/45+t*2)*9; if(x===-340) c.moveTo(x,y); else c.lineTo(x,y); }
      c.stroke();
      function bank(d){
        c.fillStyle=col.third; c.beginPath();
        c.moveTo(d*480,0); c.lineTo(d*330,0); c.lineTo(d*300,380); c.lineTo(d*480,380); c.closePath(); c.fill(); c.stroke();
        c.beginPath(); c.moveTo(d*470,70); c.lineTo(d*390,70); c.moveTo(d*430,150); c.lineTo(d*350,150); c.stroke();
      }
      bank(-1); bank(1);
      if(g.deck>0.001){
        var len=720*g.deck;
        rect(-360,0,len,36,col.ink);
        c.strokeStyle=col.paper; c.lineWidth=5; c.beginPath();
        for(var dx=-340;dx+30<-360+len;dx+=70){ c.moveTo(dx,18); c.lineTo(dx+30,18); }
        c.stroke(); c.strokeStyle=col.ink; c.lineWidth=7;
      }
      if(g.tr>0.001){
        var tx=g.tx;
        rect(tx-115,-132,145,96,col.accent);
        c.fillStyle=col.accent; c.beginPath();
        c.moveTo(tx+38,-36); c.lineTo(tx+38,-108); c.lineTo(tx+85,-108); c.lineTo(tx+115,-68); c.lineTo(tx+115,-36); c.closePath(); c.fill(); c.stroke();
        rect(tx+50,-96,34,28,col.paper);
        var W=[-75,-10,80];
        for(var i=0;i<3;i++){
          var wx=tx+W[i], a=tx/28;
          c.fillStyle=col.ink; c.beginPath(); c.arc(wx,-28,28,0,Math.PI*2); c.fill();
          c.strokeStyle=col.paper; c.lineWidth=5; c.beginPath();
          c.moveTo(wx-Math.cos(a)*15,-28-Math.sin(a)*15); c.lineTo(wx+Math.cos(a)*15,-28+Math.sin(a)*15); c.stroke();
          c.strokeStyle=col.ink; c.lineWidth=7;
        }
      }
      c.restore();
      if(g.txt){ c.font="bold "+g.fs+"px sans-serif"; c.textAlign="center"; c.textBaseline="middle"; c.fillStyle=col.paper; c.fillText(g.txt,p.x,g.ly,g.tw); }
      c.restore();
    },
    box: function(p){
      var g=geo(p), u=g.u, hw=Math.max(484*u,g.tw/2);
      var y0=(g.tr>0.001 && g.tx+119>-480)?-136:-4;
      return [Math.max(p.x-p.w/2,p.x-hw), p.y+(y0+OY)*u, Math.min(p.x+p.w/2,p.x+hw), Math.max(p.y+(384+OY)*u,g.ly+g.fs*0.6)];
    },
    report: function(p){
      var g=geo(p), u=g.u, Y=p.y+OY*u;
      return {state:NAMES[Math.max(0,Math.min(4,Math.round(g.s)))], anchors:{
        left:[p.x-405*u,Y], right:[p.x+405*u,Y], middle:[p.x,Y], truck:[p.x+g.tx*u,Y-85*u], label:[p.x,g.ly]}};
    }
  };
})();
