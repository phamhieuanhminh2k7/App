// What the graphics card does with every corner and every point. LIGHT is one piece of its own and the only place where brightness is decided: sun with shadows, the light of the sky, haze. Real lamps come in here one day.
// All of it is our own; brightness is counted as in nature (linear, without an upper end) and made into a picture at the very end (LAST_F). The grey draft uses none of it.
export const LIGHT = `
uniform vec3 uCam, uSunD, uBeam, uShade, uGround, uTopL, uFogL, uGlowL; uniform vec4 uFog; uniform float uDraft, uTime, uGlow, uClouds;
uniform vec4 uGas, uGasK; uniform vec3 uGasC; uniform sampler2DShadow uSun1; uniform sampler2D uSun2; uniform mat4 uSunM[3]; uniform vec3 uSunR; uniform float uSunN;
vec3 lin(vec3 c){ return c*(c*(c*0.305306011+0.682171111)+0.012522878); }
float curve(float l){ return l/(4.0-3.0*l); }
float grain(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(0.06711056,0.00583715)))); }
// ---- how much of the sun reaches a place: 0 in the shadow, 1 in the sun. The further the thing that throws it, the softer its edge
float sunAt(vec3 p, vec3 n, int taps){
  float facing=dot(n,uSunD); for(int i=0;i<3;i++){ float unit=uSunR[i]*2.0/uSunN; vec3 w=p+n*unit*(1.4+2.2*(1.0-max(facing,0.0))); vec3 q=(uSunM[i]*vec4(w,1.0)).xyz*0.5+0.5; float edge=max(abs(q.x-0.5),abs(q.y-0.5)); if(edge>0.47||q.z>0.999) continue;
    float a=grain(gl_FragCoord.xy)*6.2832, depth=uSunR[i]*2.0+160.0, far=0.0, hits=0.0; float look=clamp(0.35/uSunR[i],1.5/uSunN,0.02);
    if(taps>4) for(int k=0;k<5;k++){ float r=sqrt((float(k)+0.5)/5.0), g=float(k)*2.39996+a; float z=texture(uSun2,vec2((clamp(q.x+cos(g)*r*look,0.001,0.999)+float(i))/3.0,q.y+sin(g)*r*look)).r; if(z<q.z-0.0002){ far+=q.z-z; hits+=1.0; } }
    float wide=taps>4?(hits>0.0?clamp(far/hits*depth*0.022/(uSunR[i]*2.0),0.9/uSunN,look):1.0/uSunN):1.0/uSunN, sum=0.0;
    for(int k=0;k<taps;k++){ float r=sqrt((float(k)+0.5)/float(taps)), g=float(k)*2.39996+a; sum+=texture(uSun1,vec3((clamp(q.x+cos(g)*r*wide,0.001,0.999)+float(i))/3.0,q.y+sin(g)*r*wide,q.z-0.00012)); }
    return sum/float(taps); }
  return 1.0; }
// ---- the sky without its clouds: for the picture, for what shines and for the haze
vec3 skyAt(vec3 d){ float e=max(d.y,0.0); vec3 c=mix(uFogL,uTopL,1.0-exp(-e*3.4)); float s=max(dot(d,uSunD),0.0), side=max(dot(normalize(vec3(d.x,0.0001,d.z)),normalize(vec3(uSunD.x,0.0001,uSunD.z))),0.0);
  return c+uGlowL*uGlow*(0.55*pow(side,3.0)*exp(-e*4.5)+0.5*pow(s,8.0)+1.6*pow(s,90.0)); }
// ---- a surface: its colour, its place and face, how open it lies, sky and lamp, how much it shines and how smooth it is, how much light goes through it
vec4 lit(vec3 c, vec3 p, vec3 n, vec3 face, float open, float sky, float lamp, float metal, float smooth_, float thin){
  vec3 v=normalize(uCam-p); float k=curve(sky), d=length(uCam-p), ndl=dot(n,uSunD); float sun=(max(ndl,0.0)>0.0||thin>0.0)&&k>0.02?sunAt(p,face*sign(dot(face,uSunD)+0.0001),d<26.0?14:d<70.0?5:3):0.0;
  vec3 around=mix(uGround,uShade,n.y*0.5+0.5)+uFogL*0.10*max(dot(n,normalize(vec3(uSunD.x,0.2,uSunD.z))),0.0); float b=curve(lamp); vec3 torch=vec3(3.0,1.35,0.5)*b*b*1.6;
  vec3 soft=(around*k+uShade*0.012)*open+torch, hard=uBeam*sun*(max(ndl,0.0)+thin*(0.25+0.5*pow(max(dot(-v,uSunD),0.0),3.0)));
  vec3 diff=c*(1.0-metal*0.55), o=diff*(soft+hard); vec3 h=normalize(v+uSunD), f0=mix(vec3(0.04),c,metal); float nv=max(dot(n,v),0.0), pw=exp2(2.0+smooth_*6.5), fr=pow(1.0-nv,5.0);
  o+=uBeam*sun*max(ndl,0.0)*(f0+(1.0-f0)*pow(1.0-max(dot(h,v),0.0),5.0))*pow(max(dot(n,h),0.0),pw)*(pw+6.0)*0.055*smooth_;
  vec3 r=reflect(-v,n); o+=(r.y>-0.1?skyAt(normalize(vec3(r.x,max(r.y,0.02),r.z))):uGround)*(f0+(1.0-f0)*fr*0.6)*smooth_*k*open*mix(0.55,0.85,metal);
  float ls=dot(diff*soft,vec3(0.3,0.5,0.2)), la=dot(o,vec3(0.3,0.5,0.2)); return vec4(o,clamp(ls/max(la,0.0001),0.0,1.0)); }
// a cloud that lies on the ground (poison gas): uGas its field x,z to x,z; uGasK ground, height, how thick, how soft its edge
float billow(vec3 p){ vec3 q=p*vec3(0.34,0.55,0.34)+vec3(uTime*0.16,-uTime*0.05,uTime*0.22); float a=sin(q.x+1.7*sin(q.z*0.8))*sin(q.z*1.1+1.3*sin(q.x*0.7+q.y)); q=q*2.3+a; float b=sin(q.x+sin(q.y+q.z))*sin(q.z+1.1*sin(q.x)); return clamp(0.55+0.40*a+0.25*b,0.0,1.3); }
float gasAt(vec3 p){ vec2 m=min(p.xz-uGas.xy,uGas.zw-p.xz); float e=min(m.x,m.y), n=billow(p); float side=smoothstep(0.0,uGasK.w,e+(n-0.6)*uGasK.w*0.8), top=1.0-smoothstep(0.35,1.0,(p.y-uGasK.x)/(uGasK.y*(0.45+0.75*n))); return side*top*(0.25+0.9*n); }
vec3 gas(vec3 c, vec3 p){ if(uGasK.z<=0.0) return c; vec3 v=p-uCam; float d=length(v); v/=max(d,0.001); vec3 lo=vec3(uGas.x,uGasK.x-4.0,uGas.y), hi=vec3(uGas.z,uGasK.x+uGasK.y*1.3,uGas.w), iv=1.0/(v+vec3(equal(v,vec3(0.0)))*1e-5), a=(lo-uCam)*iv, b=(hi-uCam)*iv, n=min(a,b), f=max(a,b); float s=max(max(n.x,n.y),max(n.z,0.0)), e=min(min(f.x,f.y),min(f.z,min(d,s+70.0))); if(e<=s) return c;
  float h=(e-s)/10.0, t=s+h*grain(gl_FragCoord.xy), dens=0.0; for(int i=0;i<10;i++){ dens+=gasAt(uCam+v*t)*h; t+=h; } float k=1.0-exp(-dens*uGasK.z*0.16); vec3 g=uGasC*(uShade*0.95+uBeam*(0.16+0.30*pow(max(dot(v,uSunD),0.0),3.0))); return mix(c,g,k*0.97); }
vec3 air(vec3 c, vec3 p){ c=gas(c,p); vec3 v=p-uCam; float d=length(v); vec3 w=v/max(d,0.001); float f=smoothstep(uFog.x*0.35,uFog.y,d)*uFog.z; f=1.0-(1.0-f)*(1.0-uFog.w*(1.0-exp(-d*0.010))*exp(-max(p.y-uCam.y+6.0,0.0)*0.05)); f=max(f,(1.0-exp(-d*0.0032))*0.55);
  vec3 k=mix(mix(uFogL,uTopL,0.08),skyAt(normalize(vec3(w.x,max(w.y,0.0)+0.015,w.z))),smoothstep(0.80,0.995,length(w.xz))); return mix(c,k,clamp(f,0.0,1.0)); }
float dice(vec2 p){ p=fract(p*vec2(0.1031,0.1030)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*43.7); }
float even(vec2 p){ vec2 i=floor(p), f=p-i; f=f*f*f*(f*(f*6.0-15.0)+10.0); return mix(mix(dice(i),dice(i+vec2(1,0)),f.x),mix(dice(i+vec2(0,1)),dice(i+vec2(1,1)),f.x),f.y); }
float heap(vec2 p){ float a=0.5, s=0.0; for(int i=0;i<5;i++){ s+=a*even(p); p=mat2(1.58,1.21,-1.21,1.58)*p+7.3; a*=0.5; } return s; }
// how thick the clouds stand over a place: large heaps, torn at their edges
float thick(vec2 p){ float big=heap(p*0.55+3.1), fine=heap(p*1.9+vec2(uTime*0.004,9.0)); return max(0.0,big*0.78+fine*0.30-(0.66-0.20*uClouds)); }
vec3 clouds(vec3 c, vec3 d){ float e=d.y, s=max(dot(d,uSunD),0.0);
  if(uClouds>0.0&&e>0.01){ vec2 p=d.xz/(e+0.16)*2.1+vec2(uTime*0.012,uTime*0.004); vec2 to=uSunD.xz/max(0.35,length(uSunD.xz)+uSunD.y); float t=thick(p); if(t>0.0){ float in_=0.0; for(int i=1;i<5;i++) in_+=thick(p+to*0.11*float(i)); float through=exp(-in_*3.4), dens=1.0-exp(-t*13.0); vec3 k=uShade*1.15+uFogL*0.30+(uBeam*0.34+uGlowL*0.25)*through*(0.75+1.6*pow(s,6.0)); k*=1.0-0.32*smoothstep(0.1,0.5,t); float far=smoothstep(0.01,0.16,e); c=mix(c,mix(c,k,far),dens*min(1.0,uClouds)); } }
  return c; }
vec3 grey(vec3 side, vec3 n, vec2 e, vec2 size, float px){ vec2 m=min(e,size-e); float l=min(m.x,m.y); float w=max(px,0.02); float k=smoothstep(w*0.4,w*1.4,l); return mix(side*0.28, side*(0.62+0.38*max(n.y,0.0)+0.12*abs(n.x)), k); }
// the small relief of a picture: bright points stand higher than dark ones
vec3 relief(vec3 n, vec3 p, vec2 uv, float h, float hx, float hy, float much){ vec3 a=dFdx(p), b=dFdy(p); vec2 u=dFdx(uv), w=dFdy(uv); vec3 x=cross(b,n), y=cross(n,a), t=x*u.x+y*w.x, q=x*u.y+y*w.y; float m=inversesqrt(max(dot(t,t),dot(q,q))+1e-12); return normalize(n-(t*(hx-h)+q*(hy-h))*m*much); }
`;
export const BLOCK_V = `
layout(location=0) in vec3 aP; layout(location=1) in vec3 aT; layout(location=2) in vec4 aC; layout(location=3) in vec4 aL; layout(location=4) in vec4 aE;
invariant gl_Position; uniform mat4 uVP; uniform float uWind; uniform float uT; out vec3 vT; out vec4 vC; out vec4 vL; out vec3 vP; out vec2 vE;
void main(){ vec3 p=aP; if(aL.w>0.5&&aL.w<1.5) p.xz+=vec2(sin(uT*1.7+aP.x*0.9+aP.z*0.6),cos(uT*1.3+aP.z*0.8))*0.035*uWind; vT=aT; vC=aC; vL=aL; vP=p; vE=aE.xy; gl_Position=uVP*vec4(p,1.0); }`;
export const BLOCK_F = LIGHT + `
in vec3 vT; in vec4 vC; in vec4 vL; in vec3 vP; in vec2 vE; uniform sampler2DArray uBlocks; out vec4 o;
vec2 crisp(vec2 uv, float k){ vec2 t=uv*k, f=max(fwidth(t),vec2(1e-4)), r=fract(t); return (floor(t)+clamp(r/f,0.0,0.5)+clamp((r-1.0)/f+0.5,0.0,0.5))/k; }
void main(){ vec4 t=textureGrad(uBlocks,vec3(crisp(vT.xy,16.0),vT.z),dFdx(vT.xy),dFdy(vT.xy)); if(t.a<0.5) discard; vec3 n=normalize(cross(dFdx(vP),dFdy(vP)));
  if(uDraft>0.5){ vec2 f=fract(vE+0.0001); vec3 g=grey(vec3(0.60,0.62,0.64),n,f,vec2(1.0),fwidth(vE.x)+fwidth(vE.y)); g=mix(g,vec3(0.78,0.80,0.82),smoothstep(14.0,80.0,length(vP-uCam))*0.9); o=vec4(g,1.0); return; }
  if(vL.w>1.5&&vL.w<2.5){ vec2 q=vP.xz; vec3 w=normalize(vec3((sin(q.x*5.0+uTime*0.8)+sin(q.y*7.3-uTime*0.7+q.x*2.0))*0.02,1.0,(sin(q.y*5.7+uTime*0.9)+sin(q.x*6.1+q.y*2.3+uTime*0.6))*0.02)); vec3 v=normalize(uCam-vP); float f=0.10+0.90*pow(1.0-max(dot(w,v),0.0),3.0); vec3 r=reflect(-v,w); float s=sunAt(vP,vec3(0.0,1.0,0.0),6); vec3 mud=lin(vC.rgb)*(uShade*0.7+uBeam*s*max(uSunD.y,0.0)*0.6); vec3 c=mix(mud,clouds(skyAt(normalize(vec3(r.x,max(r.y,0.03),r.z))),normalize(vec3(r.x,max(r.y,0.03),r.z)))*vec3(0.74,0.73,0.71),f)+uBeam*s*pow(max(dot(r,uSunD),0.0),420.0)*5.0; o=vec4(air(c*(0.85+0.15*vL.y),vP),2.0+f); return; }
  float way=abs(n.y)>0.7?(n.y>0.0?1.0:0.5):abs(n.z)>abs(n.x)?0.8:0.6, open=min(1.0,vL.x/way); open*=open; float plant=step(0.5,vL.w)*step(vL.w,1.5), wet=step(2.5,vL.w); vec3 m=n; float px=max(fwidth(vT.x),fwidth(vT.y))*16.0, lum=dot(t.rgb,vec3(0.3,0.5,0.2));
  if(px<0.45&&plant<0.5){ vec2 c=(floor(vT.xy*16.0)+0.5)/16.0; float h0=dot(textureLod(uBlocks,vec3(c,vT.z),0.0).rgb,vec3(0.3,0.5,0.2)), hx=dot(textureLod(uBlocks,vec3(c+vec2(0.0625,0.0),vT.z),0.0).rgb,vec3(0.3,0.5,0.2)), hy=dot(textureLod(uBlocks,vec3(c+vec2(0.0,0.0625),vT.z),0.0).rgb,vec3(0.3,0.5,0.2)); m=relief(n,vP,vT.xy,h0,hx,hy,1.6*(1.0-px/0.45)); }
  if(plant>0.5) m=normalize(mix(n,vec3(0.0,1.0,0.0),0.7)); vec4 c=lit(lin(t.rgb*vC.rgb),vP,m,plant>0.5?vec3(0.0,1.0,0.0):n,open,vL.y,vL.z,0.0,wet*0.55+(1.0-wet)*0.08*lum,plant*0.55); o=vec4(air(min(c.rgb,vec3(14.0)),vP),c.a); }`;
export const BODY_V = `
layout(location=0) in vec3 aP; layout(location=1) in vec3 aN; layout(location=2) in vec2 aU; layout(location=3) in vec2 aB; layout(location=4) in vec4 aE;
layout(location=5) in vec4 iA; layout(location=6) in vec4 iB; layout(location=7) in vec4 iC; layout(location=8) in vec4 iD; layout(location=9) in vec4 iE;
invariant gl_Position; uniform mat4 uVP; uniform sampler2D uPose; uniform vec2 uSheet; uniform float uBoneFix; out vec3 vU; out vec3 vN; out vec3 vP; flat out vec4 vI; flat out vec3 vM; out vec4 vE; flat out float vS;
mat4 bone(float row, int b){ int r=int(row); int c=(r/16384)*72+b*3, y=r%16384; vec4 a=texelFetch(uPose,ivec2(c,y),0), d=texelFetch(uPose,ivec2(c+1,y),0), e=texelFetch(uPose,ivec2(c+2,y),0); return mat4(a.x,d.x,e.x,0., a.y,d.y,e.y,0., a.z,d.z,e.z,0., a.w,d.w,e.w,1.); }
void main(){ int b=uBoneFix<0.0?int(aB.x):int(uBoneFix); vec3 p,n;
  mat4 m=bone(iB.x,b); p=(m*vec4(aP,1.0)).xyz; n=mat3(m)*aN; if(iB.z>0.001){ mat4 k=bone(iB.y,b); p=mix(p,(k*vec4(aP,1.0)).xyz,iB.z); n=mix(n,mat3(k)*aN,iB.z); }
  float c=cos(iA.w), s=sin(iA.w); vec3 q=vec3(c*p.x+s*p.z,p.y,-s*p.x+c*p.z)*iB.w*0.05859375; vN=normalize(vec3(c*n.x+s*n.z,n.y,-s*n.x+c*n.z)); vP=iA.xyz+q;
  vS=aB.y; vU=vec3(aU, aB.y<0.5?iC.x:iC.y); vI=iD; vM=vec3(iC.zw,iE.x); vE=aE; gl_Position=uVP*vec4(vP,1.0); }`;
export const BODY_F = LIGHT + `
in vec3 vU; in vec3 vN; in vec3 vP; flat in vec4 vI; flat in vec3 vM; in vec4 vE; flat in float vS; uniform sampler2DArray uSkins, uParts; uniform float uIds; out vec4 o;
void main(){ vec4 t=vS<0.5?texture(uSkins,vec3(vU.xy/128.0,vU.z)):texture(uParts,vec3(vU.xy/256.0,vU.z)); if(t.a<0.5) discard;
  if(distance(vP,uCam)<0.62) discard;      // a spear or an arm right before the lens would hide the picture
  if(uIds>0.5){ o=vec4(vM.z/255.0, vS<0.5&&vU.x<64.0&&vU.y<32.0&&vU.x>=16.0&&vU.x<32.0&&vU.y>=16.0?1.0:0.0, 0.0, 1.0); return; }
  vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n;
  if(uDraft>0.5){ vec3 g=grey(vI.rgb,n,vE.xy,vE.zw,(fwidth(vE.x)+fwidth(vE.y))*0.9); if(vS<0.5&&vU.x>=16.0&&vU.x<32.0&&vU.y>=16.0&&vU.y<32.0) g*=0.35+1.25*dot(t.rgb,vec3(0.3,0.5,0.2)); o=vec4(mix(g,vec3(0.78,0.80,0.82),smoothstep(50.0,190.0,length(vP-uCam))*0.8),1.0); return; }
  float hi=max(t.r,max(t.g,t.b)), lo=min(t.r,min(t.g,t.b)), dull=1.0-smoothstep(0.06,0.20,(hi-lo)/max(hi,0.05)), gold=smoothstep(0.45,0.7,(t.r-t.b)/max(hi,0.05))*smoothstep(0.55,0.75,t.g)*smoothstep(0.0,0.1,t.r-t.g);
  float steel=vS>0.5?dull*smoothstep(0.30,0.46,hi)*(1.0-smoothstep(0.86,0.95,lo)):0.0; if(vS>0.5) steel=max(steel,gold*0.8); vec3 m=n; float px=max(fwidth(vU.x),fwidth(vU.y)), side=vS<0.5?128.0:256.0;
  if(px<0.45){ vec2 c=floor(vU.xy)+0.5; vec3 W=vec3(0.3,0.5,0.2); float h0,hx,hy; if(vS<0.5){ h0=dot(textureLod(uSkins,vec3(c/side,vU.z),0.0).rgb,W); hx=dot(textureLod(uSkins,vec3((c+vec2(1,0))/side,vU.z),0.0).rgb,W); hy=dot(textureLod(uSkins,vec3((c+vec2(0,1))/side,vU.z),0.0).rgb,W); } else { h0=dot(textureLod(uParts,vec3(c/side,vU.z),0.0).rgb,W); hx=dot(textureLod(uParts,vec3((c+vec2(1,0))/side,vU.z),0.0).rgb,W); hy=dot(textureLod(uParts,vec3((c+vec2(0,1))/side,vU.z),0.0).rgb,W); } m=relief(n,vP,vU.xy,h0,hx,hy,(vS<0.5?0.35:0.7)*(1.0-px/0.45)); }
  vec4 c=lit(lin(mix(t.rgb,vec3(0.85,0.12,0.08),vI.w)),vP,m,n,1.0,vM.x,vM.y,steel*0.75,steel*0.62+(1.0-steel)*0.10,0.0); o=vec4(air(min(c.rgb,vec3(14.0)),vP),c.a); }`;
// what the sun sees: only how far away it is
export const BLOCK_S = `in vec3 vT; uniform sampler2DArray uBlocks; out vec4 o; void main(){ if(texture(uBlocks,vT).a<0.5) discard; o=vec4(1.0); }`;
export const BODY_S = `in vec3 vU; flat in float vS; uniform sampler2DArray uSkins, uParts; out vec4 o; void main(){ float a=vS<0.5?texture(uSkins,vec3(vU.xy/128.0,vU.z)).a:texture(uParts,vec3(vU.xy/256.0,vU.z)).a; if(a<0.5) discard; o=vec4(1.0); }`;
export const SKY_V = `out vec2 v; void main(){ v=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.0-1.0; gl_Position=vec4(v,0.999999,1.0); v=v; }`;
export const SKY_F = LIGHT + `
in vec2 v; uniform mat4 uInv; uniform float uSunS, uStars; uniform sampler2D uSunT; out vec4 o;
void main(){ vec4 a=uInv*vec4(v,1.0,1.0); vec3 d=normalize(a.xyz/a.w-uCam); if(uDraft>0.5){ o=vec4(vec3(0.84,0.86,0.88)-0.10*max(d.y,0.0),1.0); return; }
  vec3 c=skyAt(d); float e=d.y, s=max(dot(d,uSunD),0.0);
  if(uStars>0.0&&e>0.0){ vec2 g=d.xz/(e+0.35)*170.0; float r=dice(floor(g)); if(r>0.990) c+=uStars*fract(r*91.0)*0.6; }
  vec3 x=normalize(cross(vec3(0.0,0.0,1.0),uSunD)), y=cross(uSunD,x); vec3 q=vec3(dot(d,x),dot(d,y),dot(d,uSunD)); if(q.z>0.0&&uSunS>0.001){ vec2 u=q.xy/q.z/uSunS*0.5+0.5; if(all(greaterThan(u,vec2(0.0)))&&all(lessThan(u,vec2(1.0)))){ vec4 t=texture(uSunT,u); c+=lin(t.rgb)*t.a*(uBeam*1.5+uGlowL); } }
  c=clouds(c,d); c=gas(c,uCam+d*400.0);
  o=vec4(min(c,vec3(20.0)),0.0); }`;
export const SPOT_V = `
layout(location=0) in vec2 aQ; layout(location=1) in vec4 iP; layout(location=2) in vec4 iQ; layout(location=3) in vec4 iC; layout(location=4) in vec4 iU;
uniform mat4 uVP; uniform vec3 uR, uU; out vec2 vU; out vec4 vC; out vec3 vP; flat out float vK; out vec2 vQ;
// iP place, size; iQ kind (0 faces the camera, 1 lies on the ground, 2 a streak along iQ.yzw), ...; iU picture
void main(){ vec3 p; vec2 q=aQ-0.5; if(iQ.x<0.5){ float c=cos(iQ.y),s=sin(iQ.y); q=vec2(c*q.x-s*q.y,s*q.x+c*q.y); p=iP.xyz+(uR*q.x+uU*q.y)*iP.w; } else if(iQ.x<1.5){ p=iP.xyz+vec3(q.x,0.0,q.y)*iP.w; } else { vec3 dir=iQ.yzw; vec3 side=normalize(cross(dir,cross(uR,uU))); p=iP.xyz+dir*q.y+side*q.x*iP.w; }
  vU=mix(iU.xy,iU.xy+iU.zw,vec2(aQ.x,1.0-aQ.y)); vC=iC; vP=p; vK=iQ.x; vQ=aQ; gl_Position=uVP*vec4(p,1.0); }`;
export const SPOT_F = LIGHT + `
in vec2 vU; in vec4 vC; in vec3 vP; flat in float vK; in vec2 vQ; uniform sampler2D uBits; uniform float uSolid; out vec4 o;
void main(){ if(vK>0.5&&vK<1.5){ float r=length(vQ-0.5)*2.0; o=vec4(0.0,0.0,0.0,vC.a*(uDraft>0.5?1.0:0.45)*smoothstep(1.0,0.25,r)*(1.0-smoothstep(uFog.x*0.5,uFog.y,length(vP-uCam)))); if(uDraft>0.5) o.a*=0.6; return; }
  vec4 t=uSolid>0.5?vec4(1.0):texture(uBits,vU); if(vU.x<0.0) t=vec4(1.0); t*=vC; if(t.a<0.02) discard; if(uDraft>0.5){ o=vec4(vec3(0.35),t.a*0.5); return; } float hot=vC.r>0.93&&vC.b<0.75?1.0:0.0; vec3 c=lin(t.rgb)*(uShade+uBeam*0.38*sunAt(vP,vec3(0.0,1.0,0.0),3)); o=vec4(air(mix(c,lin(t.rgb)*7.0,hot),vP),t.a); }`;
// ---- after the picture stands. What lies close together gets less light of the sky (corners, under a helmet, between men): worked out from how far everything is
const DEEP = `uniform sampler2D uDepth; uniform vec2 uNF; float far_(vec2 u){ float z=texture(uDepth,u).r*2.0-1.0; return 2.0*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x)); }`;
export const CLOSE_F = DEEP + `
in vec2 v; uniform vec2 uTan, uPx; out vec4 o; vec3 at(vec2 u){ float d=far_(u); return vec3((u*2.0-1.0)*uTan*d,d); }
void main(){ vec2 u=v*0.5+0.5; vec3 p=at(u); if(p.z>140.0){ o=vec4(1.0); return; } vec3 a=at(u+vec2(uPx.x,0.0))-p, b=p-at(u-vec2(uPx.x,0.0)), c=at(u+vec2(0.0,uPx.y))-p, e=p-at(u-vec2(0.0,uPx.y)); vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(e.z)?c:e)); if(n.z>0.0) n=-n;
  float turn=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(0.06711056,0.00583715))))*6.2832, sum=0.0, R=0.55+p.z*0.012; for(int i=0;i<14;i++){ float k=(float(i)+0.5)/14.0, g=float(i)*2.39996+turn; vec2 q=u+vec2(cos(g),sin(g))*k*R/(p.z*uTan*2.0); vec3 w=at(q)-p; float l=length(w); sum+=max(dot(w/max(l,0.0001),n)-0.06-0.0006*p.z,0.0)*smoothstep(R*1.6,R*0.2,l); }
  o=vec4(clamp(1.0-sum/14.0*2.7,0.0,1.0)); }`;
// the sun in the haze: where the air is lit and where a shadow stands in it
export const RAYS_F = LIGHT + DEEP + `
in vec2 v; uniform mat4 uInv; uniform float uMist; out vec4 o;
void main(){ vec2 u=v*0.5+0.5; vec4 a=uInv*vec4(v,1.0,1.0); vec3 d=normalize(a.xyz/a.w-uCam); float L=min(far_(u)*1.02,90.0), j=grain(gl_FragCoord.xy), s=0.0, sum=0.0; for(int i=0;i<22;i++){ float k=(float(i)+j)/22.0; k*=k; float t=k*L, w=2.0*sqrt(k)/22.0*L; vec3 p=uCam+d*t; float dens=exp(-max(p.y-1.0,0.0)*0.11); sum+=w*dens*(t<0.4?1.0:sunAt(p,uSunD,1)); }
  float c=dot(d,uSunD), ph=0.35+1.5*pow(max(c,0.0),5.0)+5.0*pow(max(c,0.0),40.0); o=vec4(uBeam*sum*uMist*ph,1.0); }`;
export const MILD_F = DEEP + `in vec2 v; uniform sampler2D uPic; uniform vec2 uPx; out vec4 o; void main(){ vec2 u=v*0.5+0.5; float d=far_(u), n=0.0; vec4 s=vec4(0.0); for(int x=-2;x<=2;x++) for(int y=-2;y<=2;y++){ vec2 q=u+vec2(x,y)*uPx; float w=exp(-min(abs(far_(q)-d)/(0.05*d+0.05),20.0))*((x==-2||x==2)?0.5:1.0)*((y==-2||y==2)?0.5:1.0)+0.00001; s+=texture(uPic,q)*w; n+=w; } o=s/n; }`;
// what lies together gets darker, the rays are added, and still water mirrors what stands beside it
export const JOIN_F = DEEP + `in vec2 v; uniform sampler2D uPic, uClose, uRays; uniform mat4 uInv, uVP; uniform vec3 uCam; uniform float uTime; out vec4 o;
void main(){ vec2 u=v*0.5+0.5; vec4 c=texture(uPic,u); if(c.a>1.5){ float f=clamp(c.a-2.0,0.0,1.0); vec4 a=uInv*vec4(v,1.0,1.0); vec3 d=normalize(a.xyz/a.w-uCam), e=uInv[2].xyz; vec4 q0=uInv*vec4(v,texture(uDepth,u).r*2.0-1.0,1.0); vec3 p=q0.xyz/q0.w; vec2 x=p.xz; vec3 w=normalize(vec3((sin(x.x*5.0+uTime*0.8)+sin(x.y*7.3-uTime*0.7+x.x*2.0))*0.012,1.0,(sin(x.y*5.7+uTime*0.9)+sin(x.x*6.1+x.y*2.3+uTime*0.6))*0.012)), r=reflect(d,w); float t=0.08; for(int i=0;i<34;i++){ vec3 m=p+r*t; vec4 s=uVP*vec4(m,1.0); vec2 z=s.xy/s.w*0.5+0.5; if(s.w<0.0||any(lessThan(z,vec2(0.0)))||any(greaterThan(z,vec2(1.0)))) break; float g=s.w-far_(z); if(g>0.0&&g<0.25+t*0.22){ vec4 k=texture(uPic,z); if(k.a<1.5) c.rgb=mix(c.rgb,min(k.rgb,vec3(6.0)),f*0.85*smoothstep(0.0,0.06,min(min(z.x,1.0-z.x),min(z.y,1.0-z.y)))); break; } t*=1.16; t+=0.02; } c.a=0.1; }
  // both were worked out coarsely: only those neighbours count that are as far away as this point, so nothing bleeds over an edge
  float d0=far_(u), k=0.0, n=0.0, m=0.0; vec3 y=vec3(0.0); vec2 a=1.0/vec2(textureSize(uRays,0)); for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++){ vec2 q=u+vec2(float(i),float(j))*a; float w=exp(-min(abs(far_(q)-d0)/(0.06*d0+0.05),20.0))*(i==0&&j==0?2.0:1.0)+0.00001; y+=texture(uRays,q).rgb*w; n+=w; vec2 h=u+vec2(float(i),float(j))*a*0.5; float e=exp(-min(abs(far_(h)-d0)/(0.06*d0+0.05),20.0))+0.00001; k+=texture(uClose,h).r*e; m+=e; } k/=m; y/=n;
  o=vec4(c.rgb*mix(1.0,k,clamp(c.a*0.85+0.15*step(0.001,c.a),0.0,1.0))+y,1.0); }`;
// how bright the picture is as a whole: an eye gets used to the dark, a little
export const METER_F = `uniform sampler2D uPic; out vec4 o; void main(){ float s=0.0, n=0.0; for(int x=0;x<8;x++) for(int y=0;y<14;y++){ vec2 u=vec2(float(x)+0.5,float(y)+0.5)/vec2(8.0,14.0); vec2 q=u-vec2(0.5,0.58); float w=exp(-dot(q,q)*7.0); s+=w*log(max(dot(texture(uPic,u).rgb,vec3(0.3,0.5,0.2)),0.004)); n+=w; } o=vec4(exp(s/n)); }`;
// what is very bright spreads in the lens: made smaller and smaller, then added up again
export const DOWN_F = `in vec2 v; uniform sampler2D uPic; uniform vec2 uPx; uniform float uFirst; out vec4 o; vec3 g(vec2 u){ vec3 c=min(texture(uPic,u).rgb,vec3(24.0)); return uFirst>0.5?c/(1.0+0.25*max(c.r,max(c.g,c.b))):c; } void main(){ vec2 u=v*0.5+0.5; o=vec4(g(u)*0.5+(g(u+uPx*vec2(1.0,1.0))+g(u+uPx*vec2(-1.0,1.0))+g(u+uPx*vec2(1.0,-1.0))+g(u-uPx))*0.125,1.0); }`;
export const UP_F = `in vec2 v; uniform sampler2D uPic, uMore; uniform vec2 uPx; out vec4 o; vec3 g(vec2 u){ return texture(uPic,u).rgb; } void main(){ vec2 u=v*0.5+0.5; vec3 c=(g(u+uPx)+g(u-uPx)+g(u+uPx*vec2(1.0,-1.0))+g(u+uPx*vec2(-1.0,1.0)))/12.0+(g(u+vec2(uPx.x*1.6,0.0))+g(u-vec2(uPx.x*1.6,0.0))+g(u+vec2(0.0,uPx.y*1.6))+g(u-vec2(0.0,uPx.y*1.6)))/6.0; o=vec4(texture(uMore,u).rgb+c*0.9,1.0); }`;
// the last step: how a lens draws (what is not in focus gets soft), how film answers to light, then the signs
export const LAST_F = DEEP + `
in vec2 v; uniform sampler2D uPic, uSign, uBloom, uMeter; uniform vec4 uLens; uniform vec2 uPx; uniform float uSignOn, uFlash, uPlain, uEv; uniform vec3 uCool, uWarm; out vec4 o;
float soft(float d){ return clamp(abs(1.0/uLens.x-1.0/d)*uLens.y,0.0,uLens.z); }
// light into picture: a soft foot in the dark, a long shoulder in the bright, colours that pale only slowly towards white
vec3 film(vec3 x){ x=max(x,0.0); float m=max(x.r,max(x.g,x.b)); x=mix(x,vec3(m),0.02+0.16*smoothstep(2.0,10.0,m)); float strong=(m-min(x.r,min(x.g,x.b)))/max(m,0.001); x*=1.0-0.38*smoothstep(0.55,1.0,strong)*smoothstep(0.25,1.6,m)*step(x.b+x.g,x.r*0.9); vec3 y=pow(x,vec3(1.34))*1.34; float q=max(y.r,max(y.g,y.b)); vec3 each=1.0-exp(-y/(1.0+0.16*y)*0.98), one=y/max(q,0.0001)*(1.0-exp(-q/(1.0+0.16*q)*0.98)); return pow(mix(each,one,0.42),vec3(1.0/2.2)); }
void main(){ vec2 u=v*0.5+0.5; vec3 c=texture(uPic,u).rgb; if(uLens.z>0.0){ float d0=far_(u), r0=soft(d0); vec3 a=c; float n=1.0; for(int i=1;i<30;i++){ float k=float(i), g=k*2.39996, rr=sqrt(k/30.0)*uLens.z; vec2 q=u+vec2(cos(g),sin(g))*rr*uPx; float d=far_(q), s=soft(d); if(d>d0) s=min(s,r0*1.5); float w=smoothstep(rr-0.8,rr+0.8,s); a+=min(texture(uPic,q).rgb,vec3(9.0))*w; n+=w; } c=a/n; }
  if(uPlain<0.5){ c=mix(c,texture(uBloom,u).rgb*0.30,0.13); vec2 r=(u-0.5)*vec2(0.85,1.0); c*=uEv*clamp(pow(0.34/max(texture(uMeter,vec2(0.5)).r,0.01),0.55),0.72,1.9)*(1.0-0.85*dot(r,r)*0.9); c=film(c); float l=dot(c,vec3(0.3,0.55,0.15)); c*=mix(uCool,uWarm,smoothstep(0.12,0.72,l)); c=mix(vec3(dot(c,vec3(0.3,0.55,0.15))),c,1.07); c+=(fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(0.06711056,0.00583715))))-0.5)/255.0; }
  c=mix(c,vec3(1.0),uFlash); if(uSignOn>0.5){ vec4 s=texture(uSign,vec2(u.x,1.0-u.y)); c=mix(c,s.rgb,s.a); } o=vec4(clamp(c,0.0,1.0),1.0); }`;
