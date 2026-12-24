# Simple forms in Blender, all in the one clay. z is up, the viewer stands at -y, a grown person is 1.75 high.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
APP = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
TOOLS = os.environ.get("BLENDER_TOOLS") or os.path.join(os.path.expanduser("~"), "raw-work", "tools")
FIGURES, MODELS = os.path.join(TOOLS, "figures"), os.path.join(TOOLS, "models")
BLUE = (44, 84, 170)
MATS = {}
def reset(): MATS.clear()
def lin(c): return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
def principled(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = .82; b.inputs["Specular IOR Level"].default_value = .22
    return m, b
def clay(tone=.72):
    """tone: grey as it looks, 0..1; or "blue" """
    if tone in MATS: return MATS[tone]
    m, b = principled(f"clay {tone}")
    rgb = [lin(c / 255) for c in BLUE] if tone == "blue" else [lin(tone) * .985, lin(tone) * .99, lin(tone)]
    b.inputs["Base Color"].default_value = (*rgb, 1); MATS[tone] = m; return m
def textured(img, lo, hi, alpha=False):
    """clay whose grey follows the lightness of a picture, pressed between lo and hi: folds, collars and dials stay readable"""
    m, b = principled("clay textured"); N = m.node_tree.nodes; L = m.node_tree.links
    t = N.new("ShaderNodeTexImage"); t.image = img
    bw = N.new("ShaderNodeRGBToBW"); L.new(t.outputs["Color"], bw.inputs["Color"])
    r = N.new("ShaderNodeMapRange"); L.new(bw.outputs["Val"], r.inputs["Value"])
    r.inputs["From Min"].default_value = 0; r.inputs["From Max"].default_value = .55; r.inputs["To Min"].default_value = lin(lo); r.inputs["To Max"].default_value = lin(hi)
    cc = N.new("ShaderNodeCombineColor")
    for i in range(3): L.new(r.outputs["Result"], cc.inputs[i])
    L.new(cc.outputs["Color"], b.inputs["Base Color"])
    if alpha: L.new(t.outputs["Alpha"], b.inputs["Alpha"])
    return m
def picture(path):
    """the picture as it is, not lit: what a screen shows"""
    m = bpy.data.materials.new("screen"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.clear()
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.abspath(path)); e = N.new("ShaderNodeEmission"); o = N.new("ShaderNodeOutputMaterial")
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs["A"].default_value = (.79, .80, .82, 1); L.new(t.outputs["Alpha"], mix.inputs["Factor"]); L.new(t.outputs["Color"], mix.inputs["B"]); L.new(mix.outputs["Result"], e.inputs["Color"]); L.new(e.outputs[0], o.inputs["Surface"]); return m, t.image

def link(o):
    bpy.context.scene.collection.objects.link(o); return o
def obj(name, bm, tone=.72, at=(0, 0, 0), rot=(0, 0, 0), bevel=0, smooth=True, sub=0, angle=35):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(clay(tone))
    o = link(bpy.data.objects.new(name, me)); o.location = at; o.rotation_euler = [math.radians(a) for a in rot]
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 4; b.limit_method = "ANGLE"; b.angle_limit = math.radians(40); b.harden_normals = False
    if sub: s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = sub
    if smooth:
        for p in me.polygons: p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(angle))
    return o
def box(size, at, tone=.72, r=.02, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    return obj("box", bm, tone, at, rot, bevel=min(r, min(size) * .48), angle=60)
def cyl(r, h, at, tone=.72, bevel=.01, rot=(0, 0, 0), r2=None, seg=64):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    return obj("cyl", bm, tone, at, rot, bevel=min(bevel, h * .45))
def ball(r, at, tone=.72, scale=(1, 1, 1)):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=r); bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    return obj("ball", bm, tone, at, angle=80)
def lathe(profile, at=(0, 0, 0), tone=.72, seg=96, rot=(0, 0, 0), angle=35):
    """profile: (radius, height) from the bottom up, turned about the upright axis"""
    bm = bmesh.new(); V = [[bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)] for r, z in profile]
    for a, b in zip(V, V[1:]):
        for i in range(seg): bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj("lathe", bm, tone, at, rot, angle=angle)
def tube(points, r, tone=.72, smooth=True, radii=None):
    cu = bpy.data.curves.new("tube", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 8; cu.use_fill_caps = True; cu.resolution_u = 24
    s = cu.splines.new("BEZIER" if smooth else "POLY")
    if smooth:
        s.bezier_points.add(len(points) - 1)
        for i, (p, q) in enumerate(zip(s.bezier_points, points)): p.co = q; p.handle_left_type = p.handle_right_type = "AUTO"; p.radius = radii[i] if radii else 1
    else:
        s.points.add(len(points) - 1)
        for p, q in zip(s.points, points): p.co = (*q, 1)
    cu.materials.append(clay(tone)); return link(bpy.data.objects.new("tube", cu))
def prism(outline, depth, at=(0, 0, 0), tone=.72, bevel=.02, rot=(0, 0, 0)):
    """outline: (x, z) points seen from the front; pushed `depth` back"""
    bm = bmesh.new(); a = [bm.verts.new((x, -depth / 2, z)) for x, z in outline]; b = [bm.verts.new((x, depth / 2, z)) for x, z in outline]; n = len(a)
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj("prism", bm, tone, at, rot, bevel=bevel, angle=60)
FONT = os.path.join(APP, "resources", "files", "fonts", "anton")
def words(text, size, at, tone=.3, width=None, rot=(90, 0, 0), depth=.004):
    cu = bpy.data.curves.new("words", "FONT"); cu.body = text; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = depth
    f = [n for n in os.listdir(FONT) if n.lower().endswith(".ttf")][0]; cu.font = bpy.data.fonts.load(os.path.join(FONT, f))
    cu.materials.append(clay(tone)); o = link(bpy.data.objects.new("words", cu)); o.location = at; o.rotation_euler = [math.radians(a) for a in rot]
    if width:
        bpy.context.view_layer.update(); w = o.dimensions.x
        if w > width: o.scale = [width / w] * 3
    return o
def screen(cx, y, cz, w, h, pic=None, tone=.90):
    """a flat screen facing the viewer; pic: a picture file laid on it, cropped to fill. -> its four corners"""
    q = [(cx - w / 2, y, cz + h / 2), (cx + w / 2, y, cz + h / 2), (cx + w / 2, y, cz - h / 2), (cx - w / 2, y, cz - h / 2)]
    bm = bmesh.new(); V = [bm.verts.new(p) for p in q]; f = bm.faces.new(V[::-1]); uv = bm.loops.layers.uv.new()
    mat = None
    if pic:
        mat, img = picture(pic); iw, ih = img.size; a = (iw / ih) / (w / h); du, dv = (min(1, 1 / a), min(1, a))
        at = {0: (0, 1), 1: (1, 1), 2: (1, 0), 3: (0, 0)}
        for l in f.loops: u, v = at[V.index(l.vert)]; l[uv].uv = (.5 + (u - .5) * du, .5 + (v - .5) * dv)
    o = obj("screen", bm, tone, smooth=False)
    if mat: o.data.materials[0] = mat
    return q

# ---------- the figures made by people.py ----------
def load_figure(name, low=False):
    """-> a mesh, in clay"""
    want = "figure_low" if low else "figure"
    with bpy.data.libraries.load(os.path.join(FIGURES, name + ".blend"), link=False) as (src, dst): dst.meshes = [want]
    me = dst.meshes[0]
    for i, m in enumerate(me.materials):
        kind = m.get("kind", "Body"); img = bpy.data.images.get(m.get("image", "")) if m.get("image") else None
        if img is None and m.use_nodes: img = next((n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE"), None)
        if kind == "Body": me.materials[i] = clay(.76)
        elif kind == "Clothes" and img: me.materials[i] = textured(img, .50, .78)
        elif kind == "Hair" and img: me.materials[i] = textured(img, .36, .56, alpha=True)
        elif kind in ("Eyebrows", "Eyelashes") and img: me.materials[i] = textured(img, .30, .45, alpha=True)
        elif kind == "Eyes" and img: me.materials[i] = textured(img, .40, .86)
        else: me.materials[i] = clay(.6)
    return me
def figure(name, at=(0, 0, 0), turn=0, s=1.0, low=False, me=None):
    o = link(bpy.data.objects.new(name, me or load_figure(name, low))); o.location = at; o.rotation_euler = (0, 0, math.radians(turn)); o.scale = (s, s, s); return o

# ---------- a downloaded model, re-dressed ----------
def see_through():
    m, b = principled("glass"); b.inputs["Base Color"].default_value = (.8, .82, .86, 1); b.inputs["Alpha"].default_value = .14; b.inputs["Roughness"].default_value = .25; return m
def model(name, height=None, turn=0, at=(0, 0, 0), tones=(.52, .84), keep_picture=True, clear=()):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS, name, name + ".gltf"))
    new = [o for o in bpy.data.objects if o not in before]; done = {}
    for o in [o for o in new if o.type == "MESH"]:
        for i, m in enumerate(o.data.materials):
            if m.name not in done:
                img = None
                b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                if b and b.inputs["Base Color"].is_linked and keep_picture:
                    n = b.inputs["Base Color"].links[0].from_node
                    while n.type != "TEX_IMAGE" and any(s.is_linked for s in n.inputs): n = next(s for s in n.inputs if s.is_linked).links[0].from_node
                    if n.type == "TEX_IMAGE": img = n.image
                done[m.name] = see_through() if any(c in m.name.lower() for c in clear) else textured(img, *tones) if img else clay(.72)
            o.data.materials[i] = done[m.name]
    bpy.context.view_layer.update()
    root = link(bpy.data.objects.new("root " + name, None))
    for o in new:
        if o.parent is None: o.parent = root
    bpy.context.view_layer.update()
    def bounds():
        pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
        return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]
    lo, hi = bounds()
    if height: root.scale = [height / (hi[2] - lo[2])] * 3
    root.rotation_euler = (0, 0, math.radians(turn)); bpy.context.view_layer.update()
    lo, hi = bounds()
    root.location = (at[0] - (lo[0] + hi[0]) / 2, at[1] - (lo[1] + hi[1]) / 2, at[2] - lo[2]); bpy.context.view_layer.update()
    return new
