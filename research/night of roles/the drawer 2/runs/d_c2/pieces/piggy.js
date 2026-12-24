// 1 STATES: s0 pig with slot and empty window; s1 falling coins and a few inside; s2 window half full; s3 full window and bulging body; s4 cracked apart, coins on the floor.
// 2 MOVES: coin level, body size, falling coin size, crack gap and spilled coin positions glide; halfway shows a partial level, a slight bulge, a narrow crack with coins rolling out.
// 3 BOX: width about 74% (s0) to 90% (s4), height about 76%; box is the union of tail, snout, ears, falling and spilled coins and plaque.
// 4 ANCHORS: slot, window, body centre, label centre, from the same geometry.
// 5 INPUTS: only the label varies; it shrinks, wraps, then is cut inside a fixed plaque; "millions" are just longer text.
// 6 LEAST SIZES: text 40 px; coins radius 26 or more; slot 24 units thick; tail 24.
// 7 DEPTH: body and legs have light and dark tones; floor shadow; coins have rim and face; window ring and glint.
// 8 EDGES: the widest broken pig spans -440 to 455 and spilled coins stay within 460; falling coins start below -500.
KINDS["piggy"] = (function(){
  const cl=v=>Math.max(0,Math.min(1,v));
  const at=(a,s)=>{s=Math.max(0,Math.min(a.length-1,s));const i=Math.min(a.length-2,Math.floor(s));return a[i]+(a[i+1]-a[i])*(s-i);};
  const mix=(a,b,t)=>{const h=x=>[1,3,5].map(i=>parseInt(x.slice(i,i+2),16));const A=h(a),B=h(b);return "#"+A.map((v,i)=>Math.round(v+(B[i]-v)*t).toString(16).padStart(2,"0")).join("");};
  function geo(p){
    const s=p.s,u=Math.min(p.w/960,p.h/1100),rx=at([300,300,305,345,345],s),ry=at([230,230,233,265,265],s);
    const cy=270-ry,k=cl(s-3),gap=35*k,level=at([0,.2,.5,1,.12],s),slot=cy-ry+22;
    const drop=cl(s*2)*cl((3-s)*2),falling=[],spill=[];
    if(drop>0)for(let i=0;i<3;i++){
      const q=((s*2+(p.t||0)*.7+i/3+.15)%1+1)%1,sc=drop*cl(q*5)*cl((1-q)*5);
      if(sc>0)falling.push({x:-30,y:-450+(slot+450)*q,r:40*sc});
    }
    if(k>0)[[-420,310],[-300,338],[-190,315],[-80,342],[30,320],[140,340],[250,314],[345,340],[420,308]].forEach(q=>{
      const sc=cl(k*4);
      spill.push({x:q[0]*k,y:cy+100+(q[1]-cy-100)*k*k,rx:40*sc,ry:(40-16*k)*sc});
    });
    let x0=-rx-57-gap,x1=rx+75+gap,y0=cy-ry-40,y1=480;
    falling.forEach(o=>y0=Math.min(y0,o.y-o.r));
    spill.forEach(o=>{x0=Math.min(x0,o.x-o.rx);x1=Math.max(x1,o.x+o.rx);});
    return {u,rx,ry,cy,k,gap,level,slot,falling,spill,x0,x1,y0,y1};
  }
  function label(c,p,text,cx,cy,w,h,u){
    const X=p.x+u*cx,Y=p.y+u*cy,W=u*w;
    c.save();c.fillStyle=p.col.ink;c.textAlign="center";c.textBaseline="middle";
    let f=Math.max(40,Math.round(64*u));
    const set=()=>c.font="bold "+f+"px sans-serif";
    set();while(f>40&&c.measureText(text).width>W){f-=2;set();}
    const cut=t=>{if(c.measureText(t).width<=W)return t;let a=Array.from(t);while(a.length&&c.measureText(a.join("")+"…").width>W)a.pop();return a.join("")+"…";};
    let lines=[text];
    if(c.measureText(text).width>W&&u*h>=92){
      const words=text.split(" ");let first=words.shift();
      while(words.length&&c.measureText(first+" "+words[0]).width<=W)first+=" "+words.shift();
      if(words.length)lines=[first,words.join(" ")];
    }
    lines.forEach((t,i)=>c.fillText(cut(t),X,Y+(i-(lines.length-1)/2)*f*1.08));
    c.restore();
  }
  function draw(c,p,kit){
    const g=geo(p),C=p.col,{rx,ry,cy}=g;
    const E=(x,y,a,b,col)=>{c.fillStyle=col;c.beginPath();c.ellipse(x,y,a,b,0,0,Math.PI*2);c.fill();};
    const skin=C.accent,dark=mix(C.accent,"#000000",.25),light=mix(C.accent,"#ffffff",.3);
    const gold=C.third,rim=mix(C.third,"#000000",.35);
    const coin=(x,y,a,b)=>{E(x,y,a,b,rim);E(x,y,a*.76,b*.76,gold);E(x,y,a*.25,b*.45,mix(C.third,"#ffffff",.4));};
    const pig=()=>{
      c.strokeStyle=dark;c.lineWidth=24;c.lineCap="round";c.beginPath();c.moveTo(-rx+8,cy-20);c.bezierCurveTo(-rx-60,cy-80,-rx-60,cy+30,-rx-10,cy-20);c.stroke();
      [-190,-80,60,170].forEach((x,i)=>{c.fillStyle=i%2?skin:dark;c.fillRect(x,200,80,110);c.fillStyle=mix(C.accent,"#000000",.5);c.fillRect(x,286,80,24);});
      E(0,cy,rx,ry,dark);E(-12,cy-14,rx-18,ry-18,skin);
      E(-rx*.45,cy-ry*.55,rx*.2,ry*.12,light);
      c.fillStyle=dark;c.beginPath();c.moveTo(90,cy-ry*.85);c.lineTo(150,cy-ry-40);c.lineTo(215,cy-ry*.65);c.fill();
      E(rx+15,cy+10,60,70,light);E(rx,cy+10,11,18,dark);E(rx+38,cy+10,11,18,dark);
      E(rx*.66,cy-ry*.34,18,22,C.ink);
      c.fillStyle=C.ink;c.fillRect(-90,g.slot-12,120,24);
      const wx=-30,wy=cy+25,r=130;
      E(wx,wy,r+18,r+18,dark);E(wx,wy,r,r,mix(C.paper,C.ink,.12));
      c.save();c.beginPath();c.arc(wx,wy,r,0,Math.PI*2);c.clip();
      for(let row=0;row<6;row++)for(let j=0;j<6;j++){
        const h=row*48+26,sc=cl((g.level*290-h+26)/45);
        if(sc>0)coin(wx-145+j*56+(row%2)*28,wy+r-h,32*sc,30*sc);
      }
      c.restore();
      c.strokeStyle=C.paper;c.lineWidth=10;c.beginPath();c.arc(wx,wy,r-18,3.5,4.4);c.stroke();
    };
    const jag=[[50,-700],[50,cy-ry],[95,cy-ry*.5],[10,cy-ry*.1],[80,cy+ry*.35],[20,cy+ry*.7],[50,700]];
    c.save();c.translate(p.x,p.y);c.scale(g.u,g.u);
    c.save();c.globalAlpha*=.25;E(0,310,rx*.95,28,"#000000");c.restore();
    if(g.k<=0)pig();
    else [-1,1].forEach(m=>{
      c.save();c.translate(m*g.gap,0);
      c.beginPath();jag.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));
      c.lineTo(m*700,700);c.lineTo(m*700,-700);c.closePath();c.clip();
      pig();
      c.globalAlpha*=cl(g.k*4);c.strokeStyle=C.ink;c.lineWidth=14;c.beginPath();
      jag.slice(1,6).forEach((q,i)=>{const y=Math.max(cy-ry,Math.min(cy+ry,q[1]));i?c.lineTo(q[0],y):c.moveTo(q[0],y);});
      c.stroke();c.restore();
    });
    g.falling.forEach(o=>coin(o.x,o.y,o.r,o.r));
    g.spill.forEach(o=>coin(o.x,o.y,o.rx,o.ry));
    c.fillStyle=mix(C.paper,"#000000",.3);c.fillRect(-280,370,560,110);
    c.fillStyle=C.paper;c.fillRect(-280,370,560,100);
    c.restore();
    label(c,p,String(p.label),0,420,520,100,g.u);
  }
  function box(p){const g=geo(p);return [p.x+g.x0*g.u,p.y+g.y0*g.u,p.x+g.x1*g.u,p.y+g.y1*g.u];}
  function report(p){
    const g=geo(p),P=(x,y)=>[p.x+x*g.u,p.y+y*g.u];
    return {state:["empty","coins","half","full","broken"][Math.round(Math.max(0,Math.min(4,p.s)))],anchors:{slot:P(-30,g.slot),window:P(-30,g.cy+25),body:P(0,g.cy),label:P(0,420)}};
  }
  return {draw,box,report};
})();
