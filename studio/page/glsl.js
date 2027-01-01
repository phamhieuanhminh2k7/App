// What the graphics card does with every corner and every point. LIGHT is one piece of its own and the only place where brightness is decided: Minecraft's own light today, real lamps one day.
export const LIGHT = `
uniform vec3 uSky, uAmb, uFogC, uSunC; uniform vec4 uFog; uniform vec3 uCam, uSunD; uniform float uDraft, uTime;
float curve(float l){ return l/(4.0-3.0*l); }
// sky and lamp: how much of the sky's and of a torch's light reaches the place, 0 to 1
vec3 light(vec3 p, vec3 n, float shade, float sky, float lamp){
  float b=curve(lamp)*1.5; vec3 torch=vec3(b, b*((b*0.6+0.4)*0.6+0.4), b*(b*b*0.6+0.4));
  vec3 c=uAmb+uSky*curve(sky)+torch; c=clamp(c,0.0,1.0); return c*shade; }
float bodyShade(vec3 n){ return min(1.0, 0.4+0.6*(max(0.0,dot(n,normalize(vec3(0.2,1.0,-0.7))))+max(0.0,dot(n,normalize(vec3(-0.2,1.0,0.7)))))); }
vec3 air(vec3 c, vec3 p){ vec3 v=p-uCam; float d=length(v); float f=smoothstep(uFog.x,uFog.y,d)*uFog.z; f=max(f, uFog.w*(1.0-exp(-d*0.012))*exp(-max(p.y-uCam.y+6.0,0.0)*0.05));
  float s=pow(max(dot(normalize(v),uSunD),0.0),4.0); return mix(c, mix(uFogC,uSunC,s*0.75), clamp(f,0.0,1.0)); }
vec3 grey(vec3 side, vec3 n, vec2 e, vec2 size, float px){ vec2 m=min(e,size-e); float l=min(m.x,m.y); float w=max(px,0.02); float k=smoothstep(w*0.4,w*1.4,l); return mix(side*0.28, side*(0.62+0.38*max(n.y,0.0)+0.12*abs(n.x)), k); }
`;
export const BLOCK_V = `
layout(location=0) in vec3 aP; layout(location=1) in vec3 aT; layout(location=2) in vec4 aC; layout(location=3) in vec4 aL; layout(location=4) in vec4 aE;
uniform mat4 uVP; uniform float uWind; uniform float uT; out vec3 vT; out vec4 vC; out vec4 vL; out vec3 vP; out vec2 vE;
void main(){ vec3 p=aP; if(aL.w>0.5) p.xz+=vec2(sin(uT*1.7+aP.x*0.9+aP.z*0.6),cos(uT*1.3+aP.z*0.8))*0.035*uWind; vT=aT; vC=aC; vL=aL; vP=p; vE=aE.xy; gl_Position=uVP*vec4(p,1.0); }`;
export const BLOCK_F = LIGHT + `
in vec3 vT; in vec4 vC; in vec4 vL; in vec3 vP; in vec2 vE; uniform sampler2DArray uBlocks; out vec4 o;
vec2 crisp(vec2 uv, float k){ vec2 t=uv*k, f=max(fwidth(t),vec2(1e-4)), r=fract(t); return (floor(t)+clamp(r/f,0.0,0.5)+clamp((r-1.0)/f+0.5,0.0,0.5))/k; }
void main(){ vec4 t=textureGrad(uBlocks,vec3(crisp(vT.xy,16.0),vT.z),dFdx(vT.xy),dFdy(vT.xy)); if(t.a<0.5) discard; vec3 n=normalize(cross(dFdx(vP),dFdy(vP)));
  if(uDraft>0.5){ vec2 f=fract(vE+0.0001); vec3 g=grey(vec3(0.60,0.62,0.64),n,f,vec2(1.0),fwidth(vE.x)+fwidth(vE.y)); g=mix(g,vec3(0.78,0.80,0.82),smoothstep(14.0,80.0,length(vP-uCam))*0.9); o=vec4(g,1.0); return; }
  o=vec4(air(t.rgb*vC.rgb*light(vP,n,vL.x,vL.y,vL.z),vP),1.0); }`;
export const BODY_V = `
layout(location=0) in vec3 aP; layout(location=1) in vec3 aN; layout(location=2) in vec2 aU; layout(location=3) in vec2 aB; layout(location=4) in vec4 aE;
layout(location=5) in vec4 iA; layout(location=6) in vec4 iB; layout(location=7) in vec4 iC; layout(location=8) in vec4 iD; layout(location=9) in vec4 iE;
uniform mat4 uVP; uniform sampler2D uPose; uniform vec2 uSheet; uniform float uBoneFix; out vec3 vU; out vec3 vN; out vec3 vP; flat out vec4 vI; flat out vec3 vM; out vec4 vE; flat out float vS;
mat4 bone(float row, int b){ int r=int(row); int c=(r/16384)*72+b*3, y=r%16384; vec4 a=texelFetch(uPose,ivec2(c,y),0), d=texelFetch(uPose,ivec2(c+1,y),0), e=texelFetch(uPose,ivec2(c+2,y),0); return mat4(a.x,d.x,e.x,0., a.y,d.y,e.y,0., a.z,d.z,e.z,0., a.w,d.w,e.w,1.); }
void main(){ int b=uBoneFix<0.0?int(aB.x):int(uBoneFix); vec3 p,n;
  mat4 m=bone(iB.x,b); p=(m*vec4(aP,1.0)).xyz; n=mat3(m)*aN; if(iB.z>0.001){ mat4 k=bone(iB.y,b); p=mix(p,(k*vec4(aP,1.0)).xyz,iB.z); n=mix(n,mat3(k)*aN,iB.z); }
  float c=cos(iA.w), s=sin(iA.w); vec3 q=vec3(c*p.x+s*p.z,p.y,-s*p.x+c*p.z)*iB.w*0.05859375; vN=normalize(vec3(c*n.x+s*n.z,n.y,-s*n.x+c*n.z)); vP=iA.xyz+q;
  vS=aB.y; vU=vec3(aU, aB.y<0.5?iC.x:iC.y); vI=iD; vM=vec3(iC.zw,iE.x); vE=aE; gl_Position=uVP*vec4(vP,1.0); }`;
export const BODY_F = LIGHT + `
in vec3 vU; in vec3 vN; in vec3 vP; flat in vec4 vI; flat in vec3 vM; in vec4 vE; flat in float vS; uniform sampler2DArray uSkins, uParts; uniform float uIds; out vec4 o;
void main(){ vec4 t=vS<0.5?texture(uSkins,vec3(vU.xy/128.0,vU.z)):texture(uParts,vec3(vU.xy/256.0,vU.z)); if(t.a<0.5) discard;
  if(uIds>0.5){ o=vec4(vM.z/255.0, vS<0.5&&vU.x<64.0&&vU.y<32.0&&vU.x>=16.0&&vU.x<32.0&&vU.y>=16.0?1.0:0.0, 0.0, 1.0); return; }
  vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n;
  if(uDraft>0.5){ vec3 g=grey(vI.rgb,n,vE.xy,vE.zw,(fwidth(vE.x)+fwidth(vE.y))*0.9); if(vS<0.5&&vU.x>=16.0&&vU.x<32.0&&vU.y>=16.0&&vU.y<32.0) g*=0.35+1.25*dot(t.rgb,vec3(0.3,0.5,0.2)); o=vec4(mix(g,vec3(0.78,0.80,0.82),smoothstep(50.0,190.0,length(vP-uCam))*0.8),1.0); return; }
  vec3 c=t.rgb*light(vP,n,bodyShade(n),vM.x,vM.y); c=mix(c,vec3(0.85,0.12,0.08),vI.w); o=vec4(air(c,vP),1.0); }`;
export const SKY_V = `out vec2 v; void main(){ v=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.0-1.0; gl_Position=vec4(v,0.999999,1.0); v=v; }`;
export const SKY_F = LIGHT + `
in vec2 v; uniform mat4 uInv; uniform vec3 uTop, uCloudC; uniform float uGlow, uSunS, uClouds, uCloudY, uStars; uniform sampler2D uCloudT, uSunT; out vec4 o;
float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
void main(){ vec4 a=uInv*vec4(v,1.0,1.0); vec3 d=normalize(a.xyz/a.w-uCam); if(uDraft>0.5){ o=vec4(vec3(0.84,0.86,0.88)-0.10*max(d.y,0.0),1.0); return; }
  float e=d.y; vec3 c=mix(uFogC,uTop,smoothstep(-0.02,0.42,e)); float s=max(dot(d,uSunD),0.0), flat_=max(dot(normalize(vec3(d.x,0.0,d.z)),normalize(vec3(uSunD.x,0.0001,uSunD.z))),0.0);
  c=mix(c,uSunC,uGlow*pow(flat_,3.0)*exp(-max(e,0.0)*5.0)); c+=uSunC*0.25*pow(s,24.0)*uGlow;
  if(uStars>0.0&&e>0.0){ vec2 g=d.xz/(e+0.35)*60.0; float r=h(floor(g)); if(r>0.985) c+=uStars*fract(r*91.0); }
  vec3 x=normalize(cross(vec3(0.0,0.0,1.0),uSunD)), y=cross(uSunD,x); vec3 q=vec3(dot(d,x),dot(d,y),dot(d,uSunD)); if(q.z>0.0){ vec2 u=q.xy/q.z/uSunS*0.5+0.5; if(all(greaterThan(u,vec2(0.0)))&&all(lessThan(u,vec2(1.0)))){ vec4 t=texture(uSunT,u); c+=t.rgb*t.a; } }
  if(uClouds>0.0&&e>0.015){ float y0=uCloudY, t0=(y0-uCam.y)/e, hit=0.0, sh=0.7; vec3 w; for(int i=0;i<10;i++){ float yy=y0+float(i)*0.9; w=uCam+d*((yy-uCam.y)/e); vec2 k=(w.xz+vec2(uTime*1.2,0.0))/(12.0*256.0); if(texture(uCloudT,k).a>0.5){ hit=1.0; sh=i==0?0.78:0.92; break; } }
    if(hit>0.5){ float far=smoothstep(900.0,250.0,length(w-uCam)); c=mix(c,uCloudC*sh,0.82*far*uClouds); } }
  o=vec4(clamp(c,0.0,1.0),1.0); }`;
export const SPOT_V = `
layout(location=0) in vec2 aQ; layout(location=1) in vec4 iP; layout(location=2) in vec4 iQ; layout(location=3) in vec4 iC; layout(location=4) in vec4 iU;
uniform mat4 uVP; uniform vec3 uR, uU; out vec2 vU; out vec4 vC; out vec3 vP; flat out float vK; out vec2 vQ;
// iP place, size; iQ kind (0 faces the camera, 1 lies on the ground, 2 a streak along iQ.yzw), ...; iU picture
void main(){ vec3 p; vec2 q=aQ-0.5; if(iQ.x<0.5){ float c=cos(iQ.y),s=sin(iQ.y); q=vec2(c*q.x-s*q.y,s*q.x+c*q.y); p=iP.xyz+(uR*q.x+uU*q.y)*iP.w; } else if(iQ.x<1.5){ p=iP.xyz+vec3(q.x,0.0,q.y)*iP.w; } else { vec3 dir=iQ.yzw; vec3 side=normalize(cross(dir,cross(uR,uU))); p=iP.xyz+dir*q.y+side*q.x*iP.w; }
  vU=mix(iU.xy,iU.xy+iU.zw,vec2(aQ.x,1.0-aQ.y)); vC=iC; vP=p; vK=iQ.x; vQ=aQ; gl_Position=uVP*vec4(p,1.0); }`;
export const SPOT_F = LIGHT + `
in vec2 vU; in vec4 vC; in vec3 vP; flat in float vK; in vec2 vQ; uniform sampler2D uBits; uniform float uSolid; out vec4 o;
void main(){ if(vK>0.5&&vK<1.5){ float r=length(vQ-0.5)*2.0; o=vec4(0.0,0.0,0.0,vC.a*smoothstep(1.0,0.25,r)*(1.0-smoothstep(uFog.x*0.5,uFog.y,length(vP-uCam)))); if(uDraft>0.5) o.a*=0.6; return; }
  vec4 t=uSolid>0.5?vec4(1.0):texture(uBits,vU); if(vU.x<0.0) t=vec4(1.0); t*=vC; if(t.a<0.02) discard; if(uDraft>0.5){ o=vec4(vec3(0.35),t.a*0.5); return; } o=vec4(air(t.rgb*(uSky*0.9+uAmb),vP),t.a); }`;
// the last step: how a lens draws (what is not in focus gets soft), then the signs
export const LAST_F = `
in vec2 v; uniform sampler2D uPic, uDepth, uSign; uniform vec4 uLens; uniform vec2 uNF, uPx; uniform float uSignOn, uFlash; out vec4 o;
float far_(vec2 u){ float z=texture(uDepth,u).r*2.0-1.0; return 2.0*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x)); }
float soft(float d){ return clamp(abs(1.0/uLens.x-1.0/d)*uLens.y,0.0,uLens.z); }
void main(){ vec2 u=v*0.5+0.5; vec3 c=texture(uPic,u).rgb; if(uLens.z>0.0){ float d0=far_(u), r0=soft(d0); vec3 a=c; float n=1.0; for(int i=1;i<40;i++){ float k=float(i), g=k*2.39996, rr=sqrt(k/40.0)*uLens.z; vec2 q=u+vec2(cos(g),sin(g))*rr*uPx; float d=far_(q), s=soft(d); if(d>d0) s=min(s,r0*1.5); float w=smoothstep(rr-0.8,rr+0.8,s); a+=texture(uPic,q).rgb*w; n+=w; } c=a/n; }
  c=mix(c,vec3(1.0),uFlash); if(uSignOn>0.5){ vec4 s=texture(uSign,vec2(u.x,1.0-u.y)); c=mix(c,s.rgb,s.a); } o=vec4(c,1.0); }`;
