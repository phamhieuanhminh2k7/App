// 1 STATES: 0 banks and water; 1 one stone pillar; 2 three pillars; 3 road deck with rails; 4 truck near the middle.
// 2 MOVES: pillars rise from the riverbed, deck slides out from the left, truck rolls in with turning wheels; halfway shows each partly risen, extended or arrived.
// 3 BOX: k=min(w/960,h/1100); width 940k (98%); top is banks -52k, deck rail -112k or truck -230k (by presence), bottom 490k.
// 4 ANCHORS: gap, deck, truck and label points from the same geometry, in frame px.
// 5 INPUTS: only the label varies; it shrinks, wraps to two lines, then is width-limited inside its plate.
// 6 LEAST SIZES: text >=40 px; rail posts 24 apart or more, deck 40, pillar 76, wheels 52.
// 7 DEPTH: banks, pillars, deck and truck each have two tones; shadows on water and deck; grass edge, stone joints, road line, window.
// 8 EDGES: the truck starts inside the left edge and fades in; the deck ends at +430.
KINDS["bridge"] = (function(){
  const cl=(v,a,b)=>Math.max(a,Math.min(b,v));
  const ease=v=>v*v*(3-2*v);
  const mix=(a,b,t)=>{const n=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));const x=n(a),y=n(b);return "rgb("+x.map((v,i)=>Math.round(v+(y[i]-v)*t)).join(",")+")";};
  function geo(p){
    const s=cl(p.s||0,0,4),k=Math.min(p.w/960,p.h/1100);
    const r1=ease(cl(s,0,1)),r2=ease(cl(s-1,0,1)),d=ease(cl(s-2,0,1)),r=ease(cl(s-3,0,1));
    const tx=-360+360*r;
    let top=-52;if(d>0)top=-112;if(r>0)top=-230;
    return {s,t:p.t||0,k,r1,r2,d,r,tx,top};
  }
  function label(c,p,k){
    const col=p.col,min=40/k,ph=110,y=380,text=String(p.label==null?"":p.label);
    c.fillStyle=col.paper;c.strokeStyle=col.ink;c.lineWidth=6;c.beginPath();c.rect(-317,y+3,634,ph-6);c.fill();c.stroke();
    const font=f=>c.font="bold "+f+"px sans-serif";
    let f=Math.max(68,min);font(f);
    while(f>min&&c.measureText(text).width>590){f=Math.max(min,f-2);font(f);}
    let lines=[text];
    if(c.measureText(text).width>590&&min*2.2<=ph-8){
      const w=text.split(" ");let best=null;
      for(let i=1;i<w.length;i++){const l=[w.slice(0,i).join(" "),w.slice(i).join(" ")];const m=Math.max(c.measureText(l[0]).width,c.measureText(l[1]).width);if(!best||m<best.m)best={m,l};}
      if(best)lines=best.l;else{const h=Math.ceil(text.length/2);lines=[text.slice(0,h),text.slice(h)];}
    }
    c.fillStyle=col.ink;c.textAlign="center";c.textBaseline="middle";
    lines.forEach((l,i)=>c.fillText(l,0,y+ph/2+(i-(lines.length-1)/2)*f*1.1,590));
  }
  return {
    draw(c,p,kit){
      const g=geo(p),col=p.col,t=g.t;
      c.save();c.translate(p.x,p.y);c.scale(g.k,g.k);
      const water=mix(col.second,col.paper,.2),stone=mix(col.paper,col.ink,.3),dark=mix(col.paper,col.ink,.55);
      c.fillStyle=water;c.fillRect(-310,150,620,180);
      c.fillStyle="rgba(0,0,0,0.18)";c.fillRect(-310,150,45,180);
      if(g.d>0)c.fillRect(-300,160,600*g.d,22);
      [[0,g.r1],[-170,g.r2],[170,g.r2]].forEach(q=>{
        const x=q[0],h=340*q[1];if(h<=0)return;
        const y=300-h;
        if(y<150){c.fillStyle="rgba(0,0,0,0.22)";c.beginPath();c.ellipse(x+12,158,60,14,0,0,Math.PI*2);c.fill();}
        c.fillStyle=stone;c.fillRect(x-38,y,76,h);
        c.fillStyle=dark;c.fillRect(x+12,y,26,h);
        c.strokeStyle=col.ink;c.lineWidth=4;
        for(let j=y+44;j<300;j+=44){c.beginPath();c.moveTo(x-38,j);c.lineTo(x+38,j);c.stroke();}
        c.strokeRect(x-38,y,76,h);
      });
      c.save();c.globalAlpha*=.45;c.fillStyle=water;c.fillRect(-300,150,600,180);c.restore();
      c.strokeStyle=col.paper;c.lineWidth=8;c.lineCap="round";
      for(let i=0;i<8;i++){const x=-250+(i%4)*150+(i>3?55:0)+Math.sin(t*2+i)*12,y=i>3?265:200;c.beginPath();c.moveTo(x,y);c.quadraticCurveTo(x+20,y-10,x+40,y);c.stroke();}
      [-1,1].forEach(z=>{
        c.fillStyle=mix(col.third,col.ink,.25);c.beginPath();c.moveTo(z*470,-40);c.lineTo(z*300,-40);c.lineTo(z*265,330);c.lineTo(z*470,330);c.closePath();c.fill();
        c.fillStyle=mix(col.third,col.ink,.45);c.beginPath();c.moveTo(z*335,-40);c.lineTo(z*300,-40);c.lineTo(z*265,330);c.lineTo(z*300,330);c.closePath();c.fill();
        c.fillStyle=col.third;c.fillRect(z<0?-470:300,-52,170,30);
      });
      if(g.d>0){
        const len=860*g.d,x=-430;
        c.fillStyle=mix(col.ink,col.paper,.2);c.fillRect(x,-80,len,40);
        c.fillStyle=col.ink;c.fillRect(x,-56,len,16);
        c.fillStyle=col.paper;for(let i=x+20;i+30<x+len;i+=70)c.fillRect(i,-72,30,8);
        c.fillStyle=col.ink;c.fillRect(x,-112,len,10);
        for(let i=0;i<=len-10;i+=70)c.fillRect(x+i,-112,10,34);
      }
      if(g.r>0){
        c.save();c.globalAlpha*=Math.min(1,g.r*5);c.translate(g.tx,0);
        c.fillStyle="rgba(0,0,0,0.3)";c.beginPath();c.ellipse(0,-80,108,9,0,0,Math.PI*2);c.fill();
        c.fillStyle=col.accent;c.fillRect(-105,-230,135,122);c.fillRect(36,-200,69,92);
        c.fillStyle=mix(col.accent,col.ink,.3);c.fillRect(-105,-138,210,30);
        c.fillStyle=col.paper;c.fillRect(56,-188,38,36);
        [-62,62].forEach(x=>{
          c.fillStyle=col.ink;c.beginPath();c.arc(x,-106,26,0,Math.PI*2);c.fill();
          c.strokeStyle=col.paper;c.lineWidth=6;const a=g.tx/26;
          c.beginPath();c.moveTo(x-Math.cos(a)*14,-106-Math.sin(a)*14);c.lineTo(x+Math.cos(a)*14,-106+Math.sin(a)*14);c.stroke();
        });
        c.restore();
      }
      label(c,p,g.k);
      c.restore();
    },
    box(p){const g=geo(p),k=g.k;return [p.x-470*k,p.y+g.top*k,p.x+470*k,p.y+490*k];},
    report(p){const g=geo(p),k=g.k,q=(x,y)=>[p.x+x*k,p.y+y*k];
      return {state:["gap","pillar","pillars","deck","truck"][Math.round(g.s)],anchors:{gap:q(0,150),deck:q(0,-60),truck:q(g.tx,-170),label:q(0,435)}};}
  };
})();
