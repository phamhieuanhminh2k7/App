KINDS["cook"] = (function(){
  var G = 440, NAMES = ["stirring","going","taking","back","adding"];
  function cl(v,a,b){ return Math.max(a,Math.min(b,v)); }
  function mix(a,b,f){ return a+(b-a)*f; }
  function ik(a,t,l,bend){
    var dx=t[0]-a[0], dy=t[1]-a[1], r=Math.hypot(dx,dy)||1, d=cl(r,20,2*l-0.5), ux=dx/r, uy=dy/r;
    var h=Math.sqrt(Math.max(0,l*l-d*d/4))*bend;
    return [[a[0]+ux*d/2+uy*h, a[1]+uy*d/2-ux*h],[a[0]+ux*d, a[1]+uy*d]];
  }
  function width(s,fs){
    var w=0;
    Array.from(s).forEach(function(ch){
      if(/[ijlI.,'|!:; ]/.test(ch)) w+=0.29;
      else if(/[frt\-()]/.test(ch)) w+=0.39;
      else if(/[MW@%]/.test(ch)) w+=0.95;
      else if(/[mw]/.test(ch)) w+=0.89;
      else if(/[A-Z]/.test(ch)) w+=0.72;
      else if(ch.charCodeAt(0)>0x2E7F) w+=1;
      else w+=0.61;
    });
    return w*fs;
  }
  function wrap(s,fs,max){
    var lines=[], cur="";
    s.split(/\s+/).filter(Boolean).forEach(function(word){
      var joined=cur?cur+" "+word:word;
      if(width(joined,fs)<=max){ cur=joined; return; }
      if(cur) lines.push(cur);
      cur="";
      Array.from(word).forEach(function(ch){
        if(cur && width(cur+ch+"-",fs)>max){ lines.push(cur+"-"); cur=""; }
        cur+=ch;
      });
    });
    if(cur) lines.push(cur);
    return lines;
  }
  function scene(p){
    var k=Math.min(p.w/960,p.h/1100), s=cl(p.s||0,0,4), t=p.t||0, col=p.col, ink=col.ink, out=[];
    function key(a){ var i=Math.min(Math.floor(s),3); return mix(a[i],a[i+1],s-i); }
    function line(a,b,w,c,al){ out.push({k:"l",pts:[a,b],w:w,c:c,al:al}); }
    function circ(x,y,r,c,al,o){ out.push({k:"c",x:x,y:y,r:r,c:c,al:al,o:o}); }
    function poly(pts,c,al,o){ out.push({k:"p",pts:pts,c:c,al:al,o:o}); }
    function rect(x,y,w,h,c,al){ poly([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],c,al,true); }
    function limb(a,j,b,w,c){ line(a,j,w+10,ink); line(j,b,w+10,ink); line(a,j,w,c); line(j,b,w,c); }

    var fs=Math.max(44,40.5/k), lines=wrap(String(p.label),fs,265);
    var textW=lines.reduce(function(m,l){ return Math.max(m,width(l,fs)); },0);
    var lw=Math.max(152,textW+22), lh=fs*1.1*lines.length+fs*0.15, jw=Math.max(80,lw/2+8);
    var wide=cl((jw-80)/40,0,1);

    var face=cl(key([-1,1,1,-1,-1])*2.5,-1,1), walk=key([0,1,0,1,0]);
    var hx=key([-120,30,180-(jw-80),20,-80]), lean=key([0.1,0.08,0,0.06,0.03]);
    var ph=Math.PI/2+(hx-30)/55+0.22*Math.sin(t*3)*walk;
    var hy=G-232+walk*(4-5*Math.abs(Math.cos(ph)));
    var hip=[hx,hy], u=[Math.sin(lean)*face,-Math.cos(lean)];
    var sh=[hx+u[0]*165,hy+u[1]*165], hd=[hx+u[0]*245,hy+u[1]*245];
    var shelfX=Math.min(350,470-jw);
    var jx=key([shelfX,shelfX,Math.min(338,470-jw),-100,-214]), jy=G-key([520,520,540,310,500]);
    var rot=key([0,0,0,0,-1.75])+0.05*Math.sin(t*7)*cl(s-3,0,1);
    var hold=key([0,0,1,1,1]), stir=cl(1-s,0,1), pour=cl((s-3.5)*2,0,1);
    var sp=[-262+28*Math.cos(t*4), G-405+9*Math.sin(t*4)];
    function jp(x,y){ var c=Math.cos(rot), n=Math.sin(rot); return [jx+x*c-y*n, jy+x*n+y*c]; }
    var feet=[], legs=[], arms=[], i;
    for(i=0;i<2;i++){
      var a=ph+i*Math.PI, side=i?1:-1;
      var f=[mix(hx+side*36, hx+face*68*Math.sin(a), walk), G-walk*36*Math.max(0,Math.cos(a))];
      feet.push(f); legs.push(ik(hip,f,120,face));
      var free=[sh[0]+side*14-walk*face*60*Math.sin(a), sh[1]+180];
      if(i===1) free=[mix(free[0],sp[0],stir), mix(free[1],sp[1],stir)];
      var g=jp(i?45:-30, i?55:72);
      if(s<3) g=[mix(jx+(i?-72:-84),g[0],cl(s-2,0,1)), mix(jy+(i?20:55),g[1],cl(s-2,0,1))];
      arms.push(ik(sh,[mix(free[0],g[0],hold), mix(free[1],g[1],hold)],95,-face));
    }
    line([-465,G+20],[465,G+20],10,ink);
    // shelves
    rect(245,G-440,215,22,col.third);
    rect(245,G-240,215,22,col.third);
    rect(270,G-330,70,90,col.paper); rect(278,G-348,54,18,col.second);
    rect(365,G-316,70,76,col.paper); rect(373,G-334,54,18,col.accent);
    // stove
    rect(-440,G-230,250,230,col.second);
    rect(-410,G-160,190,130,col.paper);
    circ(-390,G-196,13,ink); circ(-340,G-196,13,ink);
    function leg(i){
      limb(hip,legs[i][0],legs[i][1],46,col.second);
      var e=legs[i][1]; line([e[0],e[1]],[e[0]+face*30,e[1]],32,ink);
    }
    function arm(i){
      limb(sh,arms[i][0],arms[i][1],36,col.accent);
      circ(arms[i][1][0],arms[i][1][1],22,col.paper,1,true);
    }
    leg(0); arm(0); leg(1);
    line(hip,sh,106,ink); line(hip,sh,94,col.accent);
    var n=[-u[1]*face, u[0]*face];
    function at(d,o){ return [hx+u[0]*d+n[0]*o, hy+u[1]*d+n[1]*o]; }
    poly([at(-62,-28),at(-62,50),at(130,46),at(130,-8),at(10,-28)],col.paper,1,true);
    // spoon and pot
    var h=arms[1][1];
    var se=[mix(-248,h[0],stir), mix(G-420,h[1],stir)];
    line(se,[-310+24*Math.cos(t*4)*stir,G-300],14,ink);
    rect(-385,G-350,170,120,col.third);
    line([-395,G-350],[-205,G-350],18,ink);
    // jar
    var e=jw-25;
    poly([jp(-jw,-62),jp(-e,-80),jp(e,-80),jp(jw,-62),jp(jw,80),jp(-jw,80)],col.paper,1,true);
    poly([jp(-55,-98),jp(55,-98),jp(55,-80),jp(-55,-80)],col.accent,1,true);
    arm(1);
    var x=hd[0], y=hd[1];
    circ(x,y,58,col.paper,1,true);
    circ(x+face*14,y-4,7,ink); circ(x+face*40,y-4,7,ink);
    line([x+face*18,y+28],[x+face*38,y+26],6,ink);
    circ(x-30,y-90,30,col.paper,1,true); circ(x+30,y-90,30,col.paper,1,true); circ(x,y-102,36,col.paper,1,true);
    rect(x-40,y-92,80,52,col.paper);
    // label: a wide one turns with the jar when tipped, so it stays on it
    var ang=rot*mix(0.25,1,wide*cl(s-3,0,1));
    var c=Math.cos(ang), sn=Math.sin(ang), m=jp(0,lines.length>1?0:12);
    function lp(x,y){ return [m[0]+x*c-y*sn, m[1]+x*sn+y*c]; }
    poly([lp(-lw/2,-lh/2),lp(lw/2,-lh/2),lp(lw/2,lh/2),lp(-lw/2,lh/2)],col.paper,1,true);
    lines.forEach(function(l,j){
      var q=lp(0,(j-(lines.length-1)/2)*fs*1.1);
      out.push({k:"t",s:l,x:q[0],y:q[1],fs:fs,c:ink,mw:lw,al:1,ang:ang});
    });
    if(pour>0){
      var mo=jp(0,-92);
      for(i=0;i<9;i++){
        var q=(t*1.4+i/9)%1;
        circ(mo[0]-q*22+(i%3-1)*9, mix(mo[1]+6,G-362,q), 6, ink, pour);
      }
      [-392,-357,-232].forEach(function(sx,j){
        var r=(t*0.6+j/3)%1, yy=G-375-r*55, w=10*Math.sin(t*3+j*2);
        line([sx,yy],[sx+w,yy-30],11,col.paper,pour*(1-r*0.6));
        line([sx+w,yy-30],[sx-w,yy-62],11,col.paper,pour*(1-r*0.6));
      });
    }
    var name=String(p.name), tw=cl(width(name,fs)*1.06+40,110,900), th=fs*1.4;
    var tx=cl(hd[0],-474+tw/2,474-tw/2), ty=hd[1]-150-th/2;
    rect(tx-tw/2,ty-th/2,tw,th,col.paper);
    out.push({k:"t",s:name,x:tx,y:ty,fs:fs,c:ink,mw:tw-12,al:1});
    return {out:out,k:k,s:s,feet:[(feet[0][0]+feet[1][0])/2,(feet[0][1]+feet[1][1])/2]};
  }
  return {
    draw:function(c,p,kit){
      var S=scene(p);
      c.save(); c.translate(p.x,p.y); c.scale(S.k,S.k); c.lineCap="round"; c.lineJoin="round";
      S.out.forEach(function(q){
        var al=q.al===undefined?1:q.al;
        if(al<=0.01) return;
        c.save(); c.globalAlpha*=al;
        if(q.k==="l"){ c.strokeStyle=q.c; c.lineWidth=q.w; c.beginPath(); c.moveTo(q.pts[0][0],q.pts[0][1]); c.lineTo(q.pts[1][0],q.pts[1][1]); c.stroke(); }
        else if(q.k==="t"){ c.fillStyle=q.c; c.font="bold "+q.fs+"px sans-serif"; c.textAlign="center"; c.textBaseline="middle"; c.translate(q.x,q.y); c.rotate(q.ang||0); c.fillText(q.s,0,0,q.mw); }
        else {
          c.beginPath();
          if(q.k==="c") c.arc(q.x,q.y,q.r,0,Math.PI*2);
          else { q.pts.forEach(function(v,i){ if(i) c.lineTo(v[0],v[1]); else c.moveTo(v[0],v[1]); }); c.closePath(); }
          c.fillStyle=q.c; c.fill();
          if(q.o){ c.strokeStyle=p.col.ink; c.lineWidth=6; c.stroke(); }
        }
        c.restore();
      });
      c.restore();
    },
    box:function(p){
      var S=scene(p), b=[1e9,1e9,-1e9,-1e9];
      function add(x,y,r){ b[0]=Math.min(b[0],x-r); b[1]=Math.min(b[1],y-r); b[2]=Math.max(b[2],x+r); b[3]=Math.max(b[3],y+r); }
      S.out.forEach(function(q){
        if(q.al!==undefined&&q.al<=0.01) return;
        if(q.k==="c") add(q.x,q.y,q.r+(q.o?3:0));
        else if(q.k==="t"){ if(!q.ang){ add(q.x-q.mw/2,q.y,q.fs*0.6); add(q.x+q.mw/2,q.y,q.fs*0.6); } }
        else q.pts.forEach(function(v){ add(v[0],v[1],q.k==="l"?q.w/2:(q.o?3:0)); });
      });
      return [p.x+b[0]*S.k,p.y+b[1]*S.k,p.x+b[2]*S.k,p.y+b[3]*S.k];
    },
    report:function(p){
      var S=scene(p);
      return {state:NAMES[Math.round(S.s)],anchors:{feet:[p.x+S.feet[0]*S.k,p.y+S.feet[1]*S.k]}};
    }
  };
})();
