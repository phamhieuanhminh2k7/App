KINDS["piggy"] = (function(){
  var NAMES = ["empty","coins","half","full","broken"];
  var FLOOR = 290;
  function cl(v){ return Math.max(0, Math.min(1, v)); }
  function lerp(a,b,t){ return a+(b-a)*t; }
  function kf(s,a){ s=Math.max(0,Math.min(a.length-1,s||0)); var i=Math.min(a.length-2,Math.floor(s)); return lerp(a[i],a[i+1],s-i); }
  function geo(p){
    var u=Math.min(p.w/990,p.h/990), s=p.s||0;
    var fs=Math.max(40,Math.round(72*u)), txt=String(p.label==null?"":p.label);
    var tw=Math.min(p.w*0.96,txt.length*fs*0.65);
    var ly=Math.min(p.y+420*u,p.y+p.h/2-fs*0.7);
    var rx=kf(s,[305,305,310,345,335]), ry=kf(s,[240,240,245,290,270]);
    return {u:u,s:s,fs:fs,txt:txt,tw:tw,ly:ly,rx:rx,ry:ry,cy:FLOOR-45-ry,
      level:kf(s,[0,0.17,0.5,1,0]), fall:kf(s,[0,1,1,0,0]), full:kf(s,[0,0,0,1,0]), b:cl(s-3)};
  }
  function ell(c,x,y,rx,ry,fill){ c.beginPath(); c.ellipse(x,y,rx,ry,0,0,Math.PI*2); c.fillStyle=fill; c.fill(); c.stroke(); }
  return {
    draw: function(c,p,kit){
      var g=geo(p), col=p.col, t=p.t||0, rx=g.rx, ry=g.ry, cy=g.cy, b=g.b;
      c.save();
      c.beginPath(); c.rect(p.x-p.w/2,p.y-p.h/2,p.w,p.h); c.clip();
      c.save(); c.translate(p.x,p.y); c.scale(g.u,g.u);
      c.lineJoin="round"; c.lineCap="round"; c.lineWidth=8;
      c.strokeStyle=col.paper;
      c.beginPath(); c.moveTo(-440,FLOOR+8); c.lineTo(440,FLOOR+8); c.stroke();
      c.strokeStyle=col.ink;
      function pig(){
        var L=[-0.55,-0.25,0.25,0.55];
        for(var i=0;i<4;i++){ c.fillStyle=col.accent; c.fillRect(L[i]*rx-36,FLOOR-90,72,90); c.strokeRect(L[i]*rx-36,FLOOR-90,72,90); }
        c.beginPath(); c.moveTo(-rx+8,cy); c.bezierCurveTo(-rx-70,cy-10,-rx-55,cy-90,-rx-25,cy-55); c.bezierCurveTo(-rx-5,cy-25,-rx-45,cy-15,-rx-60,cy-40);
        c.strokeStyle=col.accent; c.lineWidth=14; c.stroke(); c.strokeStyle=col.ink; c.lineWidth=8;
        ell(c,0,cy,rx,ry,col.accent);
        c.fillStyle=col.accent; c.beginPath();
        c.moveTo(rx*0.35,cy-ry*0.9); c.lineTo(rx*0.6,cy-ry-75); c.lineTo(rx*0.72,cy-ry*0.66); c.closePath(); c.fill(); c.stroke();
        ell(c,rx-5,cy-10,60,80,col.accent);
        ell(c,rx+5,cy-34,10,16,col.ink); ell(c,rx+5,cy+16,10,16,col.ink);
        ell(c,rx*0.66,cy-ry*0.34,13,13,col.ink);
        ell(c,-30,cy-ry+16,74,14,col.ink);
        var wr=ry*0.6, wx=-35, wy=cy+12;
        c.save(); c.beginPath(); c.arc(wx,wy,wr,0,Math.PI*2); c.fillStyle=col.paper; c.fill(); c.clip();
        if(g.level>0.001){
          var surf=wy+wr-2*wr*g.level, r=28;
          c.lineWidth=5;
          for(var row=0,y=wy+wr-15;y>surf-10 && row<20;row++,y-=25){
            for(var x=wx-wr+(row%2)*r;x<=wx+wr+r;x+=2*r-2) ell(c,x,y,r,17,col.third);
          }
        }
        c.restore();
        c.beginPath(); c.arc(wx,wy,wr,0,Math.PI*2); c.lineWidth=12; c.stroke(); c.lineWidth=8;
      }
      if(g.full>0.001){
        var P=[[-72,-4],[-30,-20],[12,-5]];
        for(var k=0;k<3;k++) ell(c,P[k][0],cy-ry+16+(P[k][1]-12)*g.full,32*g.full,32*g.full,col.third);
      }
      var Z=[[0,-600],[0,cy-ry],[-45,cy-ry*0.55],[30,cy-ry*0.2],[-35,cy+ry*0.2],[35,cy+ry*0.6],[0,cy+ry],[0,600]];
      if(b<=0.001) pig();
      else {
        for(var d=-1;d<=1;d+=2){
          c.save(); c.translate(d*30*b,FLOOR); c.rotate(d*0.11*b); c.translate(0,-FLOOR);
          c.save(); c.beginPath(); c.moveTo(d*700,-600);
          for(var j=0;j<Z.length;j++) c.lineTo(Z[j][0],Z[j][1]);
          c.lineTo(d*700,600); c.closePath(); c.clip(); pig(); c.restore();
          c.globalAlpha=cl(b*3); c.beginPath(); c.moveTo(Z[1][0],Z[1][1]);
          for(var m=2;m<7;m++) c.lineTo(Z[m][0],Z[m][1]);
          c.stroke(); c.globalAlpha=1;
          c.restore();
        }
      }
      if(g.fall>0.001){
        var end=cy-ry+10;
        c.globalAlpha=g.fall;
        for(var n=0;n<3;n++){
          var q=((t*0.7+g.s*1.5+n/3+0.2)%1+1)%1;
          ell(c,-30,lerp(-445,end,q*q),38*Math.max(0.25,Math.abs(Math.cos(q*7))),38*(q>0.9?(1-q)*10:1)+0.1,col.third);
        }
        c.globalAlpha=1;
      }
      if(b>0.001){
        var S=[[-400,0],[-330,22],[-260,-4],[-185,30],[-110,6],[-45,34],[20,8],[80,36],[145,4],[215,28],[285,-2],[350,24],[405,2],[-20,-12]];
        c.globalAlpha=cl(b*4);
        for(var e=0;e<S.length;e++) ell(c,S[e][0]*b,lerp(cy+40,FLOOR+S[e][1],b*b),38,lerp(38,19,b),col.third);
        c.globalAlpha=1;
      }
      c.restore();
      if(g.txt){ c.font="bold "+g.fs+"px sans-serif"; c.textAlign="center"; c.textBaseline="middle"; c.fillStyle=col.paper; c.fillText(g.txt,p.x,g.ly,g.tw); }
      c.restore();
    },
    box: function(p){
      var g=geo(p), u=g.u;
      var hw=Math.max((444+48*g.b)*u,g.tw/2);
      var y0=g.cy-g.ry-80;
      if(g.fall>0.001) y0=Math.min(y0,-485);
      return [p.x-hw, p.y+y0*u, p.x+hw, Math.max(p.y+(FLOOR+60)*u,g.ly+g.fs*0.6)];
    },
    report: function(p){
      var g=geo(p), u=g.u;
      return {state:NAMES[Math.max(0,Math.min(4,Math.round(g.s)))], anchors:{
        slot:[p.x-30*u,p.y+(g.cy-g.ry+16)*u], window:[p.x-35*u,p.y+(g.cy+12)*u], floor:[p.x,p.y+FLOOR*u], label:[p.x,g.ly]}};
    }
  };
})();
