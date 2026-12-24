# Builds the figures once, inside Blender:  blender -b --factory-startup -t 6 -P people.py -- <figures folder> [name ...]
# MPFB (MakeHuman, core assets CC0) makes the body and clothes; each figure is posed, joined into one mesh and saved as a .blend of its own.
import bpy, sys, os, math
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index("--") + 1:]; OUT = argv[0]; ONLY = argv[1:]
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.locationservice import LocationService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
DATA = LocationService.get_user_data()
def asset(kind, name): return os.path.join(DATA, kind, name, name + ".mhclo")

# name: (gender 1=man, age, weight, clothes, hair, eyebrows)
WHO = {
 "man":        (1.0, .52, .50, ["male_elegantsuit01", "shoes01"], "short02", "eyebrow001"),
 "man-casual": (1.0, .45, .52, ["male_casualsuit03", "shoes03"], "short04", "eyebrow003"),
 "man-older":  (1.0, .80, .62, ["male_worksuit01", "shoes04"], "short01", "eyebrow005"),
 "woman":      (0.0, .50, .46, ["female_elegantsuit01", "shoes02"], "long01", "eyebrow002"),
 "woman-casual": (0.0, .42, .48, ["female_sportsuit01", "shoes02"], "ponytail01", "eyebrow004"),
}
# pose: for each side the direction of the upper arm and of the forearm (x out to that side, y toward the back, z up)
DOWN = ((.20, 0, -1), (.10, -.12, -1))
POSES = {
 "stand": {"l": DOWN, "r": DOWN},
 "point": {"l": DOWN, "r": ((.55, -.55, -.35), (.45, -.85, .20))},
 "wave":  {"l": DOWN, "r": ((.85, -.05, -.15), (.15, -.15, 1))},
 "hips":  {"l": ((.62, .18, -.75), (-.55, -.20, -.80)), "r": ((.62, .18, -.75), (-.55, -.20, -.80))},
}

def aim(arm, name, direction):
    """turns one pose bone so that it points this way (armature space)"""
    bpy.context.view_layer.update()
    pb = arm.pose.bones[name]; now = (pb.tail - pb.head).normalized()
    q = now.rotation_difference(Vector(direction).normalized())
    head = pb.head.copy()
    pb.matrix = Matrix.Translation(head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-head) @ pb.matrix

def image_of(mat):
    if not mat or not mat.use_nodes: return None
    for n in mat.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image and "normal" not in n.image.name.lower(): return n.image
    return None

def make(who, pose):
    bpy.ops.wm.read_homefile(use_empty=True)
    bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
    gender, age, weight, clothes, hair, brows = WHO[who]
    macro = TargetService.get_default_macro_info_dict()
    macro.update(gender=gender, age=age, weight=weight, muscle=.55, proportions=.75, height=.5)
    body = HumanService.create_human(macro_detail_dict=macro)
    arm = HumanService.add_builtin_rig(body, "game_engine")
    kinds = {}
    def add(mhclo, kind):
        o = HumanService.add_mhclo_asset(mhclo, body, asset_type=kind, subdiv_levels=0, material_type="MAKESKIN"); kinds[o.name] = kind; return o
    for c in clothes: add(asset("clothes", c), "Clothes")
    add(asset("hair", hair), "Hair"); add(asset("eyebrows", brows), "Eyebrows")
    add(asset("eyelashes", "eyelashes02"), "Eyelashes"); add(os.path.join(DATA, "eyes", "low-poly", "low-poly.mhclo"), "Eyes")
    bpy.context.view_layer.objects.active = arm
    for side, s in (("l", 1), ("r", -1)):
        up, fore = POSES[pose][side]
        aim(arm, "upperarm_" + side, (up[0] * s, up[1], up[2])); aim(arm, "lowerarm_" + side, (fore[0] * s, fore[1], fore[2]))
        aim(arm, "hand_" + side, (fore[0] * s * .9, fore[1], fore[2]))
    for side, s in (("l", 1), ("r", -1)):
        aim(arm, "thigh_" + side, (.035 * s, -.01, -1)); aim(arm, "calf_" + side, (.02 * s, .025, -1)); aim(arm, "foot_" + side, (.18 * s, -1, -.55))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    parts = []
    for o in [x for x in bpy.data.objects if x.type == "MESH"]:
        kind = kinds.get(o.name, "Body")
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me.transform(o.matrix_world)
        old = me.materials[0] if me.materials else None
        img = None if kind == "Body" else image_of(old)
        m = bpy.data.materials.new(f"{kind}")
        m["kind"] = kind
        if img: img.pack(); m["image"] = img.name; m.use_fake_user = True; m.use_nodes = True; t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = img
        me.materials.clear(); me.materials.append(m)
        for p in me.polygons: p.material_index = 0; p.use_smooth = True
        if me.uv_layers: me.uv_layers[0].name = "UVMap"
        n = bpy.data.objects.new(kind, me); bpy.context.scene.collection.objects.link(n); parts.append(n)
    for o in [x for x in bpy.data.objects if x not in parts]: bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join()
    fig = parts[0]; fig.name = fig.data.name = "figure"
    zs = [v.co.z for v in fig.data.vertices]; fig.data.transform(Matrix.Translation((0, 0, -min(zs))))
    low = fig.copy(); low.data = fig.data.copy(); low.name = low.data.name = "figure_low"; bpy.context.scene.collection.objects.link(low)
    d = low.modifiers.new("d", "DECIMATE"); d.ratio = .14
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(low.evaluated_get(bpy.context.evaluated_depsgraph_get())); low.modifiers.clear(); old = low.data; low.data = me; bpy.data.meshes.remove(old); me.name = "figure_low"
    path = os.path.join(OUT, f"{who}-{pose}.blend")
    bpy.data.libraries.write(path, {fig, low}, fake_user=True, compress=True)
    print("FIGURE", who, pose, len(fig.data.vertices), "low", len(low.data.vertices), "height", round(max(zs) - min(zs), 2), flush=True)

os.makedirs(OUT, exist_ok=True)
NEED = [("man", "stand"), ("man", "point"), ("man", "wave"), ("man-casual", "stand"), ("man-casual", "hips"), ("man-older", "stand"), ("woman", "stand"), ("woman", "point"), ("woman-casual", "stand"), ("woman-casual", "wave")]
for who, pose in NEED:
    if not ONLY or who in ONLY or f"{who}-{pose}" in ONLY: make(who, pose)
