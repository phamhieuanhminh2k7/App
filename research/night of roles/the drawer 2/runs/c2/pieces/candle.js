// 1 STATES: s0 tall unlit candle on a dish; s1 flame and glow; s2 half height with drips; s3 short stub, wide wax pool, small flame; s4 no flame, curl of smoke.
// 2 MOVES: height, flame size, glow, drip length, pool width and smoke height all interpolate; halfway the flame or smoke is half size and the candle is at a middle height.
// 3 BOX: width 680/960 = 71% in every state; height about 70%, 72%, 58%, 36%, 51% of the slot. box = dish shadow sides, highest of wick, glow and smoke, and plaque bottom.
// 4 ANCHORS: wick tip, candle top, dish centre, label centre, taken from the same geometry as draw.
// 5 INPUTS: only the label varies; it shrinks, then wraps, then is cut with an ellipsis inside a fixed plaque; numbers behave like any text.
// 6 LEAST SIZES: text 40 px; wick 24 units, drips 34, smoke 26 (at a 960 x 1100 slot).
// 7 DEPTH: candle lit/shaded sides, rim ellipse; dish two tones, rim line, contact shadow; plaque has a lower edge.
// 8 EDGES: glow radius 170 and smoke sway 70 are far inside the slot; the pool stays narrower than the dish.
KINDS["candle"] = (function(){
  const cl=v=>Math.max(0,Math.min(1,v));
  const at=(a,s)=>{s=Math.max(0,Math.min(a.length-1,s));const i=Math.min(a.length-2,Math.floor(s));return a[i]+(a[i+1]-a[i])*(s-i);};
  const mix=(a,b,t)=>{const h=x=>[1,3,5].map(i=>parseInt(x.slice(i,i+2),16));const A=h(a),B=h(b);return "#"+A.map((v,i)=>Math.round(v+(B[i]-v)*t).toString(16).padStart(2,"0")).join("");};
  function geo(p){
    const s=p.s,u=Math.min(p.w/960,p.h/1100),H=at([520,520,260,90,90],s);
    const top=330-H,wick=top-30,lit=cl(s)*(1-cl(s-3)),f=at([0,1,.85,.55,0],s),sm=cl(s-3);
    const R=170*lit,fy=wick-70*f;
    let y0=wick-12;
    if(lit>0)y0=Math.min(y0,fy-R);
    if(sm>0)y0=Math.min(y0,wick-240*sm-13);
    return {u,s,top,wick,lit,f,sm,R,fy,y0,pool:at([0,95,130,270,270],s),drip:cl(s-1)};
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
    const E=(x,y,rx,ry,col)=>{c.fillStyle=col;c.beginPath();c.ellipse(x,y,rx,ry,0,0,Math.PI*2);c.fill();};
    c.save();c.translate(p.x,p.y);c.scale(g.u,g.u);
    c.save();c.globalAlpha*=.25;E(0,390,340,28,"#000000");c.restore();
    E(0,355,330,55,mix(C.second,"#000000",.3));
    E(0,335,330,55,C.second);
    c.strokeStyle=mix(C.second,"#ffffff",.45);c.lineWidth=8;c.beginPath();c.ellipse(0,335,305,45,0,0,Math.PI*2);c.stroke();
    if(g.R>0){
      const gr=c.createRadialGradient(0,g.fy,0,0,g.fy,g.R);
      gr.addColorStop(0,C.accent+"aa");gr.addColorStop(1,C.accent+"00");
      E(0,g.fy,g.R,g.R,gr);
    }
    const wax=C.paper,dark=mix(C.paper,"#000000",.22);
    if(g.pool>0)E(0,332,g.pool,Math.min(40,g.pool*.22),dark);
    c.save();c.globalAlpha*=.25;E(16,330,105,24,"#000000");c.restore();
    E(0,330,85,22,dark);
    c.fillStyle=wax;c.fillRect(-85,g.top,170,330-g.top);
    c.fillStyle=dark;c.fillRect(30,g.top,55,330-g.top);
    E(0,g.top,85,22,mix(C.paper,"#ffffff",.4));
    if(g.drip>0){
      c.strokeStyle=mix(C.paper,"#ffffff",.25);c.lineCap="round";c.lineWidth=34*g.drip;
      [[-66,.7],[-18,.4],[58,.9]].forEach(d=>{c.beginPath();c.moveTo(d[0],g.top+10);c.lineTo(d[0],g.top+10+(300-g.top)*d[1]*g.drip);c.stroke();});
    }
    c.strokeStyle=C.ink;c.lineCap="round";c.lineWidth=24;
    c.beginPath();c.moveTo(0,g.top);c.lineTo(0,g.wick);c.stroke();
    if(g.f>0){
      const k=1+.04*Math.sin(t*11),lean=8*Math.sin(t*7)*g.f;
      const flame=(sc,col)=>{const h=150*g.f*k*sc,w=60*g.f*sc,b=g.wick+8*g.f;c.fillStyle=col;c.beginPath();c.moveTo(lean,b-h);c.bezierCurveTo(w*.4,b-h*.6,w,b-h*.4,w*.7,b-h*.15);c.quadraticCurveTo(0,b+h*.08,-w*.7,b-h*.15);c.bezierCurveTo(-w,b-h*.4,-w*.4,b-h*.6,lean,b-h);c.fill();};
      flame(1,C.accent);flame(.55,mix(C.accent,"#ffffff",.65));
    }
    if(g.sm>0){
      c.globalAlpha*=cl(g.sm*2);c.strokeStyle=mix(C.ink,C.ground,.4);c.lineWidth=26;c.beginPath();
      for(let i=0;i<=30;i++){const q=i/30,x=Math.sin(q*8-t*2)*60*q*g.sm,y=g.wick-240*g.sm*q;i?c.lineTo(x,y):c.moveTo(x,y);}
      c.stroke();c.globalAlpha=1;
    }
    c.restore();
    c.save();c.translate(p.x,p.y);c.scale(g.u,g.u);
    c.fillStyle=mix(C.paper,"#000000",.3);c.fillRect(-320,430,640,110);
    c.fillStyle=C.paper;c.fillRect(-320,430,640,100);
    c.restore();
    label(c,p,String(p.label),0,480,600,100,g.u);
  }
  function box(p){const g=geo(p);return [p.x-340*g.u,p.y+g.y0*g.u,p.x+340*g.u,p.y+540*g.u];}
  function report(p){
    const g=geo(p),P=(x,y)=>[p.x+x*g.u,p.y+y*g.u];
    return {state:["new","lit","half","stub","out"][Math.round(Math.max(0,Math.min(4,p.s)))],anchors:{wick:P(0,g.wick),top:P(0,g.top),dish:P(0,335),label:P(0,480)}};
  }
  return {draw,box,report};
})();
