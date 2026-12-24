# Inside Blender: draws jobs.   blender ... -P studio.py -- jobs.json      jobs.json = [{thing, settings, yaw, pitch, size, out}, ...]
# One look for everything: matte grey clay, a soft sun from above and the left of the camera, soft shadow, see-through ground.
import bpy, sys, os, json, math, time
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kit, things
jobs = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))

def studio(samples):
    bpy.ops.wm.read_homefile(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("HIP", "OPTIX", "CUDA"):
        try: p.compute_device_type = kind; break
        except TypeError: pass
    p.get_devices()
    for d in p.devices: d.use = d.type != "CPU"
    sc.cycles.device = "GPU" if any(d.use for d in p.devices) else "CPU"
    sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.denoising_use_gpu = True
    sc.cycles.max_bounces = 4; sc.render.threads_mode = "FIXED"; sc.render.threads = 6
    sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (.82, .84, .88, 1); bg.inputs["Strength"].default_value = .62
    return sc

def clean(path):
    """the ground: its faint haze is taken away and the shadow fades out before the picture's edge"""
    import numpy as np
    img = bpy.data.images.load(path); W, H = img.size; a = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(H, W, 4)
    ground = a[..., :3].max(axis=2) < .03; al = a[..., 3]
    t = .045; soft = np.clip((al - t) / (1 - t), 0, 1)
    y, x = np.mgrid[0:H, 0:W]; m = .09 * max(W, H)
    edge = np.clip(np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y)) / m, 0, 1); edge = edge * edge * (3 - 2 * edge)
    a[..., 3] = np.where(ground, soft * edge * .92, al); a[..., :3][ground] = 0
    img.pixels.foreach_set(a.ravel()); img.filepath_raw = path; img.file_format = "PNG"; img.save(); bpy.data.images.remove(img)

def draw(job):
    t0 = time.time()
    sc = studio(job.get("samples", 48))
    kit.reset()
    marks = things.build(job["thing"], job.get("settings") or {}) or {}
    bpy.context.view_layer.update()
    objs = [o for o in sc.collection.all_objects if o.type in ("MESH", "FONT", "CURVE")]
    pts = [o.matrix_world @ Vector(c) for o in objs if not o.get("cut") for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    mid = (lo + hi) / 2; radius = (hi - lo).length / 2
    yaw, pitch = math.radians(job["yaw"]), math.radians(job["pitch"])
    back = Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
    fov = math.radians(16); dist = radius / math.sin(fov / 2)
    cam = bpy.data.cameras.new("c"); c = bpy.data.objects.new("c", cam); sc.collection.objects.link(c); sc.camera = c
    c.location = mid + back * dist; c.rotation_euler = (-back).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    inv = c.matrix_world.inverted()
    def flat(w): q = inv @ Vector(w); return q.x / -q.z, q.y / -q.z
    # the sun stands left of the camera and above, so every view is lit alike
    az = yaw - math.radians(48); el = math.radians(46)
    L = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    sun = bpy.data.lights.new("s", "SUN"); sun.energy = 2.3; sun.angle = math.radians(38); s = bpy.data.objects.new("s", sun); sc.collection.objects.link(s)
    s.rotation_euler = L.to_track_quat("Z", "Y").to_euler()
    size = max(hi - lo)
    bpy.ops.mesh.primitive_plane_add(size=size * 14 + 6, location=(mid.x, mid.y, -.001)); floor = bpy.context.object; floor.is_shadow_catcher = True
    # the frame: the object plus the near part of its shadow
    reach = min(hi.z, max(hi.x - lo.x, hi.y - lo.y, .6)) * .45
    ground = [Vector((x, y, 0)) for x in (lo.x, hi.x) for y in (lo.y, hi.y)]
    ground += [g - Vector((L.x, L.y, 0)).normalized() * reach for g in ground]
    Q = [flat(p) for p in pts] + [flat(g) for g in ground]
    x0 = min(q[0] for q in Q); x1 = max(q[0] for q in Q); y0 = min(q[1] for q in Q); y1 = max(q[1] for q in Q)
    m = .07 * max(x1 - x0, y1 - y0); x0 -= m; x1 += m; y0 -= m; y1 += m
    big = max(x1 - x0, y1 - y0); longest = job.get("size", 1024)
    W = int(round((x1 - x0) / big * longest / 2) * 2); H = int(round((y1 - y0) / big * longest / 2) * 2)
    sc.render.resolution_x, sc.render.resolution_y = W, H
    cam.sensor_fit = "AUTO"; cam.sensor_width = 36; cam.lens = 36 / big
    cam.shift_x = (x0 + x1) / 2 / big; cam.shift_y = (y0 + y1) / 2 / big
    focal = longest / big
    px = lambda w: [round((flat(w)[0] - x0) * focal, 1), round((y1 - flat(w)[1]) * focal, 1)]
    sc.render.filepath = job["out"]; bpy.ops.render.render(write_still=True)
    clean(job["out"])
    P = [px(p) for p in pts]
    info = {"W": W, "H": H, "stands": px((mid.x, mid.y, 0)), "object": [round(min(p[0] for p in P)), round(min(p[1] for p in P)), round(max(p[0] for p in P)), round(max(p[1] for p in P))],
            "marks": {k: [px(q) for q in v] for k, v in marks.items()}, "yaw": job["yaw"], "pitch": job["pitch"], "seconds": round(time.time() - t0, 2), "device": sc.cycles.device}
    with open(os.path.splitext(job["out"])[0] + ".json", "w", encoding="utf-8") as h: json.dump(info, h)
    print("DONE", job["thing"], job["out"], info["seconds"], info["device"], flush=True)

for job in jobs: draw(job)
