// drawn by ray tracer, light from the upper left; the end of the stem is the point it hangs from
{const FR=[[2.3,.34],[2.3,-.30],[2.3,.12]],sx=(L,b)=>b*(Math.sin(2.6)*.75+.35)+.03*Math.sin(L*3.1+b*7),K=.11/130;
THING('cherry',{about:'a dark red cherry on a short green-brown stem, hanging; can be unripe (dull grey-green) and ripen',size:[.23,.40,.2],origin:'hang',states:{ripe:'0 unripe .. 1 red (left out: red)'},colours:[],
 pictures:{0:'c0.png',1:'c1.png',2:'c2.png',3:'c3.png',4:'c4.png',5:'c5.png'},
 objs(M,o){const v=Math.floor((o.seed||0)*100)%3,I=TH.I,p=Math.round(cl(o.state.ripe??1)*24)/24,r=I['cherry/'+v],u=I['cherry/'+(v+3)];const q=p>=1?r:p<=0?u:mixed('cherry'+v+p,r.w,r.h,(x,c)=>{x.drawImage(r.im,0,0);x.globalCompositeOperation='destination-in';const y=mix(150,600,p),g=x.createLinearGradient(0,y-70,30,y+70);g.addColorStop(0,'#000');g.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=g;x.fillRect(0,0,r.w,r.h);x.globalCompositeOperation='destination-over';x.drawImage(u.im,0,0)});
  return[picObj(M,q,r.w/2+sx(...FR[v])*130,1.2*130,K,o)]}});}
