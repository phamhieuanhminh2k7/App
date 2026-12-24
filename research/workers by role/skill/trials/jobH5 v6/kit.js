// way (b): the large ready parts. The worker gives centres, what each line shows and which pipes flow; code does the rest.
const SIZE={rain:[420,160],hills:[420,220],reservoir:[340,220],works:[320,220],tower:[220,380],house1:[190,190],house2:[190,190],house3:[190,190],factory:[320,240],sewage:[320,200],river:[520,140]};
const T=[[0,4.5],[4.5,9],[9,13.5],[13.5,18.5],[18.5,23],[23,27.5],[27.5,32],[32,37],[37,42],[42,47],[47,52],[52,56],[56,60]];
module.exports=function(D){
 const P={};for(const n in SIZE){const c=D.things[n]||[0,0],[w,h]=SIZE[n];P[n]=[c[0]-w/2,c[1]-h/2,c[0]+w/2,c[1]+h/2];}
 const art={
  rain:(x,y,w,h,t)=>[...[0,1,2].map(i=>({type:"circle",x:x+w*(0.25+0.25*i),y:y+55,r:i===1?55:45,fill:"grey"})),...Array.from({length:9},(_,i)=>{const yy=y+95+((t*90+i*23)%50);return {type:"line",pts:[[x+40+i*42,yy],[x+32+i*42,yy+14]],width:7,stroke:"blue"}})],
  hills:(x,y,w,h)=>[{type:"poly",pts:[[x,y+h],[x+w*0.28,y+h*0.1],[x+w*0.55,y+h]],fill:"darkgreen"},{type:"poly",pts:[[x+w*0.3,y+h],[x+w*0.68,y],[x+w,y+h]],fill:"green"},{type:"rect",x,y:y+h-24,w,h:24,fill:"darkgreen"}],
  reservoir:(x,y,w,h)=>[{type:"poly",pts:[[x,y+40],[x+40,y+h],[x+w-60,y+h],[x+w-60,y+40]],fill:"beige",stroke:"brown"},{type:"poly",pts:[[x+16,y+90],[x+42,y+h-10],[x+w-70,y+h-10],[x+w-70,y+90]],fill:"blue"},{type:"rect",x:x+w-60,y:y+20,w:60,h:h-20,fill:"grey",stroke:"darkgrey"}],
  works:(x,y,w,h)=>[{type:"rect",x,y:y+70,w,h:h-70,fill:"beige",stroke:"brown"},{type:"circle",x:x+80,y:y+140,r:55,fill:"lightblue",stroke:"navy"},{type:"circle",x:x+210,y:y+140,r:55,fill:"lightblue",stroke:"navy"},{type:"rect",x:x+w-60,y:y,w:40,h:75,fill:"darkgrey"},{type:"poly",pts:[[x,y+70],[x+w/3,y+30],[x+w*0.66,y+70]],fill:"brown"}],
  tower:(x,y,w,h)=>[{type:"line",pts:[[x+40,y+h],[x+65,y+170]],width:16,stroke:"darkgrey"},{type:"line",pts:[[x+w-40,y+h],[x+w-65,y+170]],width:16,stroke:"darkgrey"},{type:"line",pts:[[x+50,y+300],[x+w-50,y+240]],width:10,stroke:"darkgrey"},{type:"rect",x:x+10,y:y+50,w:w-20,h:140,fill:"lightblue",stroke:"navy"},{type:"poly",pts:[[x,y+50],[x+w/2,y],[x+w,y+50]],fill:"navy"}],
  house:(x,y,w,h,t,i)=>[{type:"rect",x:x+15,y:y+75,w:w-30,h:h-75,fill:["beige","yellow","white"][i],stroke:"brown"},{type:"poly",pts:[[x,y+80],[x+w/2,y],[x+w,y+80]],fill:["red","brown","orange"][i]},{type:"rect",x:x+w/2-20,y:y+h-70,w:40,h:70,fill:"brown"},{type:"rect",x:x+35,y:y+100,w:35,h:35,fill:t>=23?"orange":"lightblue",stroke:"darkgrey"}],
  factory:(x,y,w,h,t)=>[{type:"rect",x,y:y+110,w,h:h-110,fill:"grey",stroke:"darkgrey"},{type:"poly",pts:[[x,y+110],[x+70,y+60],[x+70,y+110],[x+150,y+60],[x+150,y+110]],fill:"darkgrey"},{type:"rect",x:x+w-90,y:y,w:45,h:110,fill:"red"},{type:"circle",x:x+w-68+8*Math.sin(t),y:y+18,r:18,fill:"white"},...[0,1,2].map(i=>({type:"rect",x:x+30+i*90,y:y+150,w:50,h:45,fill:"yellow"}))],
  sewage:(x,y,w,h,t)=>[{type:"rect",x,y:y+40,w,h:h-40,fill:"darkgrey",stroke:"black"},{type:"circle",x:x+85,y:y+120,r:62,fill:"brown",stroke:"grey"},{type:"circle",x:x+235,y:y+120,r:62,fill:"lightblue",stroke:"grey"},{type:"line",pts:[[x+235,y+120],[x+235+60*Math.cos(t),y+120+60*Math.sin(t)]],width:10,stroke:"white"},{type:"rect",x:x+10,y:y,w:80,h:45,fill:"grey"}],
  river:(x,y,w,h,t)=>[{type:"rect",x,y:y+20,w,h:h-20,fill:"blue"},...[0,1,2,3].map(i=>{const xx=x+20+((t*30+i*125)%(w-100));return {type:"line",pts:[[xx,y+75],[xx+30,y+62],[xx+60,y+75]],width:7,stroke:"white"}}),{type:"rect",x,y,w,h:22,fill:"darkgreen"}]};
 const flows=D.lines.map(l=>new Set(l.flows||[]));const li=t=>T.findIndex(([a,b])=>t>=a&&t<b);
 const on=(p,t)=>{const i=li(Math.min(t,59.99));return flows[i]&&flows[i].has(p)};
 const L={res:[0.35],tow:[0.35]};for(let i=1;i<=240;i++){const t=(i-0.5)*0.25;let r=L.res[i-1],w=L.tow[i-1];
   const ri=on("p_stream",t),ro=on("p_intake",t);if(ri&&!ro)r+=0.06*0.25;if(ro&&!ri)r-=0.015*0.25;
   const ti=on("p_lift",t),to=on("p_houses",t)||on("p_factory",t);if(ti&&!to)w+=0.08*0.25;if(to&&!ti)w-=0.035*0.25;
   L.res.push(Math.max(0,Math.min(1,r)));L.tow.push(Math.max(0,Math.min(1,w)));}
 const G={gauge_res:(b=>[b[2]-48,b[1]+40,36,b[3]-b[1]-60])(P.reservoir),gauge_tower:(b=>[(b[0]+b[2])/2-20,b[1]+62,40,116])(P.tower)};
 // pipes, routed round the other places
 const cx=n=>(P[n][0]+P[n][2])/2,cy=n=>(P[n][1]+P[n][3])/2;
 const ports=n=>[[cx(n),P[n][1]-2],[cx(n),P[n][3]+2],[P[n][0]-2,cy(n)],[P[n][2]+2,cy(n)]];
 const done=[];
 function cost(pts,a,b){let c=0,len=0;for(let i=1;i<pts.length;i++){const p=pts[i-1],q=pts[i],d=Math.hypot(q[0]-p[0],q[1]-p[1]);len+=d;for(let k=0;k<=d;k+=10){const x=p[0]+(q[0]-p[0])*k/(d||1),y=p[1]+(q[1]-p[1])*k/(d||1);for(const n in P){if(n==="rain")continue;const m=(n===a||n===b)?-6:12;if(x>P[n][0]-m&&x<P[n][2]+m&&y>P[n][1]-m&&y<P[n][3]+m)c+=(n===a||n===b)?20:100;}
      for(const o of done)for(let j=1;j<o.length;j++){const u=o[j-1],v=o[j];if(Math.abs(q[0]-p[0])<1&&Math.abs(v[0]-u[0])<1&&Math.abs(u[0]-x)<16&&y>Math.min(u[1],v[1])&&y<Math.max(u[1],v[1]))c+=3;if(Math.abs(q[1]-p[1])<1&&Math.abs(v[1]-u[1])<1&&Math.abs(u[1]-y)<16&&x>Math.min(u[0],v[0])&&x<Math.max(u[0],v[0]))c+=3;}}}
   return c*1000+len+pts.length*30;}
 function route(a,b){let best,bc=1e18;const xs=[],ys=[];for(const n in P){xs.push(P[n][0]-40,P[n][2]+40);ys.push(P[n][1]-40,P[n][3]+40);}
   for(const s of ports(a))for(const e of ports(b)){const C=[[s,[s[0],e[1]],e],[s,[e[0],s[1]],e]];for(const x of xs)C.push([s,[x,s[1]],[x,e[1]],e]);for(const y of ys)C.push([s,[s[0],y],[e[0],y],e]);
     for(const c of C){const k=cost(c,a,b);if(k<bc){bc=k;best=c;}}} done.push(best);return best;}
 const near=(f,ns)=>ns.reduce((m,n)=>Math.hypot(cx(n)-cx(f),cy(n)-cy(f))<Math.hypot(cx(m)-cx(f),cy(m)-cy(f))?n:m);
 const hs=["house1","house2","house3"];const Q={};
 Q.p_stream=route("hills","reservoir");Q.p_intake=route("reservoir","works");Q.p_lift=route("works","tower");
 Q.p_houses=route("tower",near("tower",hs));Q.p_factory=route("tower","factory");Q.p_drain=route(near("sewage",hs),"sewage");Q.p_waste=route("factory","sewage");Q.p_out=route("sewage","river");
 const free=(b,skip)=>!Object.entries(P).some(([n,p])=>n!=="rain"&&b[0]<p[2]+10&&p[0]<b[2]+10&&b[1]<p[3]+10&&p[1]<b[3]+10)&&!Object.entries(Q).some(([n,q])=>n!==skip&&q.slice(1).some((v,i)=>{const u=q[i];return Math.max(u[0],v[0])>b[0]-8&&Math.min(u[0],v[0])<b[2]+8&&Math.max(u[1],v[1])>b[1]-8&&Math.min(u[1],v[1])<b[3]+8}))&&!done2.some(o=>b[0]<o[2]+10&&o[0]<b[2]+10&&b[1]<o[3]+10&&o[1]<b[3]+10);
 const done2=[];const end_box=(x,y,dx,dy)=>[Math.min(x,x+dx)-5,Math.min(y,y+dy)-5,Math.max(x,x+dx)+5,Math.max(y,y+dy)+5];
 {const q=Q.p_factory;let best;for(let i=1;i<q.length&&!best;i++)for(const k of [0.5,0.3,0.7]){const x=q[i-1][0]+(q[i][0]-q[i-1][0])*k,y=q[i-1][1]+(q[i][1]-q[i-1][1])*k;for(const [dx,dy] of [[0,90],[90,0],[-90,0],[0,-90]]){const b=end_box(x,y,dx*2,dy*2);const end=[x+dx*2-12,y+dy*2-12,x+dx*2+12,y+dy*2+12];if(free(end,null)){best=[[x,y],[x+dx*2,y+dy*2]];break;}}if(best)break;}
   Q.p_leak=best||[q[1]||q[0],[(q[1]||q[0])[0],(q[1]||q[0])[1]+160]];}
 // labels in free places near their thing
 const LB={lbl_in:["900,000 L/day in",Q.p_intake,"navy"],lbl_houses:["500,000 houses",Q.p_houses,"navy"],lbl_factory:["300,000 factory",Q.p_factory,"navy"],lbl_lost:["100,000 lost",Q.p_leak,"red"]};
 const ys=Object.values(P).flatMap(b=>[b[1],b[3]]),xs2=Object.values(P).flatMap(b=>[b[0],b[2]]);const wide=Math.max(Math.max(...xs2)-Math.min(...xs2)+200,(Math.max(...ys)-Math.min(...ys)+200)*1080/1480); 
 let SZ=Math.max(52,Math.ceil(48*wide/1080)),cams;
 const SPOKE={lbl_in:9.0,lbl_houses:28.5,lbl_factory:34.5,lbl_lost:37.5},LINEOF={lbl_in:3,lbl_houses:7,lbl_factory:8,lbl_lost:9},LINEOF_=LINEOF,POS={};
 for(let pass=0;pass<4;pass++){done2.length=0;
 for(const k in POS)delete POS[k];for(const [id,[s,q]] of Object.entries(LB)){const size=SZ,w=0.55*size*s.length+8,h=size+8;const anchors=[];for(let i=1;i<q.length;i++)for(const k of [0.5,0.2,0.8,0,1])anchors.push([q[i-1][0]+(q[i][0]-q[i-1][0])*k,q[i-1][1]+(q[i][1]-q[i-1][1])*k]);
   let best,bd=1e9;for(const a of anchors)for(let r=0;r<=400;r+=20)for(let g=0;g<16;g++){const x=a[0]+Math.cos(g*Math.PI/8)*(r+w/2*Math.abs(Math.cos(g*Math.PI/8))),y=a[1]+Math.sin(g*Math.PI/8)*(r+h);const b=[x-w/2,y-h/2,x+w/2,y+h/2];const named=((D.lines[LINEOF_[id]-1]||{}).show||[]).flatMap(n=>n==="houses"?hs.map(h=>P[h]):P[n]?[P[n]]:[]).concat([b]);const sc=Math.max(Math.max(...named.map(z=>z[2]))-Math.min(...named.map(z=>z[0])),(Math.max(...named.map(z=>z[3]))-Math.min(...named.map(z=>z[1])))*1080/1480)+r*0.5+(()=>{const g=z=>Math.hypot(Math.max(z[0]-b[2],b[0]-z[2],0),Math.max(z[1]-b[3],b[1]-z[3],0));const own=({lbl_in:["reservoir","works"],lbl_houses:hs,lbl_factory:["factory"],lbl_lost:[]})[id];if(!own.length)return r*3;const m=Math.min(...own.map(n=>g(P[n])));const o=Math.min(...Object.keys(P).filter(n=>n!=="rain"&&!own.includes(n)).map(n=>g(P[n])));return m>o?20000+m*10:m*4;})();if(sc<bd&&free(b,null)){bd=sc;best=[x,y,w,h];}}
   best=best||[q[0][0],q[0][1]-80,w,h];POS[id]=best;done2.push([best[0]-w/2,best[1]-h/2,best[0]+w/2,best[1]+h/2]);}
 const bx=n=>n==="houses"?hs.map(h=>P[h]):n in P?[P[n]]:Q[n]?[[Math.min(...Q[n].map(p=>p[0])),Math.min(...Q[n].map(p=>p[1])),Math.max(...Q[n].map(p=>p[0])),Math.max(...Q[n].map(p=>p[1]))]]:[];
 cams=D.lines.map((l,i)=>{let bs=(l.show||[]).flatMap(bx);for(const id in LINEOF)if(LINEOF[id]===i+1||i===12){const [x,y,w,h]=POS[id];bs.push([x-w/2,y-h/2,x+w/2,y+h/2]);}
   if(i===12||!bs.length)bs=[...Object.values(P),...bs];
   const u=[Math.min(...bs.map(b=>b[0])),Math.min(...bs.map(b=>b[1])),Math.max(...bs.map(b=>b[2])),Math.max(...bs.map(b=>b[3]))];
   const W=Math.max(u[2]-u[0]+80,(u[3]-u[1]+80)*1080/1480,560);const s=1080/W;return {x:(u[0]+u[2])/2,y:(u[1]+u[3])/2+(960-830)/s,w:W};});
  const need=Math.ceil(46.5*cams[12].w/1080);if(need<=SZ)break;SZ=need+2;}
 return function(t){
  const i=Math.max(0,li(Math.min(t,59.99)));const a=cams[Math.max(0,i-1)],b=cams[i];let k=Math.min(1,(t-T[i][0])/0.8);k=k*k*(3-2*k);
  const camera={x:a.x+(b.x-a.x)*k,y:a.y+(b.y-a.y)*k,w:a.w+(b.w-a.w)*k};
  const items=[{id:"bg",type:"rect",x:-3000,y:-3000,w:9000,h:11000,fill:"sky"}];
  for(const [id,q] of Object.entries(Q))items.push({id,type:"line",pts:q,width:22,stroke:"darkgrey"});
  for(const n in P){const b=P[n],kind=n.startsWith("house")?"house":n;art[kind](b[0],b[1],b[2]-b[0],b[3]-b[1],t,+n.slice(5)-1).forEach((it,j)=>items.push({id:n+"_"+j,thing:n,...it}));}
  for(const g in G){const [x,y,w,h]=G[g];items.push({id:g,type:"rect",x,y,w,h,fill:"white",stroke:"black",level:L[g==="gauge_res"?"res":"tow"][Math.round(t*4)]});}
  for(const [id,q] of Object.entries(Q)){if(!on(id,t))continue;const seg=q.slice(1).map((v,j)=>Math.hypot(v[0]-q[j][0],v[1]-q[j][1])),len=seg.reduce((s,v)=>s+v,0);const n=Math.max(2,Math.floor(len/70));
    for(let d=0;d<n;d++){let u=((t*120)+d*len/n)%len,j=0;while(u>seg[j]&&j<seg.length-1){u-=seg[j];j++;}const f=Math.min(1,u/(seg[j]||1));items.push({id:`drop-${id}-${d}`,type:"circle",x:q[j][0]+(q[j+1][0]-q[j][0])*f,y:q[j][1]+(q[j+1][1]-q[j][1])*f,r:13,fill:id==="p_drain"||id==="p_waste"?"brown":"blue",stroke:"white"});}}
  if(on("p_leak",t)){const e=Q.p_leak[Q.p_leak.length-1];items.push({id:"puddle",type:"poly",pts:[[e[0]-80,e[1]+75],[e[0]-30,e[1]+55],[e[0]+45,e[1]+58],[e[0]+85,e[1]+78],[e[0]+20,e[1]+95],[e[0]-45,e[1]+92]],fill:"blue"});for(let k=0;k<7;k++){const u=(t*1.6+k/7)%1;items.push({id:"spill-"+k,type:"circle",x:e[0]+(k-3)*20*u,y:e[1]+u*u*75,r:9,fill:"blue"});}}
  for(const [id,[s,q,col]] of Object.entries(LB))if(t>=SPOKE[id]&&(i===LINEOF_[id]-1||i===12)){const [x,y,w0,h0]=POS[id];const sz=i===12?SZ:Math.min(SZ,Math.round(72*camera.w/1080)),w=w0*sz/SZ,h=sz+8;items.push({id:id+"_bg",type:"rect",x:x-w/2,y:y-h/2,w,h,fill:"white",stroke:col},{id,type:"text",x,y,text:s,size:sz,fill:col});}
  return {camera,items};
 };
};
