// 1 STATES: s0 whole land with named dots; s1 a pin on the focus; s2 the view zoomed, focus in the middle and large; s3 dashed line to the other place with the distance.
// 2 MOVES: 0-1 pin falls (half: in the air); 1-2 camera pans and zooms, dot and pin grow (half: partly zoomed); 2-3 line grows, distance fades in, view eases out only if needed to show both.
// 3 BOX: 96% of slot width and height in every state; box = [x-.48w, y-.48h, x+.48w, y+.48h], the map card plus its 12px shadow.
// 4 ANCHORS: each name -> its point after the current pan and zoom.
// 5 INPUTS: more places use 40px names with free-spot search, crowded names fade; long names and distance end in an ellipsis; a tiny distance is just a short text.
// 6 LEAST SIZES: text 40px; dots 36px across, dashed line 24px thick, pin 68px wide.
// 7 DEPTH: land has a side tone and shadow plus a shore line; dots and pin have a contact shadow, two tones and a highlight.
// 8 EDGES: the zoomed land is clipped to the card; a name near the edge fades out before it could be cut.
KINDS["zoom"] = (function(){
  const cl=v=>Math.max(0,Math.min(1,v)), ez=v=>{v=cl(v);return v*v*(3-2*v);}, lp=(a,b,t)=>a+(b-a)*t;
  function mix(a,b,t){const h=s=>[1,3,5].map(i=>parseInt(s.slice(i,i+2),16));const A=h(a),B=h(b);return "rgb("+A.map((v,i)=>Math.round(v+(B[i]-v)*t)).join(",")+")";}
  function geo(p){
    const x0=p.x-p.w*0.48,y0=p.y-p.h*0.48,W=p.w*0.96,H=p.h*0.96-12,cx=x0+W/2,cy=y0+H/2;
    const pts=(p.places||[]).map(a=>({n:String(a[0]),x:x0+W*(0.15+0.7*cl(a[1])),y:y0+H*(0.15+0.7*cl(a[2]))}));
    const F=pts.find(q=>q.n===String(p.focus))||pts[0]||{n:"",x:cx,y:cy};
    const O=pts.find(q=>q.n===String(p.other))||pts.find(q=>q!==F)||F;
    const fit=Math.min((W/2-110)/Math.max(1,Math.abs(O.x-F.x)),(H/2-150)/Math.max(1,Math.abs(O.y-F.y)));
    const Z2=Math.max(1.6,Math.min(3,fit)),Z3=Math.min(Z2,fit);
    return {x0,y0,W,H,cx,cy,pts,F,O,Z2,Z3};
  }
  function view(G,s){
    const e=ez(s-1),Z=lp(lp(1,G.Z2,e),G.Z3,ez(s-2)),mx=lp(G.cx,G.F.x,e),my=lp(G.cy,G.F.y,e);
    return {e,Z,f:(x,y)=>[G.cx+(x-mx)*Z,G.cy+(y-my)*Z]};
  }
  function rr(c,x,y,w,h,r){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath();}
  const over=(a,b)=>Math.max(0,Math.min(a[2],b[2])-Math.max(a[0],b[0]))*Math.max(0,Math.min(a[3],b[3])-Math.max(a[1],b[1]));
  function place(x,y,r,tw,th,obs,B,first){
    const D=first.concat([[0,1],[1,0],[-1,0],[0,-1],[1,1],[-1,1],[1,-1],[-1,-1]]);
    let best=[0,r+8+th/2],bs=1e18;
    for(const g of [8,34,70,120,180]) for(const d of D){
      const px=x+d[0]*(r+g+tw/2)*(d[1]?0.7:1),py=y+d[1]*(r+g+th/2);
      const b=[px-tw/2-6,py-th/2-6,px+tw/2+6,py+th/2+6];
      let s=0;obs.forEach(o=>s+=over(b,o));
      s+=(tw+12)*(th+12)-over(b,B);
      if(s<1)return [px-x,py-y];
      if(s<bs){bs=s;best=[px-x,py-y];}}
    return best;
  }
  function fit(c,s,max){if(c.measureText(s).width<=max)return s;let a=Array.from(s);while(a.length>1&&c.measureText(a.join("")+"…").width>max)a.pop();return a.join("")+"…";}
  const rect=(x,y,w,h)=>[x-w/2,y-h/2,x+w/2,y+h/2];
  return {
    draw(c,p,kit){
      const G=geo(p),col=p.col,s=p.s,P=G.pts,F=G.F,O=G.O,V=view(G,s);
      c.save();
      rr(c,G.x0,G.y0+12,G.W,G.H,40);c.fillStyle=mix(col.second,col.ink,0.4);c.fill();
      rr(c,G.x0,G.y0,G.W,G.H,40);c.fillStyle=mix(col.second,col.paper,0.55);c.fill();c.clip();
      const land=(k,dy)=>{c.beginPath();for(let i=0;i<120;i++){const a=i/120*Math.PI*2,u=Math.cos(a),v=Math.sin(a),w=k*(1+0.018*Math.sin(a*7)+0.012*Math.sin(a*13+2));
        const q=V.f(G.cx+Math.sign(u)*Math.pow(Math.abs(u),0.3)*G.W*0.46*w,G.cy+Math.sign(v)*Math.pow(Math.abs(v),0.3)*G.H*0.46*w);
        i?c.lineTo(q[0],q[1]+dy):c.moveTo(q[0],q[1]+dy);}c.closePath();};
      land(1,18);c.fillStyle=mix(col.second,col.ink,0.25);c.fill();
      land(1,9);c.fillStyle=mix(col.third,col.ink,0.3);c.fill();
      land(1,0);c.fillStyle=mix(col.third,col.paper,0.55);c.fill();
      land(0.96,0);c.strokeStyle=mix(col.third,col.paper,0.3);c.lineWidth=8;c.stroke();
      const size=P.length>7?40:48,th=size+16;
      c.font="bold "+size+"px sans-serif";c.textAlign="center";c.textBaseline="middle";
      const order=[F].concat(O!==F?[O]:[],P.filter(q=>q!==F&&q!==O));
      const txt=order.map(q=>fit(c,q.n,G.W*0.38)),tws=txt.map(t=>c.measureText(t).width+24);
      const dist=fit(c,String(p.distance==null?"":p.distance),G.W*0.38),dw=c.measureText(dist).width+32,dh=th+6;
      const B=[G.x0+12,G.y0+12,G.x0+G.W-12,G.y0+G.H-12];
      const radius=(q,e)=>q===F?lp(18,44,e):lp(18,26,e);
      let mid=[0,0];
      function layout(state){
        const v=view(G,state),obs=[];
        P.forEach(q=>{const a=v.f(q.x,q.y),r=radius(q,v.e);obs.push(rect(a[0],a[1],2*r,2*r));});
        const f=v.f(F.x,F.y),ps=lp(1,1.4,v.e);
        obs.push([f[0]-36*ps,f[1]-112*ps,f[0]+36*ps,f[1]]);
        if(state===3){
          const o=v.f(O.x,O.y),mx=(f[0]+o[0])/2,my=(f[1]+o[1])/2;
          const len=Math.hypot(o[0]-f[0],o[1]-f[1])||1,nx=-(o[1]-f[1])/len,ny=(o[0]-f[0])/len;
          let m=null;
          for(const d of [0,70,-70,130,-130,200,-200,280,-280]){
            const x=Math.max(B[0]+dw/2,Math.min(B[2]-dw/2,mx+nx*d)),y=Math.max(B[1]+dh/2,Math.min(B[3]-dh/2,my+ny*d));
            const b=rect(x,y,dw+12,dh+12);if(!obs.some(z=>over(b,z))){m=[x,y];break;}}
          m=m||[mx,my];mid=[m[0]-mx,m[1]-my];obs.push(rect(m[0],m[1],dw,dh));}
        return order.map((q,i)=>{const a=v.f(q.x,q.y),o=place(a[0],a[1],radius(q,v.e),tws[i],th,obs,B,q===F?[[0,1]]:[]);
          obs.push(rect(a[0]+o[0],a[1]+o[1],tws[i],th));return o;});
      }
      const A=layout(0),Bz=layout(3);
      const f=V.f(F.x,F.y),o=V.f(O.x,O.y),d=cl(s-2);
      if(d>0&&O!==F){c.beginPath();c.moveTo(f[0],f[1]);c.lineTo(lp(f[0],o[0],d),lp(f[1],o[1],d));
        c.setLineDash([34,22]);c.lineWidth=24;c.strokeStyle=col.ink;c.stroke();c.setLineDash([]);}
      P.forEach(q=>{const a=V.f(q.x,q.y),r=radius(q,V.e);
        c.fillStyle="rgba(0,0,0,0.22)";c.beginPath();c.ellipse(a[0]+3,a[1]+r*0.45,r*1.1,r*0.75,0,0,7);c.fill();
        c.fillStyle=col.ink;c.beginPath();c.arc(a[0],a[1],r,0,7);c.fill();
        c.fillStyle=col.paper;c.beginPath();c.arc(a[0]-r*0.3,a[1]-r*0.3,r*0.3,0,7);c.fill();});
      const k=cl(s);
      if(k>0){
        const ps=lp(1,1.4,V.e),drop=(1-k*k)*260;
        c.fillStyle="rgba(0,0,0,"+0.3*k+")";c.beginPath();c.ellipse(f[0],f[1]+4,30*ps*k,11*ps*k,0,0,7);c.fill();
        c.save();c.globalAlpha=cl(k*4);c.translate(f[0],f[1]-drop);c.scale(ps,ps);
        c.beginPath();c.moveTo(0,0);c.bezierCurveTo(-8,-30,-34,-48,-34,-76);c.arc(0,-76,34,Math.PI,0);c.bezierCurveTo(34,-48,8,-30,0,0);
        c.fillStyle=col.accent;c.fill();c.lineWidth=5;c.strokeStyle=mix(col.accent,col.ink,0.5);c.stroke();
        c.fillStyle=col.paper;c.beginPath();c.arc(0,-76,13,0,7);c.fill();c.restore();}
      const drawn=[];
      const label=(t,x,y,w,h,a)=>{if(a<=0)return;c.globalAlpha=a;rr(c,x-w/2,y-h/2,w,h,16);c.fillStyle=col.paper;c.fill();c.fillStyle=col.ink;c.fillText(t,x,y+2);c.globalAlpha=1;};
      const dm=ez((d-0.4)/0.6);
      const dx=(f[0]+o[0])/2+mid[0],dy=(f[1]+o[1])/2+mid[1];
      if(dm>0&&O!==F)drawn.push(rect(dx,dy,dw,dh));
      order.forEach((q,i)=>{
        const a=V.f(q.x,q.y),x=a[0]+lp(A[i][0],Bz[i][0],V.e),y=a[1]+lp(A[i][1],Bz[i][1],V.e),b=rect(x,y,tws[i],th);
        let al=cl(Math.min(b[0]-G.x0,b[1]-G.y0,G.x0+G.W-b[2],G.y0+G.H-b[3])/12);
        drawn.forEach(z=>{const gap=Math.max(z[0]-b[2],b[0]-z[2],z[1]-b[3],b[1]-z[3]);al*=cl(gap/6);});
        if(al>0)drawn.push(b);
        label(txt[i],x,y,tws[i],th,al);});
      if(O!==F&&dist)label(dist,dx,dy,dw,dh,dm);
      c.restore();
    },
    box(p){return [p.x-p.w*0.48,p.y-p.h*0.48,p.x+p.w*0.48,p.y+p.h*0.48];},
    report(p){const G=geo(p),V=view(G,p.s),a={};G.pts.forEach(q=>a[q.n]=V.f(q.x,q.y));return {state:["whole","pin","near","distance"][Math.round(cl(p.s/3)*3)],anchors:a};}
  };
})();
