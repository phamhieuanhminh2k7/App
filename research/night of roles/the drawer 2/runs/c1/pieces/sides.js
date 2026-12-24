// 1 STATES: plain = pale regions with names; first = side 0 in accent; both = side 1 in second colour; counted = two count cards above the map.
// 2 MOVES: colour circles spread from each place (half: partly coloured); count cards grow up from the map while numbers count (half: half size, half count).
// 3 BOX: width 100% always; height = map (about 72%) up to s=2, rising to 100% at s=3; box = [x0, mapTop - (head+gap)*k, x1, y1].
// 4 ANCHORS: each place name -> its region's place point in frame px, same mapping as draw.
// 5 INPUTS: more places make more cells; long names wrap and shrink to 40 px; big counts shrink to fit the card.
// 6 LEAST SIZES: settled text 40 px or more; place dots 28 px.
// 7 DEPTH: land, tags and cards have two tones and a contact shadow; details are borders, dot highlights and the card's inner panel.
// 8 EDGES: land is fitted exactly into its rectangle; tags are clamped inside it; cards end at the slot top.
KINDS["sides"] = (function(){
  const cl=v=>Math.max(0,Math.min(1,v)), ez=v=>{v=cl(v);return v*v*(3-2*v);};
  const mix=(a,b,t)=>{const f=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));const A=f(a),B=f(b);return "rgb("+A.map((v,i)=>Math.round(v+(B[i]-v)*t)).join(",")+")";};
  const rr=(c,x,y,w,h,r)=>{c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath();};
  const hit=(a,b)=>a[0]<b[2]&&a[2]>b[0]&&a[1]<b[3]&&a[3]>b[1];
  function geo(p){
    const x0=p.x-p.w/2,y0=p.y-p.h/2,head=Math.min(280,p.h*0.28),gap=22,top=y0+head+gap,mh=y0+p.h-14-top;
    const P=p.places.map(q=>({n:String(q[0]),side:q[3]?1:0,x:x0+p.w*(0.15+0.7*cl(q[1])),y:top+mh*(0.13+0.74*cl(q[2]))}));
    return {x0,y0,head,gap,top,mh,P};
  }
  function wrap(c,s,max,n){
    const out=[];let cur="";
    for(let word of s.split(/\s+/)){
      const t=cur?cur+" "+word:word;
      if(c.measureText(t).width<=max){cur=t;continue;}
      if(cur)out.push(cur);cur="";
      for(const ch of word){if(cur&&c.measureText(cur+ch).width>max){out.push(cur);cur="";}cur+=ch;}
    }
    if(cur)out.push(cur);
    if(out.length>n){out.length=n;let l=out[n-1];while(l&&c.measureText(l+"…").width>max)l=l.slice(0,-1);out[n-1]=l+"…";}
    return out;
  }
  function land(p,g){
    const raw=[];
    for(let i=0;i<96;i++){const a=i/96*Math.PI*2,ca=Math.cos(a),sa=Math.sin(a),k=1+0.025*Math.sin(a*7+1)+0.018*Math.sin(a*13);raw.push([Math.sign(ca)*Math.pow(Math.abs(ca),0.4)*k,Math.sign(sa)*Math.pow(Math.abs(sa),0.4)*k]);}
    const xs=raw.map(q=>q[0]),ys=raw.map(q=>q[1]),a=Math.min(...xs),b=Math.max(...xs),d=Math.min(...ys),e=Math.max(...ys);
    return raw.map(q=>[g.x0+(q[0]-a)/(b-a)*p.w,g.top+(q[1]-d)/(e-d)*g.mh]);
  }
  function cell(poly,s,P){
    let out=poly;
    for(const o of P){
      const nx=o.x-s.x,ny=o.y-s.y;if(!nx&&!ny)continue;
      const m=nx*(o.x+s.x)/2+ny*(o.y+s.y)/2,f=q=>nx*q[0]+ny*q[1]-m,next=[];
      for(let i=0;i<out.length;i++){
        const a=out[i],b=out[(i+1)%out.length],fa=f(a),fb=f(b);
        if(fa<=0)next.push(a);
        if((fa<0&&fb>0)||(fa>0&&fb<0)){const t=fa/(fa-fb);next.push([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]);}
      }
      out=next;
    }
    return out;
  }
  const trace=(c,q,dy)=>{c.beginPath();q.forEach((v,i)=>i?c.lineTo(v[0],v[1]+dy):c.moveTo(v[0],v[1]+dy));c.closePath();};
  function layout(c,p,g){
    const B=[g.x0+20,g.top+20,g.x0+p.w-20,g.top+g.mh-20];let res;
    for(const size of [50,45,40]){
      c.font="bold "+size+"px sans-serif";
      const obs=g.P.map(q=>[q.x-16,q.y-16,q.x+16,q.y+16]),tags=[];let ok=true;
      for(const q of g.P){
        const lines=wrap(c,q.n,p.w*0.3,3);
        const bw=Math.max(0,...lines.map(l=>c.measureText(l).width))+26,bh=lines.length*size*1.15+12;
        const cx=x=>Math.max(B[0]+bw/2,Math.min(B[2]-bw/2,x)),cy=y=>Math.max(B[1]+bh/2,Math.min(B[3]-bh/2,y));
        const fit=(x,y)=>{x=cx(x);y=cy(y);const r=[x-bw/2,y-bh/2,x+bw/2,y+bh/2];return obs.some(o=>hit(r,o))?null:{x,y,r};};
        let got=null;
        for(const d of [20,48]){
          const hw=bw/2+d,hh=bh/2+d;
          for(const [a,b] of [[0,hh],[0,-hh],[hw,0],[-hw,0]]){got=fit(q.x+a,q.y+b);if(got)break;}
          if(got)break;
        }
        if(!got){let best=1e12;for(let x=B[0]+bw/2;x<=B[2]-bw/2;x+=16)for(let y=B[1]+bh/2;y<=B[3]-bh/2;y+=16){const d=(x-q.x)**2+(y-q.y)**2;if(d<best){const h=fit(x,y);if(h){got=h;best=d;}}}}
        if(!got){ok=false;got={x:cx(q.x),y:cy(q.y+bh),r:[0,0,0,0]};}
        obs.push(got.r);tags.push({q,lines,bw,bh,size,x:got.x,y:got.y});
      }
      res=tags;if(ok)break;
    }
    return res;
  }
  function draw(c,p){
    const col=p.col,g=geo(p),poly=land(p,g),sideCol=[col.accent,col.second];
    c.save();c.lineJoin="round";c.lineCap="round";c.textAlign="center";c.textBaseline="middle";
    trace(c,poly.map(v=>[v[0],v[1]]),14);c.fillStyle=mix(col.paper,col.ink,0.45);c.fill();
    trace(c,poly,0);c.fillStyle=mix(col.paper,col.ink,0.1);c.fill();
    const cells=g.P.map(q=>cell(poly,q,g.P));
    g.P.forEach((q,i)=>{
      const k=ez(p.s-q.side),v=cells[i];
      if(k<=0||!v.length)return;
      const R=Math.max(...v.map(w=>Math.hypot(w[0]-q.x,w[1]-q.y)));
      c.save();trace(c,v,0);c.clip();c.fillStyle=sideCol[q.side];c.beginPath();c.arc(q.x,q.y,R*k+1,0,7);c.fill();c.restore();
    });
    c.save();trace(c,poly,0);c.clip();
    c.strokeStyle=col.paper;c.lineWidth=7;
    for(const v of cells)if(v.length){trace(c,v,0);c.stroke();}
    c.restore();
    for(const q of g.P){c.fillStyle=col.ink;c.beginPath();c.arc(q.x,q.y,14,0,7);c.fill();c.fillStyle=col.paper;c.beginPath();c.arc(q.x-4,q.y-4,5,0,7);c.fill();}
    for(const t of layout(c,p,g)){
      const ex=Math.max(t.x-t.bw/2,Math.min(t.x+t.bw/2,t.q.x)),ey=Math.max(t.y-t.bh/2,Math.min(t.y+t.bh/2,t.q.y));
      if(Math.hypot(ex-t.q.x,ey-t.q.y)>34){c.strokeStyle=col.ink;c.lineWidth=4;c.beginPath();c.moveTo(t.q.x,t.q.y);c.lineTo(ex,ey);c.stroke();}
      rr(c,t.x-t.bw/2,t.y-t.bh/2+5,t.bw,t.bh,14);c.fillStyle=mix(col.paper,col.ink,0.55);c.fill();
      rr(c,t.x-t.bw/2,t.y-t.bh/2,t.bw,t.bh,14);c.fillStyle=col.paper;c.fill();
      c.fillStyle=col.ink;c.font="bold "+t.size+"px sans-serif";
      t.lines.forEach((l,i)=>c.fillText(l,t.x,t.y+(i-(t.lines.length-1)/2)*t.size*1.15));
    }
    const k=ez(p.s-2);
    if(k>0.001){
      const cw=(p.w-24)/2,H=g.head;
      for(let i=0;i<2;i++){
        const n=g.P.filter(q=>q.side===i).length,shown=String(Math.round(n*cl((p.s-2)/0.95)));
        c.save();c.translate(g.x0+cw/2+i*(cw+24),g.top-g.gap*k);c.scale(k,k);
        rr(c,-cw/2,-H+10,cw,H-10,28);c.fillStyle=mix(sideCol[i],col.ink,0.45);c.fill();
        rr(c,-cw/2,-H,cw,H-10,28);c.fillStyle=sideCol[i];c.fill();
        rr(c,-cw/2+14,-H+14,cw-28,H-38,18);c.fillStyle=col.paper;c.fill();
        c.fillStyle=col.ink;c.font="bold 40px sans-serif";
        wrap(c,String(p.sideNames[i]),cw-52,2).forEach((l,j)=>c.fillText(l,0,-H+46+j*44));
        let size=Math.min(128,H*0.46);c.font="bold "+size+"px sans-serif";
        const tw=c.measureText(shown).width;if(tw>cw-52){size*=(cw-52)/tw;c.font="bold "+size+"px sans-serif";}
        c.fillText(shown,0,-24-(H-130)/2);
        c.restore();
      }
    }
    c.restore();
  }
  return {draw,
    box:p=>{const g=geo(p),k=ez(p.s-2);return [g.x0,k>0.001?Math.min(g.top,g.top-(g.gap+g.head)*k):g.top,g.x0+p.w,p.y+p.h/2];},
    report:p=>{const anchors={};for(const q of geo(p).P)anchors[q.n]=[q.x,q.y];return {state:["plain","first","both","counted"][Math.round(Math.max(0,Math.min(3,p.s)))],anchors};}
  };
})();
