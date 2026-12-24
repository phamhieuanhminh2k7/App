# Grey clay objects from a description. An object is a list of simple forms; this file turns it into a shader and a camera, render.mjs draws it.
# A form: {"p": "box|ball|egg|cyl|cone|cap|ring", ...}, y up, z toward the viewer, a grown person is about 1.75 high. Optional: rot [yaw, pitch, roll] in degrees,
# tone (grey 0..1 or "blue"), k (melts into what stands before it), cut (True: is carved out of what stands before it).
import math, json

def rot(yaw=0, pitch=0, roll=0):
    """the matrix that turns a form (local -> world): roll, then pitch, then yaw"""
    y, p, r = (math.radians(a) for a in (yaw, pitch, roll))
    Y = [[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]]
    P = [[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]]
    R = [[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]]
    return mul(Y, mul(P, R))
def mul(a, b): return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def mv(m, v): return [sum(m[i][k] * v[k] for k in range(3)) for i in range(3)]
def f(x): return f"{x:.5f}"
def v3(v): return f"vec3({f(v[0])},{f(v[1])},{f(v[2])})"

def half(o):
    """half the size of the form's own box, and its middle"""
    p = o["p"]
    if p == "cap":
        a, b = o["a"], o["b"]; r = max(o["r"], o.get("r2", o["r"]))
        return [abs(a[i] - b[i]) / 2 + r for i in range(3)], [(a[i] + b[i]) / 2 for i in range(3)]
    at = o.get("at", [0, 0, 0])
    if p == "box": return [s / 2 for s in o["size"]], at
    if p == "ball": return [o["r"]] * 3, at
    if p == "egg": return list(o["r"]), at
    if p == "cyl": return [o["r"], o["h"] / 2, o["r"]], at
    if p == "cone": R = max(o["r1"], o["r2"]) + o.get("round", 0); return [R, o["h"] / 2 + o.get("round", 0), R], at
    if p == "ring": return [o["r"] + o["tube"], o["tube"], o["r"] + o["tube"]], at
    if p == "dome": return [o["r"], o["r"], o["d"] / 2], at      # half a disc that stands, flat below
    raise ValueError("unknown form " + p)

def corners(o):
    h, c = half(o); M = rot(*o.get("rot", [0, 0, 0])) if o["p"] != "cap" else rot()
    return [[c[i] + mv(M, [sx * h[0], sy * h[1], sz * h[2]])[i] for i in range(3)] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]

def dist(o):
    """GLSL: the distance of point p to this form"""
    p = o["p"]
    if p == "cap": return f"sdCap(p,{v3(o['a'])},{v3(o['b'])},{f(o['r'])},{f(o.get('r2', o['r']))})"
    q = f"(p-{v3(o.get('at', [0, 0, 0]))})"
    if o.get("rot") and any(o["rot"]):
        M = rot(*o["rot"]); q = f"(mat3({','.join(f(M[i][j]) for i in range(3) for j in range(3))})*{q})"      # the rows of M as columns = its inverse
    if p == "box": h = [s / 2 for s in o["size"]]; r = min(o.get("round", .02), min(h) * .99); return f"sdBox({q},{v3(h)},{f(r)})"
    if p == "ball": return f"(length({q})-{f(o['r'])})"
    if p == "egg": return f"sdEgg({q},{v3(o['r'])})"
    if p == "cyl": r = min(o.get("round", .02), min(o["r"], o["h"] / 2) * .99); return f"sdCyl({q},{f(o['r'])},{f(o['h'] / 2)},{f(r)})"
    if p == "cone": return f"(sdCone({q},{f(o['h'] / 2)},{f(o['r1'])},{f(o['r2'])})-{f(o.get('round', 0))})"
    if p == "dome": return f"sdDome({q},{f(o['r'])},{f(o['d'] / 2)})"
    if p == "ring": return f"sdRing({q},{f(o['r'])},{f(o['tube'])})"

def tone(o):
    t = o.get("tone", .62)
    return "-1." if t == "blue" else f(t)

def model_code(name, forms):
    L = [f"vec2 m_{name}(vec3 p){{ vec2 r=vec2(1e5,.62); float d;"]
    for o in forms:
        L.append(f" d={dist(o)};")
        if o.get("cut"): L.append(" r.x=max(r.x,-d);")
        elif o.get("k"): L.append(f" r=melt(r,vec2(d,{tone(o)}),{f(o['k'])});")
        else: L.append(f" if(d<r.x) r=vec2(d,{tone(o)});")
    return "\n".join(L) + "\n return r; }"

def bbox(forms):
    P = [c for o in forms if not o.get("cut") for c in corners(o)]
    lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]
    return lo, hi

LIGHT = [-.42, .80, .43]
SHADER = """#version 300 es
precision highp float; precision highp int; out vec4 col;
uniform vec2 uAt; uniform int uN, uFour;
float sdBox(vec3 p, vec3 h, float r){ vec3 q=abs(p)-h+r; return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r; }
float sdEgg(vec3 p, vec3 r){ float k0=length(p/r), k1=length(p/(r*r)); return k1>0.? k0*(k0-1.)/k1 : -min(r.x,min(r.y,r.z)); }
float sdCyl(vec3 p, float R, float h, float r){ vec2 d=vec2(length(p.xz)-R+r, abs(p.y)-h+r); return min(max(d.x,d.y),0.)+length(max(d,0.))-r; }
float sdDome(vec3 p, float R, float h){ float e=.012; vec2 d=vec2(max(length(p.xy)-R+e, -p.y+e), abs(p.z)-h+e); return min(max(d.x,d.y),0.)+length(max(d,0.))-e; }
float sdRing(vec3 p, float R, float t){ return length(vec2(length(p.xz)-R,p.y))-t; }
float sdCone(vec3 p, float h, float r1, float r2){ vec2 q=vec2(length(p.xz),p.y), k1=vec2(r2,h), k2=vec2(r2-r1,2.*h);
  vec2 ca=vec2(q.x-min(q.x,(q.y<0.)?r1:r2), abs(q.y)-h), cb=q-k1+k2*clamp(dot(k1-q,k2)/dot(k2,k2),0.,1.);
  return ((cb.x<0.&&ca.y<0.)?-1.:1.)*sqrt(min(dot(ca,ca),dot(cb,cb))); }
float sdCap(vec3 p, vec3 a, vec3 b, float r1, float r2){ vec3 pa=p-a, ba=b-a; float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.); return length(pa-ba*h)-mix(r1,r2,h); }
vec2 melt(vec2 a, vec2 b, float k){ float h=clamp(.5+.5*(b.x-a.x)/k,0.,1.); return vec2(mix(b.x,a.x,h)-k*h*(1.-h), h>.5?a.y:b.y); }
//MODELS
vec2 scene(vec3 p){ vec2 res=vec2(1e5,.62); vec3 q; float bd; vec2 r;
//SCENE
 return res; }
const vec3 L=normalize(vec3(//LIGHT));
float shadow(vec3 ro, vec3 rd, float k){ float res=1., t=.012*SZ; for(int i=0;i<90;i++){ float h=scene(ro+rd*t).x; res=min(res, k*h/t); t+=clamp(h,.008*SZ,.16*SZ); if(res<.005||t>3.*SZ) break; } res=clamp(res,0.,1.); return res*res*(3.-2.*res); }
float ao(vec3 p, vec3 n){ float o=0., s=1.; for(int i=1;i<=5;i++){ float h=.035*SZ*float(i); float d=min(scene(p+n*h).x, p.y+n.y*h); o+=max(h-d,0.)/h*s; s*=.75; } return clamp(1.-.42*o,0.,1.); }
void main(){
  vec2 px=vec2(gl_FragCoord.x-.5, gl_FragCoord.y-.5)+uAt;      // picture pixels, y from the top (the rows are read in this order)
  vec3 rd=normalize(FW*FOCAL + RT*(px.x-CX) - UP*(px.y-CY)), ro=CAM;
  float t=max(0.,TNEAR), hit=-1.; vec2 r;
  for(int i=0;i<260;i++){ vec3 p=ro+rd*t; r=scene(p); if(r.x<.00045*SZ){ hit=t; break; } t+=r.x*.85; if(t>TFAR) break; }
  float tg = rd.y<0.? -ro.y/rd.y : 1e9;
  if(hit>0. && hit<tg+.002){
    vec3 p=ro+rd*hit; float e=.0007*SZ; vec2 k=vec2(1,-1);
    vec3 ks[4]=vec3[4](k.xyy,k.yyx,k.yxy,k.xxx), sum_=vec3(0); for(int i=0;i<uFour;i++) sum_+=ks[i]*scene(p+ks[i]*e).x; vec3 n=normalize(sum_);
    float occ=ao(p,n), dif=clamp(dot(n,L),0.,1.), sh=dif>0.? shadow(p+n*.012*SZ,L,9.):0.;
    float hemi=.5+.5*n.y, fill=clamp(dot(n,normalize(vec3(.8,.25,.55))),0.,1.), rim=pow(1.-clamp(dot(n,-rd),0.,1.),3.);
    float light = dif*(.45+.55*sh)*.55 + (.46+.30*hemi)*occ + fill*.14*occ + rim*.05;
    vec3 base = r.y<0.? vec3(.17,.33,.67) : vec3(r.y)*vec3(.985,.99,1.01);
    vec3 c=base*light*1.10; c=min(c,vec3(1.)); col=vec4(pow(c,vec3(.85)),1.); return;
  }
  if(tg<1e8){
    vec3 p=ro+rd*tg; p.y=.001*SZ;
    vec2 e_=(p.xz-MID)/(EXT+vec2(.30*SZ)); float fade=1.-smoothstep(.62,1.12,length(e_));
    if(fade>0.){
      float cast_=1.-shadow(p,L,2.6); float o=0.; for(int i=1;i<=6;i++){ float h=.040*SZ*float(i*i)/6.+.012*SZ; o+=clamp((h-scene(p+vec3(0,h,0)).x)/h,0.,1.)*(1.-float(i-1)/7.); }
      vec2 f_=(p.xz-MID)/(EXT*1.05+vec2(.07*SZ)); float blob=uN==1? 1.-smoothstep(.35,1.25,length(f_)) : 0.;
      float a=clamp(cast_*.14 + o*.075 + blob*.14,0.,.48)*fade; col=vec4(vec3(.09,.10,.13),a); return; }
  }
  col=vec4(0.);
}
"""

def build(obj, yaw, pitch=12.0, longest=1024, fov=16.0):
    """obj: {"models": {name: [forms]}, "place": [[model, [x,y,z], yaw, scale]], "marks": {name: [4 corners in world]}} -> (job, info)"""
    models, place = obj["models"], obj["place"]
    B = {n: bbox(F) for n, F in models.items()}
    pts, calls = [], []
    ALL = [hi - lo for lo, hi in [(min(mv(rot(ry), [c * s for c in B[n][i]])[k] + at[k] for n, at, ry, s in place for i in (0, 1)), max(mv(rot(ry), [c * s for c in B[n][i]])[k] + at[k] for n, at, ry, s in place for i in (0, 1))) for k in range(3)]]
    SZ = obj.get("sz") or max(.25, min(2.2, max(ALL)))
    for name, at, ry, s in place:
        lo, hi = B[name]; M = rot(ry)
        for x in (lo[0], hi[0]):
            for y in (lo[1], hi[1]):
                for z in (lo[2], hi[2]):
                    w = mv(M, [x * s, y * s, z * s]); pts.append([w[i] + at[i] for i in range(3)])
        mid = [(lo[i] + hi[i]) / 2 for i in range(3)]; h = [(hi[i] - lo[i]) / 2 + .03 for i in range(3)]
        c, sn = math.cos(math.radians(ry)), math.sin(math.radians(ry))
        calls.append((list(models).index(name), at, f(c), f(sn), f(s), mid, h))
    lo = [min(p[i] for p in pts) for i in range(3)]; hi = [max(p[i] for p in pts) for i in range(3)]
    mid = [(lo[i] + hi[i]) / 2 for i in range(3)]
    cy, sy, cp, sp = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    back = [sy * cp, sp, cy * cp]                      # from the object to the camera
    FW = [-b for b in back]; RT = [cy, 0, -sy]; UP = [-sy * sp, cp, -cy * sp]
    radius = math.dist(lo, hi) / 2; D = radius / math.sin(math.radians(fov) / 2)
    CAM = [mid[i] + back[i] * D for i in range(3)]
    def flat(w):
        d = [w[i] - CAM[i] for i in range(3)]; z = sum(d[i] * FW[i] for i in range(3))
        return sum(d[i] * RT[i] for i in range(3)) / z, -sum(d[i] * UP[i] for i in range(3)) / z
    # the frame: the object, plus where its shadow and its ground contact fall
    P = [flat(p) for p in pts]
    xs = [p[0] for p in P]; ys = [p[1] for p in P]; ow, oh = max(xs) - min(xs), max(ys) - min(ys)
    pad = .10 * SZ
    ground = [[x, 0, z] for x in (lo[0] - pad, hi[0] + pad) for z in (lo[2] - pad, hi[2] + pad)]
    reach = min(hi[1], SZ) * .32
    ground += [[g[0] - LIGHT[0] * reach, 0, g[2] - LIGHT[2] * reach] for g in ground]
    Q = P + [flat(g) for g in ground]
    xs = [p[0] for p in Q]; ys = [p[1] for p in Q]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys); m = .025 * max(x1 - x0, y1 - y0); x0 -= m; x1 += m; y0 -= m; y1 += m
    focal = longest / max(x1 - x0, y1 - y0); W, H = int(math.ceil((x1 - x0) * focal / 2) * 2), int(math.ceil((y1 - y0) * focal / 2) * 2)
    CX, CY = -x0 * focal, -y0 * focal
    px = lambda w: [round(flat(w)[0] * focal + CX, 1), round(flat(w)[1] * focal + CY, 1)]
    Lg = [LIGHT[0], LIGHT[1], LIGHT[2]]
    head = f"const float SZ={f(SZ)}, FOCAL={f(focal)}, CX={f(CX)}, CY={f(CY)}, TNEAR={f(D - radius - .2)}, TFAR={f(D + radius * 3)};\nconst vec3 CAM={v3(CAM)}, FW={v3(FW)}, RT={v3(RT)}, UP={v3(UP)};\nconst vec2 MID=vec2({f(mid[0])},{f(mid[2])}), EXT=vec2({f((hi[0]-lo[0])/2)},{f((hi[2]-lo[2])/2)});\n"
    code = head + "\n".join(model_code(n, F) for n, F in models.items())
    n = len(calls); arr = lambda t, name, items: f"const {t} {name}[{n}]={t}[{n}]({','.join(items)});\n"
    code += "\n" + arr("vec3", "IP", [v3(x[1]) for x in calls]) + arr("vec3", "IR", [f"vec3({x[2]},{x[3]},{x[4]})" for x in calls]) + arr("vec3", "IM", [v3(x[5]) for x in calls]) + arr("vec3", "IH", [v3(x[6]) for x in calls]) + arr("int", "IK", [str(x[0]) for x in calls])
    pick = "".join(f"if(k=={i}) r=m_{nm}(q); else " for i, nm in enumerate(models)) + ";"
    body = f""" for(int i=0;i<uN;i++){{ q=p-IP[i]; vec3 t=IR[i]; q=vec3(t.x*q.x-t.y*q.z, q.y, t.y*q.x+t.x*q.z)/t.z; bd=sdBox(q-IM[i],IH[i],0.)*t.z; if(bd<res.x){{ if(bd>{f(.34*SZ)}) res.x=bd; else {{ int k=IK[i]; {pick} r.x*=t.z; if(r.x<res.x) res=r; }} }} }}"""
    shader = SHADER.replace("//MODELS", code).replace("//SCENE", body).replace("//LIGHT", ",".join(f(a) for a in Lg))
    info = {"W": W, "H": H, "stands": px([mid[0], 0, mid[2]]), "object": [round(min(p[0] for p in P) * focal + CX), round(min(p[1] for p in P) * focal + CY), round(max(p[0] for p in P) * focal + CX), round(max(p[1] for p in P) * focal + CY)],
            "marks": {k: [px(c) for c in cs] for k, cs in obj.get("marks", {}).items()}}
    return {"W": W, "H": H, "n": n, "shader": shader, "samples": 4 if len(place) < 4 else 3}, info
