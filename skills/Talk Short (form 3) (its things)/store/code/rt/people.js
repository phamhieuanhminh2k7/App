// A clay person, 1.8 m, feet at the origin, looks to +z. kind: 0 shirt and tie, 1 woman in a skirt, 2 open shirt
// ids: 1 skin 2 shirt 3 trousers 4 shoe 5 hair 6 eye 7 tie and belt
LIB+=`
float torsoW(float y,float k){float w=mix(.150,.186,ss(1.0,1.30,y));w=mix(w,.155,ss(1.34,1.47,y));return k>.5&&k<1.5?w*.86-.012*exp(-pow((y-1.09)*9.,2.)):w;}
float torsoD(float y,float k){float w=mix(.108,.122,ss(1.0,1.28,y));w=mix(w,.078,ss(1.33,1.47,y));return k>.5&&k<1.5?w*.86+.022*exp(-pow((y-1.27)*11.,2.)):w;}
vec2 person(vec3 p,float k){
 float bd=cap(p,vec3(0,.3,0),vec3(0,1.5,0),.42);if(bd>.25)return vec2(bd,0.);
 bool wo=k>.5&&k<1.5;vec3 q=vec3(abs(p.x),p.y,p.z);vec2 r=vec2(1e9,0);
 float sg=sign(p.x);
 // cloth folds
 float fo=0.;
 // --- head
 if(p.y>1.33){
  vec3 h=q-vec3(0,1.645,0);
  float d=ell(h,vec3(.092,.118,.108));
  d=smin(d,ell(h-vec3(0,-.068,.018),vec3(wo?.060:.070,.070,.078)),.055);
  d=smin(d,ell(h-vec3(.042,-.036,.062),vec3(.034,.030,.030)),.03);
  d=smax(d,-ell(h-vec3(.036,.006,.112),vec3(.024,.013,.022)),.018);
  d=smin(d,cone(h,vec3(0,.012,.096),vec3(0,-.026,.123),.010,.0155),.022);
  d=smin(d,ell(h-vec3(.010,-.031,.112),vec3(.010,.008,.011)),.008);
  d=smin(d,cap(h,vec3(.018,.0275,.099),vec3(.056,.028,.080),.0062),.014);
  d=smax(d,-cap(h,vec3(0,-.0655,.103),vec3(.0235,-.0610,.093),.0032),.007);
  d=smin(d,cap(h,vec3(0,-.0745,.0955),vec3(.012,-.073,.094),.0045),.010);
  float ea=ell(h-vec3(.099,-.008,-.008),vec3(.013,.031,.020));ea=smax(ea,-ell(h-vec3(.112,-.006,-.004),vec3(.008,.018,.011)),.006);
  d=smin(d,ea,.008);
  d=smin(d,cone(p,vec3(0,1.40,-.018),vec3(0,1.56,-.012),wo?.047:.057,wo?.043:.053),.03);
  mn(r,d,1.);
  vec3 e=h-vec3(.036,.006,.080);mn(r,length(e)-.0175,6.);
  // hair
  vec3 g=p-vec3(0,1.645,0);float ha;
  if(wo){ha=ell(g-vec3(0,.018,-.012),vec3(.114,.122,.124));
   float bob=ell(vec3(q.x,g.yz)-vec3(.074,-.045,-.012),vec3(.052,.118,.082));ha=smin(ha,bob,.05);ha=smin(ha,ell(g-vec3(0,-.05,-.065),vec3(.10,.115,.065)),.05);
   float fc=ell(vec3(q.x*.96,g.y,g.z)-vec3(0,-.055,.125),vec3(.082,.125,.115));fc=smin(fc,ell(g-vec3(.03,.045,.13),vec3(.055,.05,.07)),.03);ha=smax(ha,-fc,.014);
   ha+=.0016*sin(g.x*150.+sin(g.y*20.)*2.)*ss(-.1,.1,.12-g.z);
  }else{ha=ell(g-vec3(0,.024,-.012),vec3(.106,.112,.120));
   ha=smax(ha,-(g.y+.030-.10*ss(.0,.07,g.z)-.045*ss(.05,.10,g.z)),.012);
   vec3 qf=g-vec3(k>1.5?-.012:.016,.100,.036);qf.xy*=rot(k>1.5?.16:-.2);ha=smin(ha,ell(qf,vec3(.090,.036,.078)),.022);
   ha+=.0018*sin(g.x*140.+g.z*60.+sin(g.y*30.));
   ha=min(ha,box(vec3(q.x,g.yz)-vec3(.094,-.018,.024),vec3(.004,.024,.008),.004));}
  mn(r,ha*.85,5.);
 }
 // --- torso
 {float y=clamp(p.y,.98,1.47);float w=torsoW(y,k),dp=torsoD(y,k);
  fo=.0022*sin(p.y*46.+p.x*17.*sg+sin(p.x*30.)*1.5)*ss(1.22,1.03,p.y)+.0016*sin(p.x*60.+p.y*35.)*ss(1.2,1.4,p.y)*ss(.08,.16,q.x);
  vec2 s=vec2(q.x/w,(p.z+.004)/dp);float l=pow(pow(abs(s.x),2.5)+pow(abs(s.y),2.5),1./2.5);
  float d=(l-1.)*min(w,dp)*.82;d=smax(d,p.y-1.485-q.x*-.22,.03);d=smax(d,.985-p.y,.02);
  // sleeves
  vec3 sh=vec3(wo?.156:.188,wo?1.395:1.40,-.004),el=vec3(wo?.205:.245,1.135,-.018),wr=vec3(wo?.212:.258,.885,.035);
  float a=smin(cone(p*vec3(sg,1,1),sh,el,wo?.046:.057,wo?.037:.046),cone(p*vec3(sg,1,1),el,wr,wo?.037:.047,wo?.028:.035),.02);
  a+=.0026*sin(p.y*70.+p.z*40.)*exp(-pow((p.y-1.12)*9.,2.))+.0014*sin(p.y*110.+p.x*50.)*ss(1.02,.92,p.y);
  d=smin(d,a,.045);d+=fo;
  if(!wo){d=min(d,cone(p*vec3(sg,1,1),wr+vec3(0,.018,-.002),wr+vec3(.001,-.018,.003),.0385,.0385));}
  // placket and collar
  if(k>1.5){float z=torsoD(p.y,k);d=min(d,box(p-vec3(0,1.23,z-.002),vec3(.013,.21,.0035),.002));for(int i=0;i<5;i++){vec3 b=p-vec3(0,1.07+.075*float(i),torsoD(1.07+.075*float(i),k)+.003);d=min(d,length(b*vec3(1,1,1.6))-.0062);}}
  if(wo){d=smax(d,-(box(p-vec3(0,1.44,.09),vec3(.012,.055,.05),.005)-.006),.012);}
  else{vec3 c=q-vec3(0,1.462,-.006);c.y+=c.z*.32;float ri=max(abs(length(c.xz*vec2(1,1.02))-.0665)-.0065,abs(c.y)-.021)-.002;ri=max(ri,-(c.z-.052+q.x*.0));d=min(d,ri);
   vec3 v=q-vec3(.036,1.428,.076);v.xy*=rot(.62);v.yz*=rot(-.42);d=min(d,box(v,vec3(.017,.036,.0055),.004));}
  mn(r,d*.9,2.);
  if(k<.5){float yy=p.y;float z=torsoD(clamp(yy,.98,1.47),k)+.007+.004*ss(1.3,1.1,yy);float tw=mix(.034,.015,ss(1.10,1.42,yy));float dt=box(vec3(p.x,p.y-1.255,p.z-z),vec3(tw,.165,.007),.004);dt=smax(dt,dot(vec3(q.x,p.y-1.090,0),normalize(vec3(-.9,-1,0)))-.014,.004);
   dt=min(dt,box(p-vec3(0,1.437,torsoD(1.437,k)+.018),vec3(.018-.10*(1.45-p.y)*.5,.018,.011),.005));mn(r,dt*.8,7.);}
  // belt
  if(!wo){float b=(l-1.02)*min(w,dp)*.8-.006;b=max(b,abs(p.y-.998)-.017);b=min(b,box(p-vec3(0,.998,dp+.006),vec3(.022,.016,.006),.003));mn(r,b,7.);}
 }
 // --- hands
 {vec3 h=p*vec3(sg,1,1)-vec3(wo?.214:.262,.818,.045);if(length(h+vec3(0,.04,0))<.2){
  float d=ell(h-vec3(0,.012,0),vec3(.017,.044,.033));d=smin(d,cap(h,vec3(0,.07,-.012),vec3(0,.03,-.004),.021),.02);
  for(int i=0;i<4;i++){float f=float(i);vec3 a=vec3(0,-.022+.004*abs(f-1.5),.025-.0165*f),m=a+vec3(-.001,-.036+.003*abs(f-1.2),.002),e=m+vec3(-.013,-.026,.0);float fg=min(cap(h,a,m,.0088),cone(h,m,e,.0086,.0072));d=smin(d,fg,.007);}
  d=smin(d,min(cap(h,vec3(-.004,.018,.028),vec3(-.013,-.014,.043),.0095),cap(h,vec3(-.013,-.014,.043),vec3(-.017,-.037,.041),.0082)),.010);
  mn(r,d,1.);}}
 // --- legs
 if(p.y<1.02){
  if(wo){float y=clamp(p.y,.50,1.);float w=mix(.142,.170,ss(.50,.82,y))-.034*ss(.86,1.,y),dp=mix(.095,.122,ss(.5,.8,y))-.024*ss(.86,1.,y);float l=pow(pow(abs(q.x/w),2.4)+pow(abs(p.z/dp),2.4),1./2.4);float d=(l-1.)*min(w,dp)*.82;d=max(d,abs(p.y-.76)-.262);d+=.0012*sin(p.x*50.+p.y*9.);mn(r,d-.002,3.);
   float g=smin(cone(q,vec3(.062,.56,.0),vec3(.060,.33,-.012),.050,.043),cone(q,vec3(.060,.33,-.012),vec3(.060,.08,-.008),.043,.026),.03);mn(r,g,1.);
   vec3 s=q-vec3(.062,.030,.035);float f=smin(ell(s-vec3(0,-.002,.035),vec3(.033,.026,.062)),ell(s-vec3(0,.012,-.045),vec3(.027,.036,.034)),.03);f=smax(f,-ell(s-vec3(0,.052,.010),vec3(.024,.038,.062)),.01);f=max(f,-p.y+.002);mn(r,f,4.);
  }else{
   float y=clamp(p.y,.80,1.);float w=mix(.176,.156,ss(.84,1.,y)),dp=mix(.122,.110,ss(.84,1.,y));float l=pow(pow(abs(q.x/w),2.6)+pow(abs(p.z/dp),2.6),1./2.6);float d=(l-1.)*min(w,dp)*.82;d=smax(d,abs(p.y-.90)-.09,.03);
   float g=cone(q*vec3(1,1,.92),vec3(.088,.88,0),vec3(.096,.075,-.004),.088,.060);g=max(g,.052-p.y);
   g-=.0045*exp(-pow((q.x-.092)*70.,2.))*ss(-.02,.05,p.z)*ss(.95,.7,p.y);
   g+=.0045*sin(p.y*85.+p.z*14.+sg)*ss(.22,.08,p.y)+.002*sin(p.y*44.+q.x*50.)*exp(-pow((p.y-.50)*8.,2.));
   d=smin(d,g,.035);d=max(d,-(q.x-.0035-.004*ss(.8,.2,p.y))*ss(.86,.80,p.y)*1.);mn(r,d*.88,3.);
   vec3 s=q-vec3(.100,.036,.045);s.xz*=rot(-.09);float f=smin(ell(s-vec3(0,-.004,.045),vec3(.047,.036,.088)),ell(s-vec3(0,.012,-.048),vec3(.040,.046,.052)),.05);f=max(f,-p.y+.006);
   float so=max(box2(s.xz-vec2(0,.012),vec2(.047,.122),.046),abs(p.y-.010)-.009);f=min(f,so);
   for(int i=0;i<3;i++)f=min(f,cap(s,vec3(-.014,.030-.005*float(i),.022+.017*float(i)),vec3(.014,.030-.005*float(i),.022+.017*float(i)),.0032));
   mn(r,f*.9,4.);}
 }
 return r;}
vec4 pmat(float m,vec3 p,float s){float a=m<1.5?.60:m<2.5?.47:m<3.5?.37:m<4.5?.27:m<5.5?.31:m<6.5?.78:.25;return vec4(vec3(a*s),m>5.5&&m<6.5?.75:.28);}
`;
