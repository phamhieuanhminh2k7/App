// 1 STATES: s0 two banks and water; s1 one stone pillar; s2 two more pillars; s3 a road deck across; s4 a truck near the middle.
// 2 MOVES: pillar heights rise from the water, deck length grows from the left bank, truck x and opacity glide; halfway shows half-risen pillars, a half deck, a truck partway.
// 3 BOX: width 920/960 = 96% always; height from the bank tops (or truck top) to the plaque bottom, about 47% to 62%.
// 4 ANCHORS: gap centre, middle pillar top, deck end, truck centre, label centre, from the same geometry.
// 5 INPUTS: only the label varies; it shrinks, wraps, then is cut inside a fixed plaque.
// 6 LEAST SIZES: text 40 px; pillars 80 units wide, deck 40 thick, wheels radius 30.
// 7 DEPTH: banks, pillars, deck and truck have light and dark tones; shadows under banks, pillars and truck; grass edge, mortar lines, lane dashes, window.
// 8 EDGES: the truck starts with its rear at the left bank edge and the deck ends on the right bank, so nothing leaves the slot.
KINDS["bridge"] = (function(){
  const cl=v=>Math.max(0,Math.min(1,v));
  const mix=(a,b,t)=>{const h=x=>[1,3,5].map(i=>parseInt(x.slice(i,i+2),16));const A=h(a),B=h(b);return "#"+A.map((v,i)=>Math.round(v+(B[i]-v)*t).toString(16).padStart(2,"0")).join("");};
  function geo(p){
    const s=p.s,u=Math.min(p.w/960,p.h/1100),a=cl(s),b=cl(s-1),d=cl(s-2),k=cl(s-3);
    const tx=-350+350*k;
    return {u,a,b,d,k,tx,end:-380+760*d,y0:k>0?-260:-100};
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
    const g=geo(p),C=p.col,t=p.t||0;
    const R=(x,y,w,h,col)=>{c.fillStyle=col;c.fillRect(x,y,w,h);};
    const E=(x,y,rx,ry,col)=>{c.fillStyle=col;c.beginPath();c.ellipse(x,y,rx,ry,0,0,Math.PI*2);c.fill();};
    c.save();c.translate(p.x,p.y);c.scale(g.u,g.u);
    const water=C.second;
    R(-300,90,600,160,water);R(-300,200,600,50,mix(water,"#000000",.25));
    [[-1,g.b],[0,g.a],[1,g.b]].forEach(q=>{
      const x=q[0]*180,k=q[1];
      if(k<=0)return;
      const top=170-230*k;
      c.save();c.globalAlpha*=.3*k;E(x+10,170,64,16,"#000000");c.restore();
      const stone=mix(C.paper,C.ink,.3);
      R(x-40,top,80,170-top,stone);R(x+10,top,30,170-top,mix(stone,"#000000",.25));
      for(let y=top+40;y<165;y+=40)R(x-40,y,80,5,mix(stone,"#000000",.4));
      R(x-40,top,80,Math.min(12,170-top),mix(stone,"#ffffff",.35));
    });
    c.strokeStyle=mix(water,"#ffffff",.45);c.lineWidth=8;c.lineCap="round";
    for(let i=0;i<8;i++){const x=-250+i*70+8*Math.sin(t*2+i),y=185+(i%3)*22;c.beginPath();c.moveTo(x-18,y);c.lineTo(x+18,y);c.stroke();}
    [-1,1].forEach(m=>{
      const x=m<0?-460:300,land=C.third;
      R(x,-60,160,310,mix(land,"#000000",.25));
      R(m<0?x:x+40,-60,120,310,land);
      R(x,-60,160,18,mix(land,"#ffffff",.35));
      R(x,-100,160,40,mix(land,"#000000",.1));
      R(x,238,160,22,mix(land,"#000000",.55));
    });
    if(g.d>0){
      const w=g.end+380;
      c.save();c.globalAlpha*=.25;R(-300,-60,Math.max(0,Math.min(600,g.end+300)),16,"#000000");c.restore();
      R(-380,-100,w,40,mix(C.ink,C.paper,.25));R(-380,-72,w,12,C.ink);
      for(let x=-360;x+36<g.end;x+=80)R(x,-90,36,8,C.paper);
    }
    if(g.k>0){
      c.save();c.globalAlpha*=cl(g.k*4);
      const x=g.tx,y=-100;
      c.save();c.globalAlpha*=.3;E(x,y,115,10,"#000000");c.restore();
      R(x-110,y-160,140,125,C.accent);R(x-110,y-65,140,30,mix(C.accent,"#000000",.25));
      R(x+35,y-125,75,90,mix(C.accent,"#000000",.15));
      R(x+55,y-112,42,36,C.paper);R(x-110,y-45,220,14,C.ink);
      [-62,66].forEach(dx=>{
        E(x+dx,y-30,30,30,C.ink);E(x+dx,y-30,12,12,C.paper);
        const a=(x+350)/30;
        c.strokeStyle=C.paper;c.lineWidth=6;c.beginPath();c.moveTo(x+dx,y-30);c.lineTo(x+dx+22*Math.cos(a),y-30+22*Math.sin(a));c.stroke();
      });
      c.restore();
    }
    R(-320,310,640,110,mix(C.paper,"#000000",.3));R(-320,310,640,100,C.paper);
    c.restore();
    label(c,p,String(p.label),0,360,600,100,g.u);
  }
  function box(p){const g=geo(p);return [p.x-460*g.u,p.y+g.y0*g.u,p.x+460*g.u,p.y+420*g.u];}
  function report(p){
    const g=geo(p),P=(x,y)=>[p.x+x*g.u,p.y+y*g.u];
    return {state:["gap","pillar","pillars","deck","truck"][Math.round(Math.max(0,Math.min(4,p.s)))],anchors:{gap:P(0,90),pillar:P(0,170-230*g.a),deckEnd:P(g.end,-100),truck:P(g.tx,-180),label:P(0,360)}};
  }
  return {draw,box,report};
})();
