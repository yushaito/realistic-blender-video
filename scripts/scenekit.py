"""scenekit: Blender helpers for scene.py (in scene.py: K = ctx.kit). Everything is plain bpy, change it freely."""
import bpy, math, os, random
from mathutils import Vector, Matrix

# ---------------- render set-up
def gpu(sc, want="auto"):
    p = bpy.context.preferences.addons["cycles"].preferences
    for t in (["OPTIX", "CUDA", "METAL", "HIP", "ONEAPI"] if want == "auto" else [want]):
        if t == "CPU": break
        try:
            p.compute_device_type = t; p.get_devices(); on = [d for d in p.devices if d.type == t]
        except TypeError: continue
        if on:
            for d in p.devices: d.use = d.type == t
            sc.cycles.device = "GPU"; print("DEVICE", t, [d.name for d in on]); return
    sc.cycles.device = "CPU"; print("DEVICE CPU")

def setup(sc, c, mode, samples=None, width=None):
    r = sc.render; w = width or (c["width"] if mode == "final" else c.get("preview_width", 640))
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, round(w * c["height"] / c["width"] / 2) * 2, 100
    r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "8"
    sc.view_settings.view_transform = c.get("view_transform", "AgX"); sc.view_settings.look = c.get("look", "AgX - Medium High Contrast") if c.get("view_transform", "AgX") == "AgX" else "None"
    if mode == "clay": r.engine = "BLENDER_WORKBENCH"; return
    r.engine = "CYCLES"; gpu(sc, c.get("device", "auto")); y = sc.cycles; y.samples = samples if isinstance(samples, int) else c["samples"][mode]
    y.use_denoising = True; y.seed = 0; y.use_animated_seed = False; y.volume_bounces = c.get("volume_bounces", 4); y.transparent_max_bounces = 32; r.use_persistent_data = True

def fix_seeds(sc):
    n = 0
    for o in sc.objects:
        for m in o.modifiers:
            if m.type == "PARTICLE_SYSTEM": m.particle_system.seed = 100 + n; n += 1

def clay(sc):
    """grey shapes only: judge framing, size, pose and timing; hides everything whose role starts with cloud, fx or haze"""
    sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "SINGLE"; sh.single_color = (.6, .6, .6); sh.show_cavity = True; sc.view_settings.look = "None"; sc.view_settings.view_transform = "Standard"
    for o in sc.objects:
        if str(o.get("role", "")).startswith(("cloud", "fx", "haze")): o.hide_render = True

def rekey(sc, o, frames, shutter):
    """Bake the true world path at shutter open / middle / close. Without this, parents and constraints are blended wrongly
    between frames and fast objects smear or vanish in the motion blur."""
    if o.animation_data is None and o.parent is None and not o.constraints: return
    ts = sorted({round(f + k * shutter / 2, 4) for f in frames for k in (-1, 0, 1)}); mw = {}
    for t in ts: sc.frame_set(math.floor(t), subframe=t - math.floor(t)); mw[t] = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.copy()
    if o.animation_data: o.animation_data_clear()
    for q in list(o.constraints): o.constraints.remove(q)
    o.parent = None; o.rotation_mode = "QUATERNION"; last = None
    for t in ts:
        l, q, s = mw[t].decompose()
        if last and last.dot(q) < 0: q.negate()
        last = q.copy(); o.location, o.rotation_quaternion, o.scale = l, q, s
        for p in ("location", "rotation_quaternion", "scale"): o.keyframe_insert(p, frame=t)
    straight(o)

def masks(sc, out, f, name):
    """white-on-black picture per role (out/fNNNN_<role>.png)"""
    roles = sorted({o["role"] for o in sc.objects if o.get("role") and o.type == "MESH"}); r = sc.render; sh = sc.display.shading; os.makedirs(out, exist_ok=True)
    keep = (r.engine, r.use_motion_blur, r.filepath, sc.view_settings.view_transform, sh.light, sh.color_type, tuple(sc.world.color) if sc.world else None, sc.view_settings.look); col = {o: tuple(o.color) for o in sc.objects}
    if sc.world: sc.world.color = (0, 0, 0)
    r.engine = "BLENDER_WORKBENCH"; r.use_motion_blur = False; sc.view_settings.look = "None"; sc.view_settings.view_transform = "Standard"; sh.light = "FLAT"; sh.color_type = "OBJECT"
    for ro in roles:
        for o in sc.objects: o.color = (1, 1, 1, 1) if o.get("role") == ro else (0, 0, 0, 1)
        r.filepath = os.path.join(out, name(f).replace(".png", "_%s.png" % ro)); bpy.ops.render.render(write_still=True)
    r.engine, r.use_motion_blur, r.filepath, sc.view_settings.view_transform, sh.light, sh.color_type = keep[:6]; sc.view_settings.look = keep[7]
    if sc.world: sc.world.color = keep[6]
    for o, v in col.items(): o.color = v

# ---------------- building blocks
def add(o, sc=None): (sc or bpy.context.scene).collection.objects.link(o); return o

def camera(sc, loc, look_at, lens=35, fstop=None, focus=None):
    d = bpy.data.cameras.new("Cam"); o = add(bpy.data.objects.new("Cam", d), sc); sc.camera = o; d.lens = lens; d.clip_end = 1e5; aim(o, loc, look_at)
    if fstop: d.dof.use_dof = True; d.dof.aperture_fstop = fstop; d.dof.focus_distance = focus or (Vector(look_at) - Vector(loc)).length
    return o

def aim(o, loc, look_at, roll=0):
    o.location = loc; o.rotation_mode = "QUATERNION"; q = (Vector(look_at) - Vector(loc)).to_track_quat("-Z", "Y") @ Matrix.Rotation(math.radians(roll), 3, "Z").to_quaternion()
    if o.rotation_quaternion.dot(q) < 0: q.negate()
    o.rotation_quaternion = q

def curves(o):
    """animation curves of an object, in old and new Blender versions"""
    a = o.animation_data and o.animation_data.action
    if not a: return []
    return list(a.fcurves) if hasattr(a, "fcurves") else [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]

def straight(o, f=None):
    """straight lines from the keys at frame f (or from all keys). Must be set on the keys: the preference is ignored when a script inserts them"""
    for c in curves(o):
        k = c.keyframe_points
        if f is None: k.foreach_set("interpolation", [1] * len(k)); c.update(); continue
        for i in range(len(k) - 1, -1, -1):
            if abs(k[i].co[0] - f) < 1e-3: k[i].interpolation = "LINEAR"
            if k[i].co[0] <= f: break

def key(o, f, *paths):
    """key every frame, straight lines between keys: curved ones brake at the first and last key, and that frame gets a wrong motion blur"""
    paths = paths or ("location", "rotation_quaternion")
    for p in paths: o.keyframe_insert(p, frame=f)
    straight(o, f)

def shake(cam, frames, deg=.12, hz=2.2, fps=30, seed=1):
    """hand-held feel: smooth rotation noise on top of a camera path that is already keyed on every frame"""
    from mathutils import noise
    sc = bpy.context.scene; base = {}
    for f in frames: sc.frame_set(f); base[f] = cam.rotation_quaternion.copy()
    for f in frames:
        t = f / fps * hz; e = [math.radians(deg) * noise.noise(Vector((t + 17 * k, seed * 3.7, k))) * 2 for k in range(3)]
        cam.rotation_quaternion = base[f] @ Matrix.Rotation(e[0], 3, "X").to_quaternion() @ Matrix.Rotation(e[1], 3, "Y").to_quaternion() @ Matrix.Rotation(e[2], 3, "Z").to_quaternion(); key(cam, f, "rotation_quaternion")

def sun(sc, from_dir, strength=4, angle=.53, color=(1, .95, .88)):
    d = bpy.data.lights.new("Sun", "SUN"); d.energy, d.angle, d.color = strength, math.radians(angle), color; o = add(bpy.data.objects.new("Sun", d), sc); o.rotation_euler = Vector(from_dir).to_track_quat("Z", "Y").to_euler(); return o

def area(sc, loc, look_at, size, watts, color=(1, 1, 1)):
    d = bpy.data.lights.new("Area", "AREA"); d.size, d.energy, d.color = size, watts, color; o = add(bpy.data.objects.new("Area", d), sc); aim(o, loc, look_at); return o

def sky(sc, top=(.10, .20, .36), horizon=(.55, .66, .75), ground=(.10, .11, .12), strength=1, hdri=None, turn=0):
    """gradient sky, or an HDRI file (a real sky photo lights a scene far better than any gradient); turn = degrees counterclockwise seen from above"""
    w = sc.world = bpy.data.worlds.new("World"); w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; n.clear(); out = n.new("ShaderNodeOutputWorld"); bg = n.new("ShaderNodeBackground"); bg.inputs[1].default_value = strength; l.new(bg.outputs[0], out.inputs[0])
    if hdri: e = n.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(hdri, check_existing=True); e.interpolation = "Cubic"; c = n.new("ShaderNodeTexCoord"); m = n.new("ShaderNodeMapping"); m.inputs["Rotation"].default_value[2] = -math.radians(turn); l.new(c.outputs["Generated"], m.inputs[0]); l.new(m.outputs[0], e.inputs[0]); l.new(e.outputs[0], bg.inputs[0]); return w
    g = n.new("ShaderNodeTexCoord"); s = n.new("ShaderNodeSeparateXYZ"); m = n.new("ShaderNodeMapRange"); m.inputs[1].default_value = -1; r = n.new("ShaderNodeValToRGB"); l.new(g.outputs["Generated"], s.inputs[0]); l.new(s.outputs[2], m.inputs[0]); l.new(m.outputs[0], r.inputs[0]); l.new(r.outputs[0], bg.inputs[0])
    e = r.color_ramp.elements; e[0].position, e[0].color = .485, (*ground, 1); e[1].position, e[1].color = .505, (*horizon, 1); t = e.new(.8); t.color = (*top, 1); return w

def paint(name, color=(.3, .3, .3), rough=.45, metal=0, wear=.25, scale=4, bump=.05):
    """a surface that is never perfectly even: large stains, fine scratches in the roughness, small bumps"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == "BSDF_PRINCIPLED"); tc = n.new("ShaderNodeTexCoord")
    def noise(s, d, r=.6): x = n.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = s; x.inputs["Detail"].default_value = d; x.inputs["Roughness"].default_value = r; l.new(tc.outputs["Object"], x.inputs["Vector"]); return x.outputs[0]
    big, fine = noise(scale, 6), noise(scale * 14, 8, .7)
    def rng(src, a, z): x = n.new("ShaderNodeMapRange"); x.inputs[1].default_value, x.inputs[2].default_value, x.inputs[3].default_value, x.inputs[4].default_value = .3, .7, a, z; l.new(src, x.inputs[0]); return x.outputs[0]
    h = n.new("ShaderNodeHueSaturation"); h.inputs["Color"].default_value = (*color, 1); l.new(rng(big, 1 - wear, 1 + wear * .4), h.inputs["Value"]); l.new(h.outputs[0], b.inputs["Base Color"]); l.new(rng(fine, max(.02, rough - .15 * (1 + wear)), min(1, rough + .2 * (1 + wear))), b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = metal; bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .01; l.new(fine, bp.inputs["Height"]); l.new(bp.outputs[0], b.inputs["Normal"]); return m

def glow(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); e = n.new("ShaderNodeEmission"); e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = strength; l.new(e.outputs[0], n.new("ShaderNodeOutputMaterial").inputs[0]); return m

def cloud(sc, center, size=(60, 40, 22), density=.8, seed=1, lobes=26, voxel=None, color=(1, 1, 1)):
    """volume cloud the way it works: a pile of spheres in several sizes gives the cauliflower shape, noise only tears the edges"""
    rnd = random.Random(seed); me = bpy.data.meshes.new("cloud"); o = add(bpy.data.objects.new("Cloud", me), sc); o.location = center; o["role"] = "cloud"; import bmesh; bm = bmesh.new(); s = Vector(size) / 2
    def ball(p, r): bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation(p))
    for _ in range(lobes):
        a, d = rnd.random() * 6.283, rnd.random() ** .6; h = (1 - d * d) * rnd.random(); p = Vector((math.cos(a) * d * s.x * .75, math.sin(a) * d * s.y * .75, (h * 1.6 - .7) * s.z)); r = s.z * (.62 - .3 * d) * rnd.uniform(.7, 1.15); ball(p, r)
        for _ in range(5):
            v = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), abs(rnd.gauss(0, 1)))).normalized(); q = r * rnd.uniform(.3, .5); ball(p + v * r * .9, q)
            for _ in range(2): v2 = (v + Vector((rnd.gauss(0, .6), rnd.gauss(0, .6), rnd.gauss(0, .6)))).normalized(); ball(p + v * r * .9 + v2 * q * .9, q * .45)
    bm.to_mesh(me); bm.free(); vol = bpy.data.volumes.new("cloud"); v = add(bpy.data.objects.new("CloudVolume", vol), sc); v.location = center; v["role"] = "cloud"; o.hide_render = True
    m = v.modifiers.new("vol", "MESH_TO_VOLUME"); m.object = o; m.density = 1; m.resolution_mode = "VOXEL_SIZE"; m.voxel_size = voxel or max(size) / 130; m.interior_band_width = s.z * .5
    t = bpy.data.textures.new("tear", "CLOUDS"); t.noise_scale = s.z * .35; t.noise_depth = 4; t.cloud_type = "COLOR"; dm = v.modifiers.new("tear", "VOLUME_DISPLACE"); dm.texture = t; dm.strength = s.z * .4; dm.texture_map_mode = "GLOBAL"; dm.texture_mid_level = (.5, .5, .5)
    mt = bpy.data.materials.new("cloud"); mt.use_nodes = True; n, l = mt.node_tree.nodes, mt.node_tree.links; n.clear(); p = n.new("ShaderNodeVolumePrincipled"); p.inputs["Color"].default_value = (*color, 1); p.inputs["Density"].default_value = density; p.inputs["Anisotropy"].default_value = .45; l.new(p.outputs[0], n.new("ShaderNodeOutputMaterial").inputs["Volume"]); vol.materials.append(mt); return v

def cloud_copy(sc, v, center, turn=0, scale=1):
    """another cloud from an existing one, turned and scaled: costs almost no memory"""
    o = add(v.copy(), sc); o.location = center; o.rotation_euler = (0, 0, turn); o.scale = (scale,) * 3; o["role"] = "cloud"
    for m in o.modifiers:
        if m.type == "MESH_TO_VOLUME": s = add(m.object.copy(), sc); s.location, s.rotation_euler, s.scale, s.hide_render = o.location, o.rotation_euler, o.scale, True; m.object = s
    return o

def haze(sc, center, size, density=.002, color=(.7, .8, .9), anisotropy=.5):
    """air: the cheapest way to give distance and scale"""
    bpy.ops.mesh.primitive_cube_add(size=1, location=center); o = bpy.context.object; o.scale = size; o["role"] = "haze"; o.display_type = "WIRE"; m = bpy.data.materials.new("haze"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); p = n.new("ShaderNodeVolumeScatter"); p.inputs["Color"].default_value = (*color, 1); p.inputs["Density"].default_value = density; p.inputs["Anisotropy"].default_value = anisotropy; l.new(p.outputs[0], n.new("ShaderNodeOutputMaterial").inputs["Volume"]); o.data.materials.append(m); return o

def model(path):
    """import .glb/.gltf/.fbx/.obj/.usd or append everything from a .blend; returns the new objects without a parent"""
    old = set(bpy.data.objects); e = path.lower().rsplit(".", 1)[-1]
    if e in ("glb", "gltf"): bpy.ops.import_scene.gltf(filepath=path)
    elif e == "fbx": bpy.ops.import_scene.fbx(filepath=path)
    elif e == "obj": bpy.ops.wm.obj_import(filepath=path)
    elif e in ("usd", "usdc", "usda", "usdz"): bpy.ops.wm.usd_import(filepath=path)
    elif e == "blend":
        with bpy.data.libraries.load(path) as (a, b): b.objects = a.objects
        for o in b.objects: o and add(o)
    else: raise ValueError("unknown model type " + path)
    return [o for o in bpy.data.objects if o not in old and o.parent is None]

def fall(p0, v0, t, mass=100, cda=.5, rho=1.1):
    """position after t seconds of real falling: gravity plus air drag (use it instead of hand-made curves)"""
    p, v, dt = Vector(p0), Vector(v0), 1 / 240
    for _ in range(int(t / dt)): v += (Vector((0, 0, -9.81)) - v * v.length * rho * cda / (2 * mass)) * dt; p += v * dt
    return p

def hdri_dir(u, v, turn=0):
    """world direction of a point in the sky photo (u, v from 0 to 1, from the left and from the TOP), with the sky turned by turn degrees"""
    a, h = -(u - .5) * 2 * math.pi + math.radians(turn), (.5 - v) * math.pi; return Vector((math.cos(h) * math.cos(a), math.cos(h) * math.sin(a), math.sin(h)))

def hdri_sun(path):
    """(u, v) of the brightest spot of a sky photo: use hdri_dir(*hdri_sun(p), turn) to know where the light comes from"""
    import numpy as np
    i = bpy.data.images.load(path, check_existing=True); w, h = i.size; p = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(p); y = p.reshape(h, w, 4)[..., :3].sum(2); k = int(y.argmax()); r, c = divmod(k, w); return (c + .5) / w, 1 - (r + .5) / h

# ---------------- land
def _img(n, path, data=False):
    t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True)
    if data: t.image.colorspace_settings.name = "Non-Color"
    return t

def _math(n, l, op, a, b=0., c=0.):
    m = n.new("ShaderNodeMath"); m.operation = op
    for i, v in enumerate((a, b, c)):
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: l.new(v, m.inputs[i])
    return m.outputs[0]

def _mix(n, l, f, a, b, mode="MIX"):
    m = n.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = mode; m.clamp_factor = True; F, A, B = m.inputs[0], m.inputs[6], m.inputs[7]
    for s, v in ((F, f), (A, a), (B, b)):
        if hasattr(v, "is_output"): l.new(v, s)
        elif s is F: s.default_value = v
        else: s.default_value = (*v, 1)
    return m.outputs[2]

def land_height(x, y, half, bumps=.35, hills=0, seed=0):
    """height of the land: level near the road, a shallow ditch, then uneven ground. Use it to place anything on the ground."""
    from mathutils import noise
    d = abs(x) - half; o = Vector((seed * 31.7, 0, 0))
    if d <= 0: return -.02 * abs(x)                                            # roads are slightly arched
    k = min(1, d / 9); k = k * k * (3 - 2 * k); z = -.02 * half - .22 * math.exp(-((d - 2.6) / 1.5) ** 2) * min(1, d)
    z += k * bumps * (noise.noise(Vector((x / 7, y / 7, 0)) + o) + .4 * noise.noise(Vector((x / 2.1, y / 2.1, 3)) + o))
    return z + hills * k * max(0, noise.noise(Vector((x / 90, y / 90, 7)) + o)) * min(1, d / 60)

def road_land(sc, asphalt, soil, y0=-300, y1=700, half=3.6, side=400, bumps=.35, hills=0, lines=True, seed=0, soil_tint=(1, 1, 1)):
    """straight road along Y with open land on both sides, one surface. asphalt and soil are texture folders (color, normal, rough, height).
    Sand creeps over the edge, lines are worn, large stains hide the repeat of the textures. Returns (object, height function)"""
    def tex(d, k): return next(os.path.join(d, f) for f in sorted(os.listdir(d)) if f.startswith(k + "."))
    xs = [half * i / 8 for i in range(9)]; st = .35
    while xs[-1] < side: xs.append(xs[-1] + st); st *= 1.09
    xs = [-x for x in reversed(xs[1:])] + xs; ys = [y0]
    while ys[-1] < y1: ys.append(ys[-1] + .8 + max(0, abs(ys[-1]) - 90) * .02)
    H = lambda x, y: land_height(x, y, half, bumps, hills, seed); nx = len(xs); me = bpy.data.meshes.new("Land"); me.from_pydata([(x, y, H(x, y)) for y in ys for x in xs], [], [(r * nx + i, r * nx + i + 1, (r + 1) * nx + i + 1, (r + 1) * nx + i) for r in range(len(ys) - 1) for i in range(nx - 1)])
    for p in me.polygons: p.use_smooth = True
    o = add(bpy.data.objects.new("Land", me), sc); o["role"] = "ground"; m = bpy.data.materials.new("land"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == "BSDF_PRINCIPLED"); me.materials.append(m)
    tc = n.new("ShaderNodeTexCoord"); pos = tc.outputs["Object"]; sp = n.new("ShaderNodeSeparateXYZ"); l.new(pos, sp.inputs[0]); X, Y = sp.outputs[0], sp.outputs[1]
    def mp(size, rot=0): q = n.new("ShaderNodeMapping"); q.inputs["Scale"].default_value = (1 / size,) * 3; q.inputs["Rotation"].default_value[2] = rot; l.new(pos, q.inputs[0]); return q.outputs[0]
    def noise(sc_, det=5): q = n.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = sc_; q.inputs["Detail"].default_value = det; l.new(pos, q.inputs["Vector"]); return q.outputs[0]
    def rng(v, a, z, c=0., d=1.): q = n.new("ShaderNodeMapRange"); [setattr(q.inputs[i + 1], "default_value", w) for i, w in enumerate((a, z, c, d))]; l.new(v, q.inputs[0]); return q.outputs[0]
    def layer(d, size): 
        r = {}
        for k in ("color", "rough", "height"):
            two = []
            for s_, ro in ((size, 0), (size * 1.73, .9)): t = _img(n, tex(d, k), k != "color"); l.new(mp(s_, ro), t.inputs[0]); two.append(t.outputs[0])
            r[k] = _mix(n, l, swap, *two)
        return r
    swap = rng(noise(.23, 3), .44, .56); A, S = layer(asphalt, 3.0), layer(soil, 2.5)
    ax = _math(n, l, "ABSOLUTE", X); edge = _math(n, l, "ADD", ax, _math(n, l, "MULTIPLY", _math(n, l, "SUBTRACT", noise(.9, 8), .5), 1.7)); sand = rng(edge, half - .35, half + .12)
    drift = _math(n, l, "MULTIPLY", rng(noise(.35, 7), .50, .72), .55); track = _math(n, l, "ABSOLUTE", _math(n, l, "SUBTRACT", _math(n, l, "ABSOLUTE", _math(n, l, "SUBTRACT", ax, half * .5)), .78)); drift = _math(n, l, "MULTIPLY", drift, rng(track, .1, .5, .35, 1))      # tyres keep two tracks clean
    f = _math(n, l, "MAXIMUM", sand, drift); big = rng(noise(.045, 4), .3, .7, .72, 1.18); road = A["color"]
    if lines:
        worn = rng(noise(5, 9), .36, .62, 1, .12); lane = lambda c, w: rng(_math(n, l, "ABSOLUTE", _math(n, l, "SUBTRACT", ax, c)), w, w + .012, 1, 0)
        dash = _math(n, l, "LESS_THAN", _math(n, l, "FLOORED_MODULO", Y, 9.), 3.); line = _math(n, l, "MAXIMUM", lane(half - .55, .055), _math(n, l, "MULTIPLY", lane(0, .055), dash)); road = _mix(n, l, _math(n, l, "MULTIPLY", line, worn), road, (.62, .60, .54))
    col = _mix(n, l, f, road, _mix(n, l, 1., S["color"], soil_tint, "MULTIPLY")); hs = n.new("ShaderNodeHueSaturation"); l.new(big, hs.inputs["Value"]); l.new(col, hs.inputs["Color"]); l.new(hs.outputs[0], b.inputs["Base Color"])
    l.new(_mix(n, l, f, A["rough"], S["rough"]), b.inputs["Roughness"]); bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1; bp.inputs["Distance"].default_value = .03; l.new(_mix(n, l, f, A["height"], S["height"]), bp.inputs["Height"]); l.new(bp.outputs[0], b.inputs["Normal"]); b.inputs["Specular IOR Level"].default_value = .35; return o, H

def sources(path, leaf=0, bright=1):
    """load a plant or rock model ONCE for scattering: every variant becomes one hidden mesh object standing at its own origin. Returns the list.
    leaf = share of light that shines THROUGH the leaves (about .4 for plants, 0 for rocks); without it plants against the sun turn black"""
    out = []
    for r in model(path):
        for o in [r] + list(r.children_recursive):
            if o.type != "MESH": continue
            bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); import numpy as np
            v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); lo, hi = v.min(0), v.max(0); base = v[v[:, 2] < lo[2] + .15 * (hi[2] - lo[2])].mean(0); o.data.transform(Matrix.Translation((-base[0], -base[1], -lo[2]))); o["height"] = float(hi[2] - lo[2])
            for m in {s.material for s in o.material_slots if s.material and leaf and not s.material.get("leaf")}:
                m["leaf"] = leaf; n, l = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == "BSDF_PRINCIPLED"); end = next(x for x in n if x.type == "OUTPUT_MATERIAL"); c = b.inputs["Base Color"]; h = n.new("ShaderNodeHueSaturation"); h.inputs["Value"].default_value = bright
                if c.is_linked: l.new(c.links[0].from_socket, h.inputs["Color"])
                else: h.inputs["Color"].default_value = c.default_value
                l.new(h.outputs[0], c); t = n.new("ShaderNodeBsdfTranslucent"); l.new(h.outputs[0], t.inputs[0]); x, tr, y = n.new("ShaderNodeMixShader"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeMixShader"); a = b.inputs["Alpha"]      # the leaf outline must cut the shine-through too
                if a.is_linked: l.new(a.links[0].from_socket, y.inputs[0])
                else: y.inputs[0].default_value = a.default_value
                l.new(tr.outputs[0], y.inputs[1]); l.new(t.outputs[0], y.inputs[2]); x.inputs[0].default_value = leaf; l.new(b.outputs[0], x.inputs[1]); l.new(y.outputs[0], x.inputs[2]); l.new(x.outputs[0], end.inputs["Surface"])
            o.hide_render = o.hide_viewport = True; out.append(o)
    return out

def scatter(sc, src, places, height, role="plants", scale=(.7, 1.35), sink=.03, seed=1, tilt=4):
    """linked copies of the sources at places [(x, y), ...]: thousands cost almost no memory. No two next to each other alike: random variant, turn, size, tilt"""
    rnd = random.Random(seed); out = []
    for x, y in places:
        s = rnd.choice(src); o = add(bpy.data.objects.new(s.name, s.data), sc); k = rnd.uniform(*scale); o.scale = (k * rnd.uniform(.9, 1.1), k * rnd.uniform(.9, 1.1), k); o.rotation_euler = (math.radians(rnd.gauss(0, tilt)), math.radians(rnd.gauss(0, tilt)), rnd.random() * 6.283); o.location = (x, y, height(x, y) - sink * k); o["role"] = role; out.append(o)
    return out

def clumps(n, area, half, seed=1, spread=5, clear=1.2, per=7):
    """natural places: plants grow in groups with bare ground between them, never on the road. area = (x0, x1, y0, y1)"""
    r = random.Random(seed); out = []
    while len(out) < n:
        cx, cy = r.uniform(*area[:2]), r.uniform(*area[2:])
        for _ in range(r.randint(1, per)):
            x, y = r.gauss(cx, spread), r.gauss(cy, spread)
            if abs(x) > half + clear: out.append((x, y))
    return out[:n]

def wheel(parts, car, sc, frames, distance, radius=None):
    """make a wheel roll without sliding. parts = objects that turn (rim, tyre, disc), distance(f) = metres driven. Straightens a steered wheel. Returns the hub"""
    import numpy as np
    bpy.context.view_layer.update(); P = np.concatenate([[tuple(o.matrix_world @ v.co) for v in o.data.vertices] for o in parts]); c = (P.max(0) + P.min(0)) / 2; q = P - P.mean(0); ax = Vector(np.linalg.eigh(q.T @ q)[1][:, 0]); inv = car.matrix_world.inverted(); ax = (inv.to_3x3() @ ax).normalized(); ax = ax if ax.x > 0 else -ax
    R = radius or float(np.sort(np.linalg.norm(q - np.outer(q @ np.linalg.eigh(q.T @ q)[1][:, 0], np.linalg.eigh(q.T @ q)[1][:, 0]), axis=1))[-200:].mean()); fix = ax.rotation_difference(Vector((1, 0, 0))).to_matrix().to_4x4(); hub = add(bpy.data.objects.new("Hub", None), sc); hub.parent = car; hub.location = inv @ Vector(c)
    for o in parts: mw = fix @ Matrix.Translation(-hub.location) @ inv @ o.matrix_world; o.parent = hub; o.matrix_parent_inverse = Matrix(); o.matrix_basis = mw; o.cycles.motion_steps = 7
    for f in frames: hub.rotation_euler.x = distance(f) / R; hub.keyframe_insert("rotation_euler", index=0, frame=f)
    straight(hub); hub["radius"] = R; return hub

def dusty(objs, color=(.42, .31, .20), amount=.6, low=.1, high=.9, floor=.12):
    """road dust on finished materials: thick near the ground, thin above, broken up by noise. Clean cars look like toys"""
    for m in {s.material for o in objs for s in o.material_slots if s.material}:
        if not m.use_nodes: continue
        n, l = m.node_tree.nodes, m.node_tree.links; b = next((x for x in n if x.type == "BSDF_PRINCIPLED"), None)
        if not b or b.inputs["Transmission Weight"].default_value > .1: continue
        root = objs[0]
        while root.parent: root = root.parent
        tc = n.new("ShaderNodeTexCoord"); tc.object = root; sp = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"], sp.inputs[0]); r = n.new("ShaderNodeMapRange"); [setattr(r.inputs[i + 1], "default_value", v) for i, v in enumerate((low, high, 1, floor))]; l.new(sp.outputs[2], r.inputs[0])
        t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 5; t.inputs["Detail"].default_value = 9; t.inputs["Roughness"].default_value = .7; l.new(tc.outputs["Object"], t.inputs["Vector"]); q = n.new("ShaderNodeMapRange"); q.inputs[1].default_value, q.inputs[2].default_value, q.inputs[3].default_value = .3, .7, .35; l.new(t.outputs[0], q.inputs[0]); f = _math(n, l, "MULTIPLY", _math(n, l, "MULTIPLY", r.outputs[0], q.outputs[0]), amount)
        for s, v in ((b.inputs["Base Color"], color), (b.inputs["Roughness"], .9), (b.inputs["Metallic"], 0.), (b.inputs["Coat Weight"], 0.)):
            old = s.links[0].from_socket if s.is_linked else None
            if s.name == "Base Color": l.new(_mix(n, l, f, old or tuple(s.default_value)[:3], v), s)
            else: x = _math(n, l, "MULTIPLY", old or s.default_value, _math(n, l, "SUBTRACT", 1., f)); l.new(_math(n, l, "ADD", x, _math(n, l, "MULTIPLY", f, v)), s)

def dust_trail(sc, car, path, fps, f0, f1, width=1.7, life=3.2, rise=.9, grow=1.5, density=.5, voxel=.16, color=(.80, .62, .43), per_frame=5, drift=(.4, 0, 0), length=45, seed=1):
    """dust whirled up by wheels: puffs are born behind the car, slow down, grow, rise and thin out. path(f) = world position of the rear axle on the ground.
    f0 should lie well before the first picture, so that the trail already exists."""
    r = random.Random(seed); pts, birth, vel, size = [], [], [], []
    for f in range(int(f0), int(f1) + 1):
        a, b = Vector(path(f)), Vector(path(f + 1)); v = (b - a) * fps
        for _ in range(per_frame):
            u = r.random(); side = r.choice((-1, 1)); pts.append(a.lerp(b, u) + Vector((side * width / 2 + r.gauss(0, .22), 0, r.uniform(.05, .25)))); birth.append((f + u) / fps); vel.append(v * r.uniform(.10, .30) + Vector((side * r.uniform(.1, 1.1), 0, r.uniform(.5, 1.5) * rise)) + Vector(drift)); size.append(r.uniform(.6, 1.4))
    me = bpy.data.meshes.new("dust"); me.from_pydata(pts, [], []); o = add(bpy.data.objects.new("Dust", me), sc); o["role"] = "fx_dust"
    for k, t, d in (("birth", "FLOAT", birth), ("size", "FLOAT", size), ("vel", "FLOAT_VECTOR", [c for v in vel for c in v])): at = me.attributes.new(k, t, "POINT"); at.data.foreach_set("vector" if t == "FLOAT_VECTOR" else "value", d)
    g = bpy.data.node_groups.new("dust", "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); n, l = g.nodes, g.links; i, out = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    def at(k, t): q = n.new("GeometryNodeInputNamedAttribute"); q.data_type = t; q.inputs[0].default_value = k; return next(s for s in q.outputs if s.enabled and s.name == "Attribute")
    tm = n.new("GeometryNodeInputSceneTime"); age = _math(n, l, "SUBTRACT", tm.outputs[0], at("birth", "FLOAT")); dl = n.new("GeometryNodeDeleteGeometry"); l.new(i.outputs[0], dl.inputs[0]); l.new(_math(n, l, "MAXIMUM", _math(n, l, "LESS_THAN", age, 0.), _math(n, l, "GREATER_THAN", age, life)), dl.inputs[1])
    way = _math(n, l, "MULTIPLY", _math(n, l, "SUBTRACT", 1., _math(n, l, "EXPONENT", _math(n, l, "MULTIPLY", age, -1.4))), .71); vs = n.new("ShaderNodeVectorMath"); vs.operation = "SCALE"; l.new(at("vel", "FLOAT_VECTOR"), vs.inputs[0]); l.new(way, vs.inputs["Scale"]); sp = n.new("GeometryNodeSetPosition"); l.new(dl.outputs[0], sp.inputs[0]); l.new(vs.outputs[0], sp.inputs["Offset"])
    rad = _math(n, l, "MULTIPLY", at("size", "FLOAT"), _math(n, l, "ADD", .16, _math(n, l, "MULTIPLY", grow * .45, _math(n, l, "SQRT", _math(n, l, "MAXIMUM", age, 0.))))); mp = n.new("GeometryNodeMeshToPoints"); l.new(sp.outputs[0], mp.inputs[0]); l.new(rad, mp.inputs["Radius"]); pv = n.new("GeometryNodePointsToVolume")
    try: pv.resolution_mode = "VOXEL_SIZE"
    except AttributeError: pv.inputs["Resolution Mode"].default_value = "Size"
    l.new(mp.outputs[0], pv.inputs[0]); pv.inputs["Density"].default_value = 1; pv.inputs["Voxel Size"].default_value = voxel; l.new(rad, pv.inputs["Radius"]) if pv.inputs["Radius"].enabled else None
    m = bpy.data.materials.new("dust"); m.use_nodes = True; a, b = m.node_tree.nodes, m.node_tree.links; a.clear(); p = a.new("ShaderNodeVolumePrincipled"); p.inputs["Color"].default_value = (*color, 1); p.inputs["Density Attribute"].default_value = ""; p.inputs["Anisotropy"].default_value = .55; b.new(p.outputs[0], a.new("ShaderNodeOutputMaterial").inputs["Volume"])
    at_ = a.new("ShaderNodeAttribute"); at_.attribute_name = "density"; tc = a.new("ShaderNodeTexCoord"); tc.object = car; q = a.new("ShaderNodeSeparateXYZ"); b.new(tc.outputs["Object"], q.inputs[0]); gp = a.new("ShaderNodeNewGeometry"); ns = a.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = .9; ns.inputs["Detail"].default_value = 6; ns.inputs["Roughness"].default_value = .65; b.new(gp.outputs["Position"], ns.inputs["Vector"])
    away = _math(a, b, "ABSOLUTE", q.outputs[1]); fade = _math(a, b, "EXPONENT", _math(a, b, "DIVIDE", away, -length / 2.5)); tear = a.new("ShaderNodeMapRange"); tear.inputs[1].default_value, tear.inputs[2].default_value = .40, .66; b.new(ns.outputs[0], tear.inputs[0]); b.new(_math(a, b, "MULTIPLY", _math(a, b, "MULTIPLY", _math(a, b, "MULTIPLY", at_.outputs["Fac"], tear.outputs[0]), fade), density), p.inputs["Density"])
    sm = n.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = m; l.new(pv.outputs[0], sm.inputs[0]); l.new(sm.outputs[0], out.inputs[0]); md = o.modifiers.new("dust", "NODES"); md.node_group = g; me.materials.append(m); return o
