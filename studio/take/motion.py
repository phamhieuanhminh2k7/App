# Turns measured human movement (.bvh) and free animation libraries (.glb) into movements of a studio person: a Minecraft body with waist, elbows and knees.
#   python take/motion.py <folder with the files> <studio data>/motion [name ...]
# What is taken, from which file and second, stands in motions.txt beside this program. Nothing of the files is run.
import json, math, os, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30; NJ = 13
def qm(a, b): ax, ay, az, aw = np.moveaxis(np.asarray(a, float), -1, 0); bx, by, bz, bw = np.moveaxis(np.asarray(b, float), -1, 0); return np.stack([aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz], -1)
def qi(q): return np.asarray(q) * np.array([-1, -1, -1, 1.])
def qv(q, v): q = np.asarray(q, float); u = q[..., :3]; w = q[..., 3:]; v = np.broadcast_to(v, u.shape); t = 2 * np.cross(u, v); return v + w * t + np.cross(u, t)
def nz(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def axes(x, y, z):
    """turns whose axes are x y z (each T x 3)"""
    M = np.stack([x, y, z], -1); out = np.zeros((len(M), 4))
    for i, m in enumerate(M):
        t = np.trace(m)
        if t > 0: s = math.sqrt(t + 1) * 2; q = [(m[2, 1]-m[1, 2])/s, (m[0, 2]-m[2, 0])/s, (m[1, 0]-m[0, 1])/s, s/4]
        elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]: s = math.sqrt(1+m[0, 0]-m[1, 1]-m[2, 2])*2; q = [s/4, (m[0, 1]+m[1, 0])/s, (m[0, 2]+m[2, 0])/s, (m[2, 1]-m[1, 2])/s]
        elif m[1, 1] > m[2, 2]: s = math.sqrt(1+m[1, 1]-m[0, 0]-m[2, 2])*2; q = [(m[0, 1]+m[1, 0])/s, s/4, (m[1, 2]+m[2, 1])/s, (m[0, 2]-m[2, 0])/s]
        else: s = math.sqrt(1+m[2, 2]-m[0, 0]-m[1, 1])*2; q = [(m[0, 2]+m[2, 0])/s, (m[1, 2]+m[2, 1])/s, s/4, (m[1, 0]-m[0, 1])/s]
        out[i] = q
    return nz(out)
# ---- the files
_glb = {}
def glb(path, clip):
    if path not in _glb:
        b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; _glb[path] = (json.loads(b[20:20 + n]), b[28 + n:])
    j, B = _glb[path]; N = j["nodes"]; par = {c: i for i, x in enumerate(N) for c in x.get("children", [])}
    def acc(i): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; k = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]; return np.frombuffer(B, np.float32, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k).astype(float)
    A = next((a for a in j["animations"] if a["name"] == clip), None)
    if A is None: raise KeyError(f"{clip} is not in {path}")
    dur = max(acc(s["input"])[-1, 0] for s in A["samplers"]); T = np.arange(0, dur + 1e-6, 1 / FPS); L = {}
    for c in A["channels"]:
        s = A["samplers"][c["sampler"]]; t = acc(s["input"])[:, 0]; v = acc(s["output"]); p = c["target"]["path"]
        if s.get("interpolation") == "CUBICSPLINE": v = v[1::3]
        if p == "rotation":
            for i in range(1, len(v)):
                if v[i] @ v[i - 1] < 0: v[i] = -v[i]
        o = np.stack([np.interp(T, t, v[:, k]) for k in range(v.shape[1])], 1); L[(c["target"]["node"], p)] = nz(o) if p == "rotation" else o
    R, P, R0 = {}, {}, {}
    def go(i):
        if i in R: return
        x = N[i]; r0 = np.array(x.get("rotation") or [0, 0, 0, 1.]); r = L.get((i, "rotation"), np.tile(r0, (len(T), 1))); t = L.get((i, "translation"), np.tile(x.get("translation") or [0, 0, 0.], (len(T), 1)))
        if i in par: go(par[i]); R[i] = qm(R[par[i]], r); P[i] = P[par[i]] + qv(R[par[i]], t); R0[i] = qm(R0[par[i]], r0)
        else: R[i], P[i], R0[i] = r, t, r0
    for i in range(len(N)): go(i)
    names = {x.get("name"): i for i, x in enumerate(N)}; return {k: (P[i], R[i], R0[i]) for k, i in names.items()}, len(T)
_up = {}
def upright(path, S, f):
    """how the head is turned in the file's own straight pose"""
    if 'quaternius' not in path or f.endswith('A_TPose'): return S
    if path not in _up: T, _ = glb(path, 'A_TPose'); _up[path] = {k: v[1][0] for k, v in T.items()}
    return {k: (v[0], v[1], _up[path][k]) for k, v in S.items()}
def bvh(path, a=0, b=None):
    s = open(path, encoding="utf8", errors="replace").read(); h, m = s.split("MOTION", 1); J, stack, ch = [], [], 0; lines = [l.split() for l in h.splitlines()]
    for w in lines:
        if not w: continue
        if w[0] in ("ROOT", "JOINT"): J.append({"n": w[1], "p": stack[-1] if stack else -1, "o": [0, 0, 0], "c": []}); cur = len(J) - 1
        elif w[0] == "End": J.append({"n": J[cur]["n"] + "_end", "p": cur, "o": [0, 0, 0], "c": []}); cur = len(J) - 1
        elif w[0] == "{": stack.append(cur)
        elif w[0] == "}": stack.pop(); cur = stack[-1] if stack else 0
        elif w[0] == "OFFSET": J[cur]["o"] = [float(x) for x in w[1:4]]
        elif w[0] == "CHANNELS": J[cur]["c"] = [(ch + i, c) for i, c in enumerate(w[2:])]; ch += len(w) - 2
    L = [l for l in m.strip().splitlines() if l.strip()]; dt = float(next(l for l in L if l.startswith("Frame Time")).split(":")[1]); rows = L[next(i for i, l in enumerate(L) if l.startswith("Frame Time")) + 1:]
    i0 = int(a / dt); i1 = len(rows) if b is None else min(len(rows), int(b / dt) + 2); D = np.array([[float(x) for x in l.split()] for l in rows[i0:i1]]); T = np.arange(0, (len(D) - 1) * dt + 1e-6, 1 / FPS); idx = np.clip(np.round(T / dt).astype(int), 0, len(D) - 1); D = D[idx]; out, R, P = {}, [], []
    for i, x in enumerate(J):
        q = np.tile([0, 0, 0, 1.], (len(T), 1)); t = np.tile(np.array(x["o"], float), (len(T), 1))
        for c, n in x["c"]:
            if n.endswith("position"): t[:, "XYZ".index(n[0])] = D[:, c] + (x["o"]["XYZ".index(n[0])] if x["p"] >= 0 else 0)
            else: ax = np.zeros((len(T), 4)); an = np.radians(D[:, c]) / 2; ax[:, "XYZ".index(n[0])] = np.sin(an); ax[:, 3] = np.cos(an); q = qm(q, ax)
        if x["p"] < 0: R.append(q); P.append(t)
        else: R.append(qm(R[x["p"]], q)); P.append(P[x["p"]] + qv(R[x["p"]], t))
        out[x["n"]] = (P[i], R[i], np.array([0, 0, 0, 1.]))
    return out, len(T)
# ---- which joint is which
MAPS = [
    ("kaykit", dict(hips="hips", chest="chest", neck="head", head="head", sr="upperarm.r", er="lowerarm.r", wr="wrist.r", hr="handslot.r", sl="upperarm.l", el="lowerarm.l", wl="wrist.l", hl="handslot.l", tr="upperleg.r", kr="lowerleg.r", ar="foot.r", tl="upperleg.l", kl="lowerleg.l", al="foot.l")),
    ("quat1", dict(hips="DEF-hips", chest="DEF-spine.002", neck="DEF-neck", head="DEF-head", sr="DEF-upper_arm.R", er="DEF-forearm.R", wr="DEF-hand.R", sl="DEF-upper_arm.L", el="DEF-forearm.L", wl="DEF-hand.L", tr="DEF-thigh.R", kr="DEF-shin.R", ar="DEF-foot.R", tl="DEF-thigh.L", kl="DEF-shin.L", al="DEF-foot.L", i1="DEF-f_index.01.R", p1="DEF-f_pinky.01.R", i2="DEF-f_index.01.L", p2="DEF-f_pinky.01.L")),
    ("quat2", dict(hips="pelvis", chest="spine_02", neck="neck_01", head="Head", sr="upperarm_r", er="lowerarm_r", wr="hand_r", sl="upperarm_l", el="lowerarm_l", wl="hand_l", tr="thigh_r", kr="calf_r", ar="foot_r", tl="thigh_l", kl="calf_l", al="foot_l", i1="index_01_r", p1="pinky_01_r", i2="index_01_l", p2="pinky_01_l")),
    ("cmu", dict(hips="Hips", chest="Spine", neck="Neck", head="Head", sr="RightArm", er="RightForeArm", wr="RightHand", sl="LeftArm", el="LeftForeArm", wl="LeftHand", tr="RightUpLeg", kr="RightLeg", ar="RightFoot", tl="LeftUpLeg", kl="LeftLeg", al="LeftFoot")),
    ("style", dict(hips="Hips", chest="Chest2", neck="Neck", head="Head", sr="RightShoulder", er="RightElbow", wr="RightWrist", sl="LeftShoulder", el="LeftElbow", wl="LeftWrist", tr="RightHip", kr="RightKnee", ar="RightAnkle", tl="LeftHip", kl="LeftKnee", al="LeftAnkle")),
]
PIV = np.array([[0, 12, 0], [0, 17.5, 0], [0, 24, 0], [-5, 22, 0], [-6, 17.5, 0], [5, 22, 0], [6, 17.5, 0], [-2, 12, 0], [-2, 6, 0], [2, 12, 0], [2, 6, 0], [-6, 13, 0], [6, 13, 0]], float); UP = [-1, 0, 1, 1, 3, 1, 5, 0, 7, 0, 9, 4, 6]
CORNERS = {2: [(x, y, z) for x in (-4, 4) for y in (24, 32) for z in (-4, 4)], 1: [(x, 24, z) for x in (-4, 4) for z in (-2, 2)], 0: [(x, 12, z) for x in (-4, 4) for z in (-2, 2)], 4: [(x, 12, z) for x in (-8, -4) for z in (-2, 2)], 6: [(x, 12, z) for x in (4, 8) for z in (-2, 2)], 8: [(x, y, z) for x in (-4, 0) for y in (0, 6) for z in (-2, 2)], 10: [(x, y, z) for x in (0, 4) for y in (0, 6) for z in (-2, 2)]}
def body(S, n, jump=False, turn=None, stay=False, hold=True):
    """joints of the file -> places of the hips and 13 turns a picture"""
    M = next(m for _, m in MAPS if m["hips"] in S and m["er"] in S); g = lambda k: S[M[k]][0]
    up = np.array([0, 1., 0]); px = nz(g("tl") - g("tr")); mid = (g("tl") + g("tr")) / 2; spine = nz(g("chest") - mid); cx = nz(g("sl") - g("sr")); neck = nz((g("sl") + g("sr")) / 2 - g("chest"))
    f0 = np.cross(px, up); t0 = math.atan2(*(f0[:max(1, n // (1 if turn is None else n))].mean(0))[[0, 2]]) if turn is None else math.radians(turn); q0 = np.array([0, math.sin(-t0 / 2), 0, math.cos(-t0 / 2)]); rot = lambda v: qv(np.tile(q0, (len(v), 1)), v)
    px, spine, cx, neck = map(rot, (px, spine, cx, neck)); z = nz(np.cross(px, spine)); Rh = axes(nz(np.cross(spine, z)), spine, z); z2 = nz(np.cross(cx, neck)); y2 = nz(np.cross(z2, cx)); Rc = axes(cx, y2, z2)
    h = S[M["head"]]; Rk = qm(np.tile(q0, (n, 1)), qm(h[1], qi(h[2])))
    R = {0: Rh, 1: Rc, 2: Rk}
    if "ToSpine" in S or "LowerBack" in S: R[2] = qm(Rk, np.tile([math.sin(-.11), 0, 0, math.cos(.11)], (n, 1)))      # these people look a little down in their straight pose
    for s, a, b, e, side, leg in (("r", 3, 4, 11, "sr er wr", 0), ("l", 5, 6, 12, "sl el wl", 0), ("r", 7, 8, None, "tr kr ar", 1), ("l", 9, 10, None, "tl kl al", 1)):
        A, E, W = (rot(g(k)) for k in side.split()); u, f = nz(E - A), nz(W - E); base = (Rh if leg else Rc); bx = qv(base, np.array([1., 0, 0])); hinge = np.cross(u, f) * (1 if leg else -1); sn = np.linalg.norm(hinge, axis=1, keepdims=True); w = np.clip((sn - .08) / .25, 0, 1); w = w * w * (3 - 2 * w)
        x = nz(nz(hinge) * w + bx * (1 - w) + 1e-6); fl = (x * bx).sum(1, keepdims=True) < -.2; x = np.where(fl & (w < .6), bx, x); x = nz(x - u * (x * u).sum(1, keepdims=True)); R[a] = axes(x, -u, np.cross(x, -u)); x2 = nz(x - f * (x * f).sum(1, keepdims=True)); R[b] = axes(x2, -f, np.cross(x2, -f))
        if e:
            R[e] = R[b]
            if "h" + s in M: q = qm(np.tile(q0, (n, 1)), S[M["h" + s]][1]); az, ex = qv(q, np.array([0, 1., 0])), qv(q, np.array([-1., 0, 0])); 
            elif ("i1" if s == "r" else "i2") in M: i, p = (rot(g(k)) for k in (("i1", "p1") if s == "r" else ("i2", "p2"))); az = nz(i - p); ex = nz((i + p) / 2 - W)
            else: continue
            ex = nz(ex - az * (ex * az).sum(1, keepdims=True)); R[e] = axes(np.cross(-ex, az), -ex, az)
    floor = min(S[M["ar"]][0][:, 1].min(), S[M["al"]][0][:, 1].min()); legl = np.median(np.linalg.norm(g("tr") - g("kr"), axis=1) + np.linalg.norm(g("kr") - g("ar"), axis=1)); k = 10.6 / legl; H = rot(mid); H = (H - H[0] * [1, 0, 1]) * k
    T = {0: np.stack([H[:, 0], H[:, 1], H[:, 2]], 1)}
    for j in range(1, NJ): T[j] = T[UP[j]] + qv(R[UP[j]], PIV[j] - PIV[UP[j]])
    low = np.min([(T[j] + qv(R[j], np.array(c, float) - PIV[j]))[:, 1] for j, cs in CORNERS.items() for c in cs], 0)
    if jump: low = np.full(n, np.percentile(low, 8))
    else: pad = np.pad(low, 2, mode="edge"); low = np.minimum(low + .15, np.convolve(pad, np.ones(5) / 5, "valid"))
    for j in T: T[j] = T[j] - np.stack([0 * low, low, 0 * low], 1)
    feet = [(T[j] + qv(R[j], np.array(c, float) - PIV[j])) for j, c in ((8, (-2, 0, 0)), (10, (2, 0, 0)))]; d = np.zeros((n, 3 + NJ * 4)); d[:, :3] = T[0] - PIV[0]
    for j in range(NJ): d[:, 3 + j * 4:7 + j * 4] = R[j] if UP[j] < 0 else nz(qm(qi(R[UP[j]]), R[j]))
    return d, feet
def far(a, b): s = np.abs((a[:, None, 3:].reshape(len(a), 1, NJ, 4) * b[None, :, 3:].reshape(1, len(b), NJ, 4)).sum(-1)); return (1 - s[:, :, [0, 1, 3, 4, 5, 6, 7, 8, 9, 10]]).sum(-1)
def blend(a, b, t):
    o = a * (1 - t) + b * t
    for j in range(NJ):
        k = slice(3 + j * 4, 7 + j * 4); q = b[k] if a[k] @ b[k] >= 0 else -b[k]; v = a[k] * (1 - t) + q * t; o[k] = v / np.linalg.norm(v)
    return o
def blow(d):
    """the second the weapon's point gets furthest forward after its fastest moment"""
    R, T = {}, {}
    for j in range(NJ):
        q = d[:, 3 + j * 4:7 + j * 4]; u = UP[j]
        if u < 0: R[j], T[j] = q, d[:, :3] + PIV[0]
        else: R[j] = qm(R[u], q); T[j] = T[u] + qv(R[u], PIV[j] - PIV[u])
    tip = T[11] + qv(R[11], np.array([0, 0, 14.])); v = np.linalg.norm(np.diff(tip, axis=0), axis=1); m = int(v.argmax()); w = tip[m:m + 7, 2]; return round((m + int(w.argmax())) / FPS, 3)
def make(row, src):
    name, file, *o = row; o = dict(x.split("=", 1) if "=" in x else (x, "1") for x in o); a, b = (float(v) if v else None for v in o.get("cut", ":").split(":")); a = a or 0
    if "#" in file: f, clip = file.split("#"); S, n = glb(os.path.join(src, f), clip); S = upright(os.path.join(src, f), S, clip); i, j = int(a * FPS), n if b is None else min(n, int(b * FPS) + 1); S = {k: (v[0][i:j], v[1][i:j], v[2]) for k, v in S.items()}; n = j - i
    else: S, n = bvh(os.path.join(src, file), a, b)
    d, feet = body(S, n, "jump" in o, float(o["turn"]) if "turn" in o else None); speed = 0.0
    ahead = d[:, 2].copy(); go = (ahead[-1] - ahead[0]) / max(1, n - 1) * FPS
    if o.get("loop") == "1" and "#" not in file:                                         # finds the round that closes best, then takes away the way he goes in it
        if "go" in o.get("is", "").split(","):                                           # only where he really goes
            v = np.convolve(np.gradient(d[:, 2]), np.ones(9) / 9, "same"); w = np.where(v > .72 * np.percentile(v, 92))[0]; cuts = np.split(w, np.where(np.diff(w) > 1)[0] + 1); w = max(cuts, key=len); d = d[w[0]:w[-1] + 1].copy(); n = len(d)
        D_ = far(d, d); lo, hi = int(.55 * FPS), min(n - 2, int(float(o.get("most", 1.7)) * FPS)); by = np.array([np.mean(np.diagonal(D_, g)) if g < n else 9 for g in range(hi + 2)])
        low_ = [g for g in range(lo, hi + 1) if by[g] <= by[g - 1] and by[g] <= by[g + 1]] or [lo + int(by[lo:hi + 1].argmin())]; g = min(low_, key=lambda g: by[g] + .001 * g); _, i, j = min(((D_[i, i + k], i, i + k) for k in (g - 1, g, g + 1) for i in range(max(1, n - k))), key=lambda t: t[0])
        d = d[i:j + 1].copy(); n = len(d); feet = [f[i:j + 1] for f in feet]; ahead = d[:, 2].copy(); go = (ahead[-1] - ahead[0]) / (n - 1) * FPS; d[:, 2] -= np.linspace(ahead[0], ahead[-1], n); d[:, 0] -= np.linspace(d[0, 0], d[-1, 0], n); speed = go if abs(go) > 3 else 0.0; d[:, 2] -= d[:, 2].mean(); d[:, 0] -= d[:, 0].mean()
    elif "loop" in o and abs(go) > 4 and "#" in file: speed = go; d[:, 2] -= np.linspace(ahead[0], ahead[-1], n); d[:, 0] -= np.linspace(d[0, 0], d[-1, 0], n)
    elif "loop" in o and "#" not in file: d[:, 2] -= np.linspace(ahead[0], ahead[-1], n); d[:, 0] -= np.linspace(d[0, 0], d[-1, 0], n); q = d[:, [0, 2]]; d[:, [0, 2]] = np.clip(q - q.mean(0), -2.5, 2.5)
    elif "loop" in o:                                                                    # walks on the spot: how fast the foot that carries him goes back
        v = [];
        for f in feet: vv = np.diff(f[:, 2]) * FPS; lowf = f[:-1, 1] < np.percentile(f[:, 1], 35) + .2; v += list(-vv[lowf & (vv < -4)])
        speed = float(np.median(v)) if len(v) > 3 else 0.0
    if o.get("loop", "0") != "0":
        w = min(6, n // 4)
        for i in range(w): t = (i + 1) / (w + 1); d[n - w + i] = blend(d[n - w + i], d[0], t * t * (3 - 2 * t))
        d[-1] = d[0]
    else: d[:, 0] -= d[0, 0]; d[:, 2] -= d[0, 2]
    if "stay" in o: d[:, 0] *= 0; d[:, 2] *= .0
    key = float(o["key"]) if "key" in o else 0.0
    if "hit" in o: key = blow(d)
    return d.astype(np.float32), {"name": name, "n": n, "dur": round((n - 1) / FPS, 3), "loop": "loop" in o, "speed": round(speed * .05859375 * 1.0, 3), "key": key, "tags": o.get("is", "").split(",") if o.get("is") else [], "hold": o.get("hold", ""), "from": file}
if __name__ == "__main__":
    src, out, *only = sys.argv[1:]; os.makedirs(out, exist_ok=True); rows = [[w.strip() for w in l.split("|")] for l in open(os.path.join(HERE, "motions.txt"), encoding="utf8") if l.strip() and not l.startswith("#")]; idx, blob, at = [], [], 0
    for r in rows:
        if only and r[0] not in only: continue
        try: d, i = make(r, src)
        except Exception as e: print("NOT MADE", r[0], type(e).__name__, e); continue
        i["at"] = at; at += d.size; blob.append(d.ravel()); idx.append(i)
        if only: print(i)
    np.concatenate(blob).tofile(os.path.join(out, "motion.bin")); json.dump(idx, open(os.path.join(out, "motion.json"), "w"), indent=0); print(len(idx), "movements,", round(at * 4 / 1e6, 1), "MB")
